"""understand -> search -> choose, as a LangGraph graph. A plain reply ends after the first step."""

import re
from concurrent.futures import ThreadPoolExecutor
from typing import List, Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.choose import choose
from app.agents.understand import understand
from app.infrastructure import prices
from app.infrastructure.conversations import recent_offers
from app.infrastructure.external_apis.serperdev_client import shopping_offers
from app.models.schemas import Action, Product, SearchQuery, Turn, best_shown

NOTHING = {
    "en": {
        "search": "No shop offer really matches that. Try another name, or a wider budget.",
        "cheaper": "Nothing cheaper turned up. {price} is the lowest real price I've found so far.",
        "others": "That is everything I found for this search. Try another brand or budget.",
    },
    "fr": {
        "search": "Aucune offre ne correspond vraiment. Essayez un autre nom ou un budget plus large.",
        "cheaper": "Rien de moins cher. {price} est le prix réel le plus bas trouvé jusqu'ici.",
        "others": "C'est tout ce que j'ai trouvé pour cette recherche. Essayez une autre marque ou un autre budget.",
    },
}


class State(TypedDict, total=False):
    message: str
    past: List[Turn]
    action: Optional[Action]
    language: str
    intent: str
    early: List[Product]
    query: Optional[SearchQuery]
    offers: List[Product]
    reply: str
    usual: Optional[float]


def _last_search(past: List[Turn]) -> Turn:
    return next(turn for turn in reversed(past) if turn.products)


def _words(text: str) -> List[str]:
    return re.findall(r"\w+", text.lower())


def _guess(message: str, language: str) -> Optional[SearchQuery]:
    """What a short opening message most likely searches for. One word is often a greeting or too vague,
    and long messages are worded too loosely for a shop search."""
    return SearchQuery(text=message, language=language) if 2 <= len(_words(message)) <= 8 else None


def _guessed_right(guess: SearchQuery, query: SearchQuery) -> bool:
    same_place = (guess.country, guess.language, guess.condition) == (query.country, query.language, query.condition)
    return same_place and set(_words(query.text)) <= set(_words(guess.text))


def _merged(*lists: List[Product]) -> List[Product]:
    offers = {}
    for offer in (offer for found in lists for offer in found):
        offers.setdefault(offer.listing, offer)
    return list(offers.values())


def understand_node(state: State) -> State:
    message, past, action = state["message"], state["past"], state["action"]
    if action:  # a follow-up button already said what it wants
        query = _last_search(past).query
        if action in ("new", "used"):
            return {"intent": "search", "query": query.model_copy(update={"condition": action})}
        return {"intent": action, "query": query}

    # The shops are searched while the model still reads the message: when the guess is right, that wait is gone.
    guess = None if past else _guess(message, state["language"])
    with ThreadPoolExecutor(1) as pool:
        early = pool.submit(shopping_offers, guess, thorough=True) if guess else None
        result = understand(message, past, state["language"])
        if result.intent == "reply":
            return {"intent": "reply", "reply": result.reply}
        query = result.query if result.intent == "search" else _last_search(past).query
        found = early.result() if early and _guessed_right(guess, query) else []
    return {"intent": result.intent, "query": query, "early": [o for o in found if query.allows(o.amount)]}


def search_node(state: State) -> State:
    query, past = state["query"], state["past"]
    known = recent_offers(query)
    if state["intent"] == "search":
        found = state.get("early") or shopping_offers(query, thorough=True)
        return {"offers": _merged([o for o in known if query.allows(o.amount)], found)}
    if state["intent"] == "cheaper":
        below = best_shown(past).amount
        return {"offers": _merged([o for o in known if query.allows(o.amount, below)], shopping_offers(query, below=below))}
    seen = {offer.listing for turn in past for offer in turn.products}
    for page in (1, 2):
        found = _merged([o for o in known if query.allows(o.amount)], shopping_offers(query, page=page))
        fresh = [offer for offer in found if offer.listing not in seen]
        if fresh:
            break
    return {"offers": fresh}


def choose_node(state: State) -> State:
    query, offers, message, reply = state["query"], state["offers"], state["message"], ""
    lowest = best_shown(state["past"]).price if state["intent"] == "cheaper" else ""
    if offers:
        about = f"{message} (every offer below is cheaper than the {lowest} shown before)" if lowest else message
        offers, reply = choose(about, query, offers)
    if not offers:
        reply = NOTHING.get(query.language, NOTHING["en"])[state["intent"]].format(price=lowest)
        return {"offers": [], "reply": reply}
    if state["intent"] != "search" or query.min_price:  # these skip the cheapest offers, so they say nothing about the usual price
        return {"offers": offers, "reply": reply}
    prices.record(query, offers[0].amount)
    return {"offers": offers, "reply": reply, "usual": prices.usual(query)}


def _build():
    graph = StateGraph(State)
    graph.add_node("understand", understand_node)
    graph.add_node("search", search_node)
    graph.add_node("choose", choose_node)
    graph.add_edge(START, "understand")
    graph.add_conditional_edges("understand", lambda state: END if state["intent"] == "reply" else "search")
    graph.add_edge("search", "choose")
    graph.add_edge("choose", END)
    return graph.compile()


_graph = _build()


def answer(message: str, past: List[Turn], action: Optional[Action] = None, language: str = "en") -> Turn:
    known = action if any(turn.products for turn in past) else None
    result = _graph.invoke({"message": message, "past": past, "action": known, "language": language})
    return Turn(message=message, reply=result["reply"], query=result.get("query"), products=result.get("offers", []), usual=result.get("usual"))
