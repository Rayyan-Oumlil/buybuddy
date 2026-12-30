import { ArrowUpRight } from "lucide-react"

import { compareWithUsual, formatLike, safeLink, shortNumber } from "@/lib/format"
import { language, t } from "@/lib/text"
import { Heart } from "./Heart"
import { ProductPicture } from "./ProductPicture"
import { TaxPicker, WithTax } from "./Taxes"

export const UsualPrice = ({ best, usual }) => {
  const level = compareWithUsual(best.amount, usual)
  if (!level) return null
  return <p className={level === "low" ? "deal" : "ex"} style={{ fontSize: 13 }}>{t.usual[level](formatLike(usual, best.price))}</p>
}

export const PriceLine = ({ summary, isExample, country }) => {
  const { offers, highest, marks } = summary
  if (marks.length === 0) return country === "ca" ? <TaxPicker /> : null
  const lowest = offers[0].price
  return (
    <div className="card" style={{ padding: "16px 18px", gap: 10 }}>
      <div style={{ display: "flex", justifyContent: "space-between", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
        <b style={{ fontSize: 14 }}>{t.compared(offers.length)}</b>
        {isExample ? <span className="ex">{t.exampleLine}</span> : <span className="m" style={{ fontSize: 13 }}>{t.leftOut}</span>}
      </div>
      <div className="scale" role="img" aria-label={t.range(lowest, highest)}>
        {marks.map((mark, index) => (
          <i key={index} style={{ left: `${mark}%`, background: index === 0 ? "#0B6B45" : "#8F8F87", zIndex: index === 0 ? 1 : 0 }} />
        ))}
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13 }}>
        <b className="g">{lowest} {t.cheapest}</b>
        <span className="m">{highest} {t.highest}</span>
      </div>
      {country === "ca" && <TaxPicker />}
    </div>
  )
}

const About = ({ offer, size }) => (
  <div className="m about" style={{ fontSize: size }}>
    <span>{offer.platform}</span>
    {offer.rating && (
      <span>
        <span className="hid">{t.stars(shortNumber(offer.rating, language), offer.reviews)}</span>
        <span aria-hidden="true">★ {shortNumber(offer.rating, language)}{offer.reviews ? ` (${shortNumber(offer.reviews, language)})` : ""}</span>
      </span>
    )}
    {offer.delivery && <span>{offer.delivery}</span>}
  </div>
)

export const BestOffer = ({ offer, art, action, country, label = t.best }) => {
  const link = safeLink(offer.link)
  return (
    <div className="best">
      <div className="pic">
        <ProductPicture image={offer.image} art={art} size={112} />
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 6, minWidth: 0 }}>
        <span style={{ display: "flex", gap: 6, alignItems: "center" }}>
          <span className="deal">{label}</span>
          {offer.pick && <span className="deal ours">{t.pick}</span>}
          <Heart offer={offer} />
        </span>
        <b className="name" style={{ fontSize: 19 }}>{offer.name}</b>
        <About offer={offer} size={14} />
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", paddingRight: 6 }}>
        <div>
          <b className="d" style={{ fontSize: 36, whiteSpace: "nowrap" }}>{offer.price}</b>
          <WithTax offer={offer} country={country} />
        </div>
        {action ??
          (link && (
            <a className="btn go" href={link} target="_blank" rel="noopener">
              {t.goToShop}
              <ArrowUpRight size={17} strokeWidth={2.2} aria-hidden="true" />
            </a>
          ))}
      </div>
    </div>
  )
}

export const OfferList = ({ offers, lowest, art, country }) => {
  if (offers.length === 0) return null
  return (
    <div className="list">
      {offers.map((offer, index) => {
        const link = safeLink(offer.link)
        const extra = offer.amount - lowest.amount
        return (
          <div className="line" key={`${offer.link}-${index}`}>
            <div className="thumb">
              <ProductPicture image={offer.image} art={art} size={40} />
            </div>
            <div style={{ minWidth: 0 }}>
              {offer.pick && <span className="deal ours" style={{ marginBottom: 4 }}>{t.pick}</span>}
              <b className="name" style={{ fontSize: 14 }}>{offer.name}</b>
              <About offer={offer} size={13} />
            </div>
            <div className="cost">
              <b>{offer.price}</b>
              {extra > 0 && <div className="m" style={{ fontSize: 12 }}>+{formatLike(extra, lowest.price)}</div>}
              <WithTax offer={offer} country={country} />
            </div>
            <div className="acts">
              <Heart offer={offer} />
              {link && (
                <a className="btn" href={link} target="_blank" rel="noopener" aria-label={t.viewOffer(offer.name, offer.platform)}>
                  <span className="word">{t.view}</span>
                  <ArrowUpRight size={16} aria-hidden="true" />
                </a>
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
}
