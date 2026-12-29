import { useCallback, useEffect, useState } from "react"
import axios from "axios"

import { ownSessions, seenOffers } from "@/lib/ownSessions"
import { conversationTitle, parseServerTime } from "@/lib/format"

const API = "/api/v1/history"

const when = (value) => {
  const date = parseServerTime(value)
  const midnight = (d) => new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime()
  const days = Math.round((midnight(new Date()) - midnight(date)) / 86400000)
  if (days === 0) return "Today"
  if (days === 1) return "Yesterday"
  return date.toLocaleDateString("en-US", { month: "short", day: "numeric" })
}

const fetchOne = async (id) => {
  const { data } = await axios.get(`${API}/conversations`, { params: { session_id: id }, timeout: 10000 })
  if (!data?.length) return null
  const row = data.find((r) => r.custom_title) || data[0]
  return {
    id,
    title: conversationTitle(row.user_message, row.custom_title),
    when: when(row.timestamp || row.created_at),
    offer: seenOffers()[id],
  }
}

// The searches this browser made. There are no accounts, so the ids live in local storage.
export const useHistory = (changed) => {
  const [items, setItems] = useState([])
  const [failed, setFailed] = useState(false)

  const reload = useCallback(async () => {
    try {
      const all = await Promise.all(ownSessions().map(fetchOne))
      setItems(all.filter(Boolean))
      setFailed(false)
    } catch (error) {
      console.error("Error loading history:", error)
      setFailed(true)
    }
  }, [])

  useEffect(() => {
    reload()
  }, [reload, changed])

  const rename = useCallback(
    async (id, title) => {
      await axios.patch(`${API}/conversation/${id}/title`, null, { params: { title } })
      await reload()
    },
    [reload]
  )

  const remove = useCallback(async (id) => {
    await axios.delete(`${API}/conversation/${id}`)
    setItems((prev) => prev.filter((item) => item.id !== id))
  }, [])

  return { items, failed, rename, remove }
}
