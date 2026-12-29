import { useState } from "react"

import { summarize } from "@/lib/format"
import { EXAMPLES } from "@/lib/exampleResult"
import { AskBar } from "./AskBar"
import { Logo, Tag } from "./Logo"
import { BestOffer, OfferList } from "./Offers"

const STEPS = [
  ["Say it", "One sentence, with a budget if you have one."],
  ["See the best price", "Offers come back sorted, with what you save."],
  ["Ask for more", "“Something cheaper” is enough to search again."],
]

export const Landing = ({ onOpen, onSearch, onTry, liveSearch }) => {
  const [shown, setShown] = useState("headphones")
  const { offers, saving } = summarize(EXAMPLES[shown].products)

  return (
    <>
      <header className="nav">
        <Logo onClick={() => window.scrollTo({ top: 0 })} />
        <span className="sp" />
        <a className="btn hide" href="#how" style={{ border: 0 }}>How it works</a>
        <button className="btn solid" onClick={onOpen}>Open app</button>
      </header>

      <main>
        <section className="hero">
          <h1 className="d">Don&apos;t pay more than you have to.</h1>
          <p className="sub m">Say what you want. BuyBuddy searches online shops and puts the best price first.</p>
          <AskBar label="What do you want to buy?" placeholder="wireless headphones under $150" onSend={onSearch} />
          {liveSearch === false && (
            <p role="status" className="ex" style={{ alignSelf: "center" }}>
              Live search is paused on this demo. Try an example below.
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
              <span className="ex">Example</span>
            </div>
            <BestOffer
              offer={offers[0]}
              saving={saving}
              art={shown}
              action={<button className="btn go" onClick={() => onTry(shown)}>Try this search</button>}
            />
            <OfferList offers={offers.slice(1)} lowest={offers[0].price} art={shown} />
          </div>
          <p className="m" style={{ textAlign: "center", fontSize: 13, paddingTop: 14 }}>Example with made-up shops and prices.</p>
        </div>

        <section className="sec" id="how">
          <div className="three">
            {STEPS.map(([title, text], index) => (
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
          <h2 className="d" style={{ fontSize: 36 }}>Your next buy, for less.</h2>
          <button className="btn" onClick={onOpen} style={{ minHeight: 52, padding: "0 28px" }}>Open BuyBuddy</button>
        </section>
      </main>

      <footer className="nav m" style={{ fontSize: 13 }}>
        <span className="sp">BuyBuddy</span>
        <span>Demo project</span>
      </footer>
    </>
  )
}

export const NotFound = ({ onHome, onOpen }) => (
  <>
    <header className="nav">
      <Logo onClick={onHome} />
    </header>
    <main className="hero" style={{ paddingTop: 110 }}>
      <Tag size={150} mood="sleep" />
      <h1 className="d" style={{ fontSize: 44 }}>Nothing on this shelf.</h1>
      <p className="m">The page you asked for doesn&apos;t exist.</p>
      <button className="btn go" onClick={onOpen}>Open BuyBuddy</button>
    </main>
  </>
)
