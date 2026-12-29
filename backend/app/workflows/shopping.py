"""understand -> search -> choose, as a LangGraph graph. A plain reply ends after the first step."""

from typing import List, Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.choose import choose
from app.agents.understand import understand
from app.infrastructure.external_apis.serperdev_client import shopping_offers
from app.models.schemas import Action, Product, SearchQuery, Turn

NOTHING = {
    "en": {
        "search": "No shop offer really matches that. Try another name, or a wider budget.",
        "cheaper": "Nothing cheaper turned up. {price} is the lowest real price I found.",
        "others": "That is everything I found for this search. Try another brand or budget.",
    },
    "fr": {
        "search": "Aucune offre ne correspond vraiment. Essayez un autre nom ou un budget plus large.",
        "cheaper": "Rien de moins cher. {price} est le prix réel le plus bas que j'ai trouvé.",
        "others": "C'est tout ce que j'ai trouvé pour cette recherche. Essayez une autre marque ou un autre budget.",
    },
}


class State(TypedDict, total=False):
    message: str
    past: List[Turn]
    intent: str
    query: Optional[SearchQuery]
    offers: List[Product]
    reply: str


def _last_search(past: List[Turn]) -> Turn:
    return next(turn for turn in reversed(past) if turn.products)


def _key(offer: Product) -> tuple:
    # Google gives the same listing a new link on every search, so links cannot identify it.
    return offer.name.lower(), offer.platform.lower()


def understand_node(state: State) -> State:
    if state.get("intent"):  # a follow-up button already said what it wants
        return {"query": _last_search(state["past"]).query}
    result = understand(state["message"], state["past"])
    if result.intent == "reply":
        return {"intent": "reply", "reply": result.reply}
    query = result.query if result.intent == "search" else _last_search(state["past"]).query
    return {"intent": result.intent, "query": query}


def search_node(state: State) -> State:
    query, past = state["query"], state["past"]
    if state["intent"] == "cheaper":
        return {"offers": shopping_offers(query, below=_last_search(past).products[0].amount)}
    if state["intent"] == "search":
        return {"offers": shopping_offers(query)}
    seen = {_key(offer) for turn in past for offer in turn.products}
    for page in (1, 2):
        fresh = [offer for offer in shopping_offers(query, page=page) if _key(offer) not in seen]
        if fresh:
            break
    return {"offers": fresh}


def choose_node(state: State) -> State:
    query, offers, reply = state["query"], state["offers"], ""
    if offers:
        offers, reply = choose(state["message"], query, offers)
    if not offers:
        lowest = _last_search(state["past"]).products[0].price if state["intent"] == "cheaper" else ""
        reply = NOTHING.get(query.language, NOTHING["en"])[state["intent"]].format(price=lowest)
    return {"offers": offers, "reply": reply}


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


def answer(message: str, past: List[Turn], action: Optional[Action] = None) -> Turn:
    known = action if any(turn.products for turn in past) else None
    result = _graph.invoke({"message": message, "past": past, "intent": known or ""})
    return Turn(message=message, reply=result["reply"], query=result.get("query"), products=result.get("offers", []))
