import { safeLink } from "./format"

const KEY = "buybuddy.sessions"
const SEEN = "buybuddy.seen"

const read = (key, empty) => {
  try {
    return JSON.parse(localStorage.getItem(key)) || empty
  } catch {
    return empty
  }
}

export const ownSessions = () => read(KEY, [])

export const rememberSession = (id) => {
  localStorage.setItem(KEY, JSON.stringify([id, ...ownSessions().filter((other) => other !== id)].slice(0, 30)))
}

// The cheapest offer a search found, kept here so history can show it without asking the server again.
export const seenOffers = () => read(SEEN, {})

export const rememberOffer = (id, { price, image }) => {
  const kept = Object.entries({ ...seenOffers(), [id]: { price, image: safeLink(image) } })
  localStorage.setItem(SEEN, JSON.stringify(Object.fromEntries(kept.slice(-30))))
}
