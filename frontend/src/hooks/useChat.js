import { useCallback, useRef, useState } from "react"
import axios from "axios"

import { rememberOffer, rememberSession } from "@/lib/ownSessions"
import { parseServerTime, summarize } from "@/lib/format"
import { EXAMPLES } from "@/lib/exampleResult"

const API = "/api/v1"
const PRODUCT_WAIT = 90000

const errorText = (error) =>
  error.response?.data?.error || error.response?.data?.detail || "The connection failed."

const toMessages = (history, products) =>
  history
    .map((item) => {
      const at = item.timestamp || item.created_at
      let query = item.user_message
      try {
        query = JSON.parse(item.structured_query)?.query_text || query
      } catch {
        // Old rows have no structured query: the message itself is matched.
      }
      const wanted = String(query).toLowerCase()
      const found = products.filter((p) => {
        const searched = p.search_query?.toLowerCase()
        return searched && (searched.includes(wanted) || wanted.includes(searched.substring(0, 20)))
      })
      return { at: parseServerTime(at).getTime(), item, found }
    })
    .sort((a, b) => a.at - b.at)
    .flatMap(({ at, item, found }, index) => [
      { id: `${at}-${index}-user`, role: "user", content: item.user_message },
      { id: `${at}-${index}-reply`, role: "assistant", content: item.assistant_response || "", products: found },
    ])

export const useChat = (liveSearch) => {
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [sessionId, setSessionId] = useState(null)
  const turn = useRef(0) // a reply that arrives after the user moved on is dropped
  const session = useRef(null)

  const open = useCallback((id, next) => {
    session.current = id
    setSessionId(id)
    setMessages(next)
  }, [])

  const sendMessage = useCallback(
    async (content) => {
      const mine = ++turn.current
      const id = Date.now()
      // A question asked under an example starts a real conversation.
      setMessages((prev) => [...prev.filter((m) => !m.isExample), { id: `${id}-user`, role: "user", content }])
      setIsLoading(true)

      let reply
      try {
        const { data } = await axios.post(
          `${API}/chat`,
          { message: content, session_id: session.current },
          { timeout: PRODUCT_WAIT }
        )
        const products = data.products || []
        if (data.session_id) rememberSession(data.session_id)
        if (turn.current !== mine) return
        if (data.session_id) {
          session.current = data.session_id
          setSessionId(data.session_id)
          const best = summarize(products)
          if (best.priced) rememberOffer(data.session_id, best.offers[0])
        }
        reply = {
          content: data.conversational_response || data.product_message || "",
          products,
          error: data.error,
          paused: liveSearch === false && products.length === 0,
        }
      } catch (error) {
        console.error("Error sending message:", error)
        reply = { content: "", products: [], error: errorText(error) }
      }

      if (turn.current !== mine) return
      setMessages((prev) => [...prev, { id: `${id}-reply`, role: "assistant", ...reply }])
      setIsLoading(false)
    },
    [liveSearch]
  )

  const loadConversation = useCallback(
    async (id) => {
      const mine = ++turn.current
      open(id, [])
      setIsLoading(true)
      try {
        const [history, products] = await Promise.all([
          axios.get(`${API}/history/conversations`, { params: { session_id: id, limit: 100 } }),
          axios.get(`${API}/history/conversation/${id}/products`),
        ])
        if (turn.current !== mine) return
        setMessages(toMessages(history.data, products.data))
      } catch (error) {
        console.error("Error loading conversation:", error)
        if (turn.current !== mine) return
        setMessages([{ id: "load-failed", role: "assistant", content: "", products: [], error: errorText(error) }])
      }
      setIsLoading(false)
    },
    [open]
  )

  const showExample = useCallback(
    (key) => {
      turn.current += 1
      setIsLoading(false)
      const { question, products } = EXAMPLES[key]
      open(null, [
        { id: `${key}-user`, role: "user", content: question, isExample: true },
        { id: `${key}-reply`, role: "assistant", content: "", products, isExample: true },
      ])
    },
    [open]
  )

  const startNewConversation = useCallback(() => {
    turn.current += 1
    setIsLoading(false)
    open(null, [])
  }, [open])

  return { messages, isLoading, sessionId, sendMessage, loadConversation, showExample, startNewConversation }
}
