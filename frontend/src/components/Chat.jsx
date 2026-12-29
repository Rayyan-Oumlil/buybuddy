import { useEffect, useRef, useState } from "react"

import { byRating, summarize } from "@/lib/format"
import { EXAMPLES } from "@/lib/exampleResult"
import { t } from "@/lib/text"
import { AskBar } from "./AskBar"
import { Tag } from "./Logo"
import { BestOffer, OfferList, PriceLine } from "./Offers"
import { Art } from "./ProductPicture"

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

const ExampleChips = ({ onExample }) => (
  <div className="chips" style={{ justifyContent: "flex-start" }}>
    {Object.entries(EXAMPLES).map(([key, example]) => (
      <button className="btn" key={key} onClick={() => onExample(key)}>{example.label}</button>
    ))}
  </div>
)

const Problem = ({ title, text, mood, fill, children }) => (
  <div className="card" role="alert" style={{ alignItems: "flex-start" }}>
    <Tag size={72} mood={mood} fill={fill} />
    <h3 className="d" style={{ fontSize: 22 }}>{title}</h3>
    <p className="m" style={{ lineHeight: 1.6 }}>{text}</p>
    {children}
  </div>
)

const Reply = ({ message, question, rated, onRetry, onExample }) => {
  if (message.error) {
    const paused = message.error === "paused"
    return (
      <Problem title={paused ? t.pausedTitle : t.problem} mood="sleep" fill={paused ? undefined : "#C2413A"} text={t.errors[message.error] ?? t.errors.search_failed}>
        {question && !paused && <button className="btn solid" onClick={() => onRetry(question.content, question.action)}>{t.retry}</button>}
        {["paused", "daily_limit", "assistant_limit"].includes(message.error) && <ExampleChips onExample={onExample} />}
      </Problem>
    )
  }

  const summary = summarize(message.products)
  const [best, ...rest] = summary.offers
  const art = message.isExample ? message.id.split("-")[0] : undefined
  const text = message.content || (message.isExample && t.exampleReply(best.platform, summary.gap))

  return (
    <>
      {text && (
        <div className="say">
          <Tag size={32} />
          <span style={{ whiteSpace: "pre-wrap" }}>{text}</span>
        </div>
      )}
      {best && (
        <>
          <PriceLine summary={summary} isExample={message.isExample} />
          <BestOffer offer={best} art={art} />
          <OfferList offers={rated ? byRating(rest) : rest} lowest={best} art={art} />
          {!message.isExample && <p className="m" style={{ fontSize: 13 }}>{t.checkPrice}</p>}
        </>
      )}
    </>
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
            <button className="btn" onClick={() => setRated((now) => !now)}>{rated ? t.byPrice : t.byRating}</button>
          </div>
        )}
        <AskBar label={t.message} placeholder={t.followUp} onSend={(text) => sendMessage(text)} disabled={isLoading} />
      </div>
    </>
  )
}
