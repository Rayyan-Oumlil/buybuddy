import { useCallback, useEffect, useState } from "react"

import { api } from "@/lib/api"
import { forgetSession, ownSessions } from "@/lib/ownSessions"
import { language, t } from "@/lib/text"

const when = (value) => {
  const date = new Date(value)
  const midnight = (d) => new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime()
  const days = Math.round((midnight(new Date()) - midnight(date)) / 86400000)
  if (days === 0) return t.today
  if (days === 1) return t.yesterday
  return date.toLocaleDateString(`${language}-CA`, { month: "short", day: "numeric" })
}

// The searches of the account, or without one, those this browser made. "changed" grows when there is a new answer.
export const useHistory = (changed, email) => {
  const [items, setItems] = useState([])
  const [failed, setFailed] = useState(false)

  const reload = useCallback(async () => {
    if (email === undefined) return
    const ids = ownSessions()
    try {
      const found = email || ids.length ? await api("/history", { params: email ? undefined : { ids: ids.join(",") } }) : []
      setItems(found.map((item) => ({ ...item, when: when(item.at) })))
      setFailed(false)
    } catch (error) {
      console.error("Error loading history:", error)
      setFailed(true)
    }
  }, [email])

  useEffect(() => {
    reload()
  }, [reload, changed])

  const rename = useCallback(
    async (id, title) => {
      await api(`/history/${id}`, { method: "PATCH", params: { title } })
      await reload()
    },
    [reload]
  )

  const remove = useCallback(async (id) => {
    await api(`/history/${id}`, { method: "DELETE" })
    forgetSession(id)
    setItems((prev) => prev.filter((item) => item.id !== id))
  }, [])

  return { items, failed, rename, remove }
}
