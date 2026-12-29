import { useEffect, useRef, useState } from "react"

import { priceValue, summarize } from "@/lib/format"
import { EXAMPLES } from "@/lib/exampleResult"
import { AskBar } from "./AskBar"
import { Tag } from "./Logo"
import { BestOffer, OfferList, PriceLine } from "./Offers"
import { Art } from "./ProductPicture"

const STEPS = ["Reading your request", "Searching the shops", "Comparing prices"]

const Working = () => {
  const [step, setStep] = useState(0)

  useEffect(() => {
    const timer = setInterval(() => setStep((now) => Math.min(now + 1, STEPS.length - 1)), 1500)
    return () => clearInterval(timer)
  }, [])

  return (
    <div role="status" style={{ display: "flex", flexDirection: "column", gap: 14 }}>
      <div className="say">
        <Tag mood="look" />
        <span>
          {STEPS.map((label, index) => (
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

const Reply = ({ message, question, highestFirst, onRetry, onExample }) => {
  if (message.paused) {
    return (
      <Problem title="Live search is paused" mood="sleep" text="I can't look up prices right now. Your question is fine. You can still try an example.">
        <ExampleChips onExample={onExample} />
      </Problem>
    )
  }
  if (message.error && message.products.length === 0) {
    return (
      <Problem title="That didn't go through" mood="sleep" fill="#C2413A" text={message.error}>
        {question && <button className="btn solid" onClick={() => onRetry(question)}>Try again</button>}
      </Problem>
    )
  }

  const summary = summarize(message.products)
  const [best, ...rest] = summary.offers
  const art = message.isExample ? message.id.split("-")[0] : undefined
  const text =
    message.content ||
    (message.isExample
      ? `${best.platform} has the best price, ${summary.saving} under the highest offer.`
      : !best && "I couldn't find anything for that. Try different words.")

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
          <BestOffer offer={best} saving={summary.saving} art={art} />
          <OfferList offers={highestFirst ? byPriceDown(rest) : rest} lowest={best.price} art={art} />
        </>
      )}
    </>
  )
}

const byPriceDown = (offers) => [...offers].sort((a, b) => (priceValue(b.price) ?? 0) - (priceValue(a.price) ?? 0))

export const Chat = ({ chat, liveSearch }) => {
  const { messages, isLoading, sendMessage, showExample } = chat
  const [highestFirst, setHighestFirst] = useState(false)
  const lastQuestion = useRef(null)

  const last = messages[messages.length - 1]
  const hasResults = last?.role === "assistant" && last.products.length > 0

  useEffect(() => {
    setHighestFirst(false)
    // The question goes to the top, so an answer is read from its beginning.
    lastQuestion.current?.scrollIntoView({ block: "start" })
  }, [messages.length])

  const pick = (key) => (liveSearch === false ? showExample(key) : sendMessage(EXAMPLES[key].question))
  const lastAsk = messages.map((m) => m.role).lastIndexOf("user")

  if (messages.length === 0 && !isLoading) {
    return (
      <div className="feed">
        <div style={{ margin: "auto", width: "100%", maxWidth: 660, display: "flex", flexDirection: "column", gap: 20, alignItems: "center", textAlign: "center", paddingBottom: 40 }}>
          <Tag size={112} />
          <h1 className="d" style={{ fontSize: 34 }}>What are we buying?</h1>
          <AskBar label="What do you want to buy?" placeholder="A product, and your budget" onSend={sendMessage} autoFocus />
          {liveSearch === false && (
            <p role="status" className="ex" style={{ alignSelf: "center" }}>Live search is paused. These open examples.</p>
          )}
          <div className="picks">
            {Object.entries(EXAMPLES).map(([key, example]) => (
              <button className="pick" key={key} onClick={() => pick(key)}>
                <span className="pic"><Art kind={key} size={64} /></span>
                <b>{example.label}</b>
                <span className="m">{example.question.match(/under.*/)?.[0]}</span>
              </button>
            ))}
          </div>
        </div>
      </div>
    )
  }

  return (
    <>
      <div className="feed" aria-live="polite">
        <div className="col">
          {messages.map((message, index) =>
            message.role === "user" ? (
              <div className="me" key={message.id} ref={index === lastAsk ? lastQuestion : undefined}>{message.content}</div>
            ) : (
              <Reply
                key={message.id}
                message={message}
                question={messages[index - 1]?.content}
                highestFirst={highestFirst}
                onRetry={sendMessage}
                onExample={showExample}
              />
            )
          )}
          {isLoading && <Working />}
        </div>
      </div>
      <div className="dock">
        {hasResults && !last.isExample && (
          <div className="chips">
            <button className="btn" onClick={() => sendMessage("something cheaper")}>Something cheaper</button>
            <button className="btn" onClick={() => setHighestFirst((now) => !now)}>
              {highestFirst ? "Price: high to low" : "Price: low to high"}
            </button>
            <button className="btn" onClick={() => sendMessage("I don't like it")}>Show me others</button>
          </div>
        )}
        <AskBar label="Message BuyBuddy" placeholder="Ask a follow-up" onSend={sendMessage} disabled={isLoading} />
      </div>
    </>
  )
}
