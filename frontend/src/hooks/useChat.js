import { useCallback, useEffect, useRef, useState } from "react"

import { api } from "@/lib/api"
import { currentSession, rememberSession, setCurrentSession } from "@/lib/ownSessions"
import { EXAMPLES } from "@/lib/exampleResult"
import { language } from "@/lib/text"

const problem = (error) => {
  console.error("Request failed:", error)
  return { content: "", products: [], error: error.code }
}

export const toMessages = (turns) =>
  turns.flatMap(({ id, message, reply, products, usual, country }) => [
    { id: `${id}-user`, role: "user", content: message },
    { id: `${id}-reply`, role: "assistant", content: reply, products, usual, country },
  ])

export const useChat = () => {
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [sessionId, setSessionId] = useState(null)
  const [answered, setAnswered] = useState(0) // grows with every saved answer, so the history list refreshes
  const turn = useRef(0) // a reply that arrives after the user moved on is dropped

  const session = useRef(null) // read by a question sent in the same moment as "New search"

  const enter = useCallback((id) => {
    session.current = id
    setSessionId(id)
    setCurrentSession(id)
  }, [])
  const open = useCallback(
    (id, next) => {
      enter(id)
      setMessages(next)
    },
    [enter]
  )

  // "action" says which follow-up button was used, so the server does not have to guess.
  const sendMessage = useCallback(
    async (content, action) => {
      const mine = ++turn.current
      const id = Date.now()
      // A new question replaces an example or a question that failed.
      setMessages((prev) => {
        const failed = prev[prev.length - 1]?.error ? prev.slice(0, -2) : prev
        return [...failed.filter((m) => !m.isExample), { id: `${id}-user`, role: "user", content, action }]
      })
      setIsLoading(true)

      let reply
      try {
        const data = await api("/chat", { method: "POST", body: { message: content, session_id: session.current, action, language } })
        rememberSession(data.session_id)
        setAnswered((count) => count + 1)
        if (turn.current !== mine) return
        enter(data.session_id)
        reply = { content: data.reply, products: data.products, usual: data.usual, country: data.country }
      } catch (error) {
        reply = problem(error)
      }

      if (turn.current !== mine) return
      setMessages((prev) => [...prev, { id: `${id}-reply`, role: "assistant", ...reply }])
      setIsLoading(false)
    },
    [enter]
  )

  const loadConversation = useCallback(
    async (id) => {
      const mine = ++turn.current
      open(id, [])
      setIsLoading(true)
      let next
      try {
        next = toMessages(await api(`/history/${id}`))
      } catch (error) {
        next = [{ id: "load-failed", role: "assistant", ...problem(error) }]
      }
      if (turn.current !== mine) return
      setMessages(next)
      setIsLoading(false)
    },
    [open]
  )

  useEffect(() => {
    if (currentSession()) loadConversation(currentSession())
  }, [loadConversation])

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

  return { messages, isLoading, sessionId, answered, sendMessage, loadConversation, showExample, startNewConversation }
}
