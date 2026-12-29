"""Keeps the offers that really are what the shopper asked for."""

from typing import List, Optional, Tuple

from pydantic import BaseModel

from app.infrastructure.llm import get_llm_provider
from app.models.schemas import Product, SearchQuery

SHOWN = 10

SYSTEM = f"""You check shop offers before a shopper sees them, cheapest first. The cheapest one you keep is presented as the best price, so a wrong one is worse than a missing one.
Return JSON: {{"keep": [numbers], "pick": number or null, "reply": string}}

Keep an offer only if it is the product the shopper wants. Drop:
- accessories, straps, cases, parts, empty boxes, and vague titles priced far below the real product
- a different model or size (a Pro or Plus when they asked for the plain one, or the reverse)
- prices that need a phone plan, a subscription or monthly payments
- when "condition" is "new": anything used, refurbished, renewed or open box
- when "condition" is "used": anything whose title or shop does not say it is used, refurbished, renewed or open box
- shops that ship from abroad to the target country, such as Desertcart, AliExpress, Ubuy, Temu, Joom, McGrocer or ZenPlus, unless they asked for that shop
Of the rest, keep up to {SHOWN}, starting with the cheapest and including the best rated; fewer only when fewer fit.
If nothing fits, "keep" is [].
Judge each offer from its title and shop at first sight, without comparing or double-checking.

"reply" is one short, simple sentence in the shopper's language: which of the offers you kept you would pick, and its main reason. Use only facts from the list. Plain text, no links, no greeting, no count of offers. If the cheap ones are refurbished or used, say so.
Recommend the best value. Between offers of the same product, that is the cheapest one from a shop buyers know: the rating is about the product, not the shop, so it is never a reason to pay more for the same thing. Recommend a dearer offer only when what you get is better, such as a better version, or new instead of refurbished, and say what is better.
"pick" is the number of the one offer your reply recommends, or null when it recommends none."""


class Choice(BaseModel):
    keep: List[int]
    pick: Optional[int] = None
    reply: str = ""


def choose(message: str, query: SearchQuery, offers: List[Product]) -> Tuple[List[Product], str]:
    lines = [
        f"{number} | {o.price} | {o.platform} | {o.name} | rating {o.rating} from {o.reviews} reviews"
        for number, o in enumerate(offers)
    ]
    prompt = "\n".join([
        f"Shopper's message: {message}",
        f"Search: {query.model_dump_json()}",
        "Offers (number | price | shop | title | rating):",
        *lines,
    ])
    choice = Choice.model_validate(get_llm_provider().generate_json(prompt, system_prompt=SYSTEM))
    kept = {n: offers[n].model_copy(update={"pick": n == choice.pick}) for n in choice.keep if 0 <= n < len(offers)}
    return sorted(kept.values(), key=lambda offer: offer.amount)[:SHOWN], choice.reply.replace("**", "").strip()
