import { useEffect, useState } from "react"

import { api } from "@/lib/api"
import { cheaperShownBefore } from "@/lib/format"
import { t } from "@/lib/text"
import { toMessages } from "@/hooks/useChat"
import { NotFound } from "./Landing"
import { Logo } from "./Logo"
import { Reply } from "./Reply"

/** A search someone shared: to read, with no way to change it. */
export const Shared = ({ id, onHome, onOpen }) => {
  const [messages, setMessages] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    api(`/shared/${encodeURIComponent(id)}`)
      .then((turns) => setMessages(toMessages(turns)))
      .catch((failure) => {
        console.error("Shared search failed:", failure)
        setError(failure.code)
      })
  }, [id])

  if (error === "not_found") return <NotFound onHome={onHome} onOpen={onOpen} title={t.sharedGone} text={t.sharedGoneText} />

  return (
    <>
      <header className="nav">
        <Logo onClick={onHome} />
        <span className="sp" />
        <button className="btn solid" onClick={onOpen}>{t.ownSearch}</button>
      </header>
      <main className="col" style={{ padding: "8px 16px 64px" }}>
        <p className="ex">{t.sharedNote}</p>
        {!messages && !error && <div className="sk" role="status" aria-label={t.shareWait} style={{ height: 182 }} />}
        {error && <Reply message={{ error }} />}
        {messages?.map((message, index) =>
          message.role === "user" ? (
            <div className="me" key={message.id}>{message.content}</div>
          ) : (
            <Reply key={message.id} message={message} dearer={cheaperShownBefore(messages, index)} />
          )
        )}
      </main>
    </>
  )
}
