const AMOUNT = /\d[\d.,\s]*\d|\d/

// Writes an amount the way the listing wrote its price: "$39.10" next to "$149.00", "39,10 €" next to "149,00 €".
export const formatLike = (amount, price) => {
  const comma = /,\d{1,2}(?!\d)/.test(price)
  return String(price).replace(AMOUNT, amount.toFixed(2).replace(".", comma ? "," : "."))
}

export const safeLink = (link) => (/^(https?:\/\/|\/api\/)/i.test(link ?? "") ? link : null)

// Cheapest first, with how far apart the prices are. "marks" places each price between the two ends (0-100).
export const summarize = (products) => {
  const offers = [...products].sort((a, b) => a.amount - b.amount)
  if (offers.length === 0) return { offers, gap: null, highest: null, marks: [] }
  const low = offers[0].amount
  const { amount: high, price: highest } = offers[offers.length - 1]
  const spread = high > low
  return {
    offers,
    gap: spread ? formatLike(high - low, offers[0].price) : null,
    highest,
    marks: spread ? offers.map((p) => Math.round(((p.amount - low) / (high - low)) * 100)) : [],
  }
}

// Whether an earlier answer of the conversation already showed a lower price than this one.
export const cheaperShownBefore = (messages, index) => {
  const lowest = ({ products = [] }) => Math.min(...products.map((offer) => offer.amount))
  return messages.slice(0, index).some((earlier) => lowest(earlier) < lowest(messages[index]))
}

// How today's lowest price compares with the usual one. A few percent either way is not worth a remark.
export const compareWithUsual = (lowest, usual) => {
  if (!usual) return null
  if (lowest < usual * 0.93) return "low"
  return lowest > usual * 1.07 ? "high" : "same"
}

// One perfect review should not beat thousands of very good ones: each rating is pulled towards 4 by 50 votes.
const score = ({ rating, reviews }) => (rating ? (rating * (reviews || 1) + 4 * 50) / ((reviews || 1) + 50) : 0)

export const byRating = (offers) => [...offers].sort((a, b) => score(b) - score(a))

export const shortNumber = (number, language) =>
  new Intl.NumberFormat(language, { notation: "compact", maximumFractionDigits: 1 }).format(number)
