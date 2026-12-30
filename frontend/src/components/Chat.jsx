import { useEffect, useRef, useState } from "react"

import { EXAMPLES } from "@/lib/exampleResult"
import { cheaperShownBefore } from "@/lib/format"
import { t } from "@/lib/text"
import { AskBar } from "./AskBar"
import { Tag } from "./Logo"
import { Art } from "./ProductPicture"
import { Reply } from "./Reply"

const Working = () => {
  const [step, setStep] = useState(0)

  useEffect(() => {
    const timer = setInterval(() => setStep((now) => Math.min(now + 1, t.working.length - 1)), 1500)
    return () => clearInterval(timer)
  }, [])

  return (
    <div role="status" style={{ display: "flex", flexDirection: "column", gap: 14 }}>
      <div className="say">
        <Tag mood="look" />
        <span>
          {t.working.map((label, index) => (
            <span key={label} style={{ display: "block", color: index <= step ? "#141414" : "#8A8A83" }}>{label}</span>
          ))}
        </span>
      </div>
      <div className="sk" style={{ height: 182 }} />
      <div className="sk" style={{ height: 124 }} />
    </div>
  )
}

export const Chat = ({ chat, liveSearch }) => {
  const { messages, isLoading, sendMessage, showExample } = chat
  const [rated, setRated] = useState(false)
  const feed = useRef(null)
  const lastQuestion = useRef(null)

  // The buttons work on the last offers shown, even when the latest answer is only text.
  const hasResults = messages.some((m) => m.products?.length > 0 && !m.isExample)
  const failed = Boolean(messages[messages.length - 1]?.error)
  // A button that was just used would only repeat the same search.
  const lastSearch = messages[messages.findLastIndex((m) => m.products?.length > 0) - 1]?.content

  useEffect(() => {
    // The question goes to the top, so an answer is read from its beginning.
    if (feed.current && lastQuestion.current) feed.current.scrollTop = lastQuestion.current.offsetTop - 20
  }, [messages.length])

  const pick = (key) => (liveSearch === false ? showExample(key) : sendMessage(EXAMPLES[key].question))
  const lastAsk = messages.map((m) => m.role).lastIndexOf("user")

  if (messages.length === 0 && !isLoading) {
    return (
      <div className="feed">
        <div style={{ margin: "auto", width: "100%", maxWidth: 660, display: "flex", flexDirection: "column", gap: 20, alignItems: "center", textAlign: "center", paddingBottom: 40 }}>
          <Tag size={112} />
          <h1 className="d" style={{ fontSize: 34 }}>{t.buying}</h1>
          <AskBar label={t.what} placeholder={t.buyingExample} onSend={(text) => sendMessage(text)} autoFocus />
          {liveSearch === false && (
            <p role="status" className="ex" style={{ alignSelf: "center" }}>{t.pausedApp}</p>
          )}
          <div className="picks">
            {Object.entries(EXAMPLES).map(([key, example]) => (
              <button className="pick" key={key} onClick={() => pick(key)}>
                <span className="pic"><Art kind={key} size={64} /></span>
                <b>{example.label}</b>
                <span className="m">{example.question.match(/(under|moins).*/)?.[0]}</span>
              </button>
            ))}
          </div>
        </div>
      </div>
    )
  }

  return (
    <>
      <div className="feed" aria-live="polite" ref={feed}>
        <div className="col">
          {messages.map((message, index) =>
            message.role === "user" ? (
              <div className="me" key={message.id} ref={index === lastAsk ? lastQuestion : undefined}>{message.content}</div>
            ) : (
              <Reply
                key={message.id}
                message={message}
                question={messages[index - 1]}
                rated={rated}
                dearer={cheaperShownBefore(messages, index)}
                onRetry={sendMessage}
                onExample={showExample}
              />
            )
          )}
          {isLoading && <Working />}
        </div>
      </div>
      <div className="dock">
        {hasResults && !isLoading && !failed && (
          <div className="chips">
            <button className="btn" onClick={() => sendMessage(t.cheaper, "cheaper")}>{t.cheaper}</button>
            <button className="btn" onClick={() => sendMessage(t.others, "others")}>{t.others}</button>
            {lastSearch !== t.newOnly && <button className="btn" onClick={() => sendMessage(t.newOnly, "new")}>{t.newOnly}</button>}
            {lastSearch !== t.usedOnly && <button className="btn" onClick={() => sendMessage(t.usedOnly, "used")}>{t.usedOnly}</button>}
            <button className="btn" onClick={() => setRated((now) => !now)}>{rated ? t.byPrice : t.byRating}</button>
          </div>
        )}
        <AskBar label={t.message} placeholder={t.followUp} onSend={(text) => sendMessage(text)} disabled={isLoading} />
      </div>
    </>
  )
}
