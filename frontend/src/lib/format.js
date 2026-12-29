const AMOUNT = /\d[\d,]*(\.\d+)?/

export const priceValue = (price) => {
  const match = String(price ?? "").match(AMOUNT)
  return match ? parseFloat(match[0].replace(/,/g, "")) : null
}

// Keeps whatever currency the listing came with, so a dollar price is never shown as euros.
export const formatLike = (amount, price) => String(price).replace(AMOUNT, amount.toFixed(2))

export const safeLink = (link) => (/^https?:\/\//i.test(link ?? "") ? link : null)

// Cheapest first, with how far apart the prices are. "marks" places each price between the two ends (0-100).
export const summarize = (products) => {
  const value = (p) => priceValue(p.price) || Infinity
  const offers = [...products].sort((a, b) => value(a) - value(b))
  const priced = offers.filter((p) => value(p) < Infinity)
  if (priced.length === 0) return { offers, priced: 0, saving: null, highest: null, marks: [] }

  const low = value(priced[0])
  const high = value(priced[priced.length - 1])
  const spread = high > low
  return {
    offers,
    priced: priced.length,
    saving: spread ? formatLike(high - low, priced[0].price) : null,
    highest: priced[priced.length - 1].price,
    marks: spread ? priced.map((p) => Math.round(((value(p) - low) / (high - low)) * 100)) : [],
  }
}

// The server stores UTC without saying so ("2026-01-01 13:20:00").
export const parseServerTime = (value) => {
  const text = String(value ?? "").replace(" ", "T")
  return new Date(/(Z|[+-]\d\d:?\d\d)$/.test(text) ? text : `${text}Z`)
}

export const conversationTitle = (message, customTitle) => {
  if (customTitle) return customTitle
  if (!message) return "New conversation"
  return message.length > 40 ? `${message.slice(0, 40).trimEnd()}…` : message
}
