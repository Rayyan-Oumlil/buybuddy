import { useContext, useState } from "react"
import { Heart as Icon } from "lucide-react"

import { SavedOffers } from "@/hooks/useSaved"
import { t } from "@/lib/text"

export const Heart = ({ offer }) => {
  const saved = useContext(SavedOffers)
  const [busy, setBusy] = useState(false)
  if (!saved || !offer.link?.startsWith("/api/")) return null
  const on = Boolean(saved.find(offer))

  const toggle = async () => {
    setBusy(true)
    await saved.toggle(offer)
    setBusy(false)
  }

  return (
    <button className="btn icon heart" type="button" disabled={busy} aria-pressed={on} aria-label={t.saveOffer(offer.name)} title={on ? t.unsave : t.save} onClick={toggle}>
      <Icon size={19} aria-hidden="true" fill={on ? "#C2413A" : "none"} color={on ? "#C2413A" : "currentColor"} />
    </button>
  )
}
