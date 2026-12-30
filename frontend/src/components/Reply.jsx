import { byRating, summarize } from "@/lib/format"
import { EXAMPLES } from "@/lib/exampleResult"
import { t } from "@/lib/text"
import { Tag } from "./Logo"
import { BestOffer, OfferList, PriceLine, UsualPrice } from "./Offers"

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

export const Reply = ({ message, question, rated, dearer, onRetry, onExample }) => {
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
  const [best, ...others] = summary.offers
  // The recommended offer comes right after the cheapest, so nobody has to look for it.
  const rest = rated ? byRating(others) : [...others.filter((o) => o.pick), ...others.filter((o) => !o.pick)]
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
          <PriceLine summary={summary} isExample={message.isExample} country={message.country} />
          <UsualPrice best={best} usual={message.usual} />
          <BestOffer offer={best} art={art} country={message.country} label={dearer ? t.bestHere : t.best} />
          <OfferList offers={rest} lowest={best} art={art} country={message.country} />
          {!message.isExample && <p className="m" style={{ fontSize: 13 }}>{t.checkPrice}</p>}
        </>
      )}
    </>
  )
}
