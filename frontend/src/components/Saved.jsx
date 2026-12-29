import { ArrowUpRight } from "lucide-react"

import { day } from "@/lib/day"
import { safeLink } from "@/lib/format"
import { t } from "@/lib/text"
import { Heart } from "./Heart"
import { ProductPicture } from "./ProductPicture"
import { WithTax } from "./Taxes"

export const Saved = ({ email, saved, onSignIn, onSearch }) => (
  <div className="feed">
    <div className="col">
      <h1 className="d" style={{ fontSize: 32 }}>{t.savedOffers}</h1>
      {email === null && (
        <div className="card" style={{ alignItems: "flex-start" }}>
          <p className="m" style={{ lineHeight: 1.6 }}>{t.savedSignIn}</p>
          <button className="btn solid" onClick={onSignIn}>{t.signIn}</button>
        </div>
      )}
      {email && !saved.items && !saved.problem && <div className="sk" style={{ height: 160 }} />}
      {saved.items?.length === 0 && <p className="m">{t.noSaved}</p>}
      {saved.items?.length > 0 && (
        <>
          <p className="m" style={{ fontSize: 14 }}>{t.savedNote}</p>
          <div className="list" style={{ flex: "none" }}>
            {saved.items.map((offer) => (
              <div className="line" key={offer.id}>
                <div className="thumb">
                  <ProductPicture image={offer.image} size={40} />
                </div>
                <div style={{ minWidth: 0 }}>
                  <b className="name" style={{ fontSize: 14 }}>{offer.name}</b>
                  <div className="m" style={{ fontSize: 13 }}>{offer.platform} · {day(offer.at)}</div>
                  <button className="text" onClick={() => onSearch(offer.name.slice(0, 200))}>{t.searchAgain}</button>
                </div>
                <div className="cost">
                  <b>{offer.price}</b>
                  <WithTax offer={offer} country={offer.country} />
                </div>
                <div className="acts">
                  <Heart offer={offer} />
                  <a className="btn" href={safeLink(offer.link)} target="_blank" rel="noopener" aria-label={t.viewOffer(offer.name, offer.platform)}>
                    <span className="word">{t.view}</span>
                    <ArrowUpRight size={16} aria-hidden="true" />
                  </a>
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  </div>
)
