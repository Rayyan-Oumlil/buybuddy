import { ArrowUpRight } from "lucide-react"

import { formatLike, priceValue, safeLink } from "@/lib/format"
import { ProductPicture } from "./ProductPicture"

export const PriceLine = ({ summary, isExample }) => {
  const { priced, offers, highest, marks } = summary
  if (marks.length === 0) return null
  const lowest = offers[0].price
  return (
    <div className="card" style={{ padding: "16px 18px", gap: 10 }}>
      <div style={{ display: "flex", justifyContent: "space-between", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
        <b style={{ fontSize: 14 }}>{priced} prices compared</b>
        {isExample && <span className="ex">Example · made-up shops and prices</span>}
      </div>
      <div className="scale" role="img" aria-label={`Prices run from ${lowest} to ${highest}`}>
        {marks.map((mark, index) => (
          <i key={index} style={{ left: `${mark}%`, background: index === 0 ? "#0B6B45" : "#8F8F87" }} />
        ))}
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13 }}>
        <b className="g">{lowest} cheapest</b>
        <span className="m">{highest} highest</span>
      </div>
    </div>
  )
}

const about = (offer) => [offer.platform, offer.description].filter(Boolean).join(" · ")

export const BestOffer = ({ offer, saving, art, action }) => {
  const link = safeLink(offer.link)
  return (
    <div className="best">
      <div className="pic">
        <ProductPicture image={offer.image} art={art} size={112} />
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 6, minWidth: 0 }}>
        {priceValue(offer.price) > 0 && (
          <span className="deal">{saving ? `Best price · save ${saving}` : "Best price"}</span>
        )}
        <b className="name" style={{ fontSize: 19 }}>{offer.name}</b>
        <span className="m name" style={{ fontSize: 14 }}>{about(offer)}</span>
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", paddingRight: 6 }}>
        <b className="d" style={{ fontSize: 36 }}>{offer.price || "No price"}</b>
        {action ??
          (link && (
            <a className="btn go" href={link} target="_blank" rel="noopener noreferrer">
              Go to shop
              <ArrowUpRight size={17} strokeWidth={2.2} aria-hidden="true" />
            </a>
          ))}
      </div>
    </div>
  )
}

export const OfferList = ({ offers, lowest, art }) => {
  if (offers.length === 0) return null
  const low = priceValue(lowest)
  return (
    <div className="list">
      {offers.map((offer, index) => {
        const link = safeLink(offer.link)
        const extra = priceValue(offer.price) - low
        return (
          <div className="line" key={`${offer.link}-${index}`}>
            <div className="thumb">
              <ProductPicture image={offer.image} art={art} size={40} />
            </div>
            <div style={{ minWidth: 0 }}>
              <b className="name" style={{ fontSize: 14 }}>{offer.name}</b>
              <div className="m" style={{ fontSize: 13 }}>{offer.platform}</div>
            </div>
            <div style={{ textAlign: "right" }}>
              <b>{offer.price || "No price"}</b>
              {priceValue(offer.price) > 0 && low > 0 && extra > 0 && (
                <div className="m" style={{ fontSize: 12 }}>+{formatLike(extra, lowest)}</div>
              )}
            </div>
            {link ? (
              <a className="btn" href={link} target="_blank" rel="noopener noreferrer" aria-label={`View ${offer.name}`}>
                <span className="word">View</span>
                <ArrowUpRight size={16} aria-hidden="true" />
              </a>
            ) : (
              <span />
            )}
          </div>
        )
      })}
    </div>
  )
}
