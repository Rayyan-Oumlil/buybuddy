import { language, t } from "./text"

/** "Today", "Yesterday", or a short date. */
export const day = (value) => {
  const date = new Date(value)
  const midnight = (d) => new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime()
  const days = Math.round((midnight(new Date()) - midnight(date)) / 86400000)
  if (days === 0) return t.today
  if (days === 1) return t.yesterday
  return date.toLocaleDateString(`${language}-CA`, { month: "short", day: "numeric" })
}
