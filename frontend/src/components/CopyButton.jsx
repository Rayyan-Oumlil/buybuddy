import { useState } from "react"
import { Check, Copy } from "lucide-react"

import { t } from "@/lib/text"

export const CopyButton = ({ text }) => {
  const [state, setState] = useState("ready")

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text)
      setState("copied")
    } catch (error) {
      console.error("Copy failed:", error)
      setState("failed")
    }
  }

  return (
    <button className="btn go" type="button" onClick={copy}>
      {state === "copied" ? <Check size={17} aria-hidden="true" /> : <Copy size={17} aria-hidden="true" />}
      <span role="status">{{ ready: t.copy, copied: t.copied, failed: t.copyFailed }[state]}</span>
    </button>
  )
}
