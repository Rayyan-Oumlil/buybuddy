import { t } from "@/lib/text"
import { Logo } from "./Logo"

export const Privacy = ({ onHome }) => (
  <>
    <header className="nav">
      <Logo onClick={onHome} />
    </header>
    <main className="col" style={{ maxWidth: 680, padding: "32px 20px 80px", gap: 24 }}>
      <h1 className="d" style={{ fontSize: 40 }}>{t.privacy}</h1>
      {t.privacyParts.map(([title, text]) => (
        <section key={title} style={{ display: "flex", flexDirection: "column", gap: 6 }}>
          <h2 style={{ fontSize: 19, fontWeight: 700 }}>{title}</h2>
          <p className="m" style={{ lineHeight: 1.65 }}>{text}</p>
        </section>
      ))}
    </main>
  </>
)
