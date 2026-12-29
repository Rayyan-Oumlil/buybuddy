import { useState } from "react"
import { ArrowUp } from "lucide-react"

import { t } from "@/lib/text"

export const AskBar = ({ label, placeholder, onSend, disabled, autoFocus }) => {
  const [text, setText] = useState("")

  const submit = (event) => {
    event.preventDefault()
    if (!text.trim() || disabled) return
    onSend(text.trim())
    setText("")
  }

  return (
    <form className="ask" onSubmit={submit}>
      <input
        aria-label={label}
        placeholder={placeholder}
        value={text}
        onChange={(event) => setText(event.target.value)}
        maxLength={500}
        autoFocus={autoFocus}
      />
      <button className="btn send" type="submit" aria-label={t.send} disabled={disabled}>
        <ArrowUp size={22} strokeWidth={2.4} aria-hidden="true" />
      </button>
    </form>
  )
}
