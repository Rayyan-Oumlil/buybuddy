import { useState } from "react"

import { summarize } from "@/lib/format"
import { EXAMPLES } from "@/lib/exampleResult"
import { switchLanguage, t } from "@/lib/text"
import { AskBar } from "./AskBar"
import { Logo, Tag } from "./Logo"
import { BestOffer, OfferList } from "./Offers"

export const Landing = ({ onOpen, onSearch, onTry, onAccount, onPrivacy, email, liveSearch }) => {
  const [shown, setShown] = useState("headphones")
  const { offers } = summarize(EXAMPLES[shown].products)

  return (
    <>
      <header className="nav">
        <Logo onClick={() => window.scrollTo({ top: 0 })} />
        <span className="sp" />
        <a className="btn hide" href="#how" style={{ border: 0 }}>{t.how}</a>
        <button className="btn" onClick={switchLanguage} style={{ border: 0 }}>{t.other}</button>
        {email !== undefined && <button className="btn hide" onClick={onAccount} style={{ border: 0 }}>{email ? t.yourAccount : t.signIn}</button>}
        <button className="btn solid" onClick={onOpen}>{t.openApp}</button>
      </header>

      <main>
        <section className="hero">
          <h1 className="d">{t.title}</h1>
          <p className="sub m">{t.intro}</p>
          <AskBar label={t.what} placeholder={t.whatExample} onSend={onSearch} />
          {liveSearch === false && (
            <p role="status" className="ex" style={{ alignSelf: "center" }}>
              {t.pausedLanding}
            </p>
          )}
        </section>

        <div style={{ padding: "0 16px" }}>
          <div className="win">
            <div style={{ display: "flex", justifyContent: "space-between", gap: 10, alignItems: "center", flexWrap: "wrap" }}>
              <div className="chips">
                {Object.entries(EXAMPLES).map(([key, example]) => (
                  <button
                    key={key}
                    className={key === shown ? "btn solid" : "btn"}
                    aria-pressed={key === shown}
                    onClick={() => setShown(key)}
                  >
                    {example.label}
                  </button>
                ))}
              </div>
              <span className="ex">{t.example}</span>
            </div>
            <BestOffer
              offer={offers[0]}
              art={shown}
              action={<button className="btn go" onClick={() => onTry(shown)}>{t.trySearch}</button>}
            />
            <OfferList offers={offers.slice(1)} lowest={offers[0]} art={shown} />
          </div>
          <p className="m" style={{ textAlign: "center", fontSize: 13, paddingTop: 14 }}>{t.exampleShops}</p>
        </div>

        <section className="sec" id="how">
          <div className="three">
            {t.steps.map(([title, text], index) => (
              <div className="tile" key={title}>
                <span className="deal">{index + 1}</span>
                <h3 style={{ fontSize: 19, fontWeight: 700 }}>{title}</h3>
                <p className="m" style={{ lineHeight: 1.65, fontSize: 15 }}>{text}</p>
              </div>
            ))}
          </div>
        </section>

        <section style={{ marginTop: 88, background: "#0B6B45", color: "#fff", padding: "64px 20px", display: "flex", flexDirection: "column", alignItems: "center", gap: 20, textAlign: "center" }}>
          <Tag size={84} fill="#fff" ink="#0B6B45" />
          <h2 className="d" style={{ fontSize: 36 }}>{t.closing}</h2>
          <button className="btn" onClick={onOpen} style={{ minHeight: 52, padding: "0 28px" }}>{t.open}</button>
        </section>
      </main>

      <footer className="nav m" style={{ fontSize: 13 }}>
        <span className="sp">BuyBuddy</span>
        <button className="btn" onClick={onPrivacy} style={{ border: 0, fontSize: 13, color: "inherit" }}>{t.privacy}</button>
        <span>{t.demo}</span>
      </footer>
    </>
  )
}

export const NotFound = ({ onHome, onOpen, title = t.lost, text = t.lostText }) => (
  <>
    <header className="nav">
      <Logo onClick={onHome} />
    </header>
    <main className="hero" style={{ paddingTop: 110 }}>
      <Tag size={150} mood="sleep" />
      <h1 className="d" style={{ fontSize: 44 }}>{title}</h1>
      <p className="m">{text}</p>
      <button className="btn go" onClick={onOpen}>{t.open}</button>
    </main>
  </>
)
