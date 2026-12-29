import { createContext, useCallback, useEffect, useState } from "react"

import { api } from "@/lib/api"

/** The saved offers, for the hearts. Pages without it, such as a shared search, show no hearts. */
export const SavedOffers = createContext(null)

// Links change with every search, so an offer is recognised by its shop, name and price.
const same = (a) => (b) => a.platform === b.platform && a.name === b.name && a.amount === b.amount

export const useSaved = (email, onSignIn) => {
  const [items, setItems] = useState(null) // null until loaded
  const [problem, setProblem] = useState(null)

  const load = useCallback(async () => setItems(await api("/saved")), [])
  const attempt = useCallback(async (work) => {
    setProblem(null)
    try {
      await work()
    } catch (error) {
      console.error("Saved offers failed:", error)
      setProblem(error.code)
    }
  }, [])

  useEffect(() => {
    setItems(null)
    if (email) attempt(load)
  }, [email, attempt, load])

  useEffect(() => {
    if (!problem) return
    const timer = setTimeout(() => setProblem(null), 6000)
    return () => clearTimeout(timer)
  }, [problem])

  const find = (offer) => items?.find(same(offer))
  const toggle = (offer) => {
    if (!email) return onSignIn()
    const kept = find(offer)
    return attempt(async () => {
      if (kept) await api(`/saved/${kept.id}`, { method: "DELETE" })
      else await api(`${offer.link.replace("/api/v1", "")}/save`, { method: "POST" })
      await load()
    })
  }

  return { items, problem, find, toggle }
}
