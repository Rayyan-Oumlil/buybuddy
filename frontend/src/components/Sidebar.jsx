import { CircleUser, Pencil, Plus, Trash2 } from "lucide-react"

import { switchLanguage, t } from "@/lib/text"
import { Logo } from "./Logo"

export const Sidebar = ({ className = "side", history, currentId, email, onAccount, onHome, onNew, onOpen, onAll, onSaved, onRename, onDelete }) => (
  <aside className={className}>
    <Logo onClick={onHome} />
    <button className="btn new" onClick={onNew}>
      <Plus size={18} strokeWidth={2.2} aria-hidden="true" />
      {t.newSearch}
    </button>
    <div className="hlist">
      {history.failed && <p className="m" role="alert" style={{ fontSize: 13, padding: "0 10px" }}>{t.historyFailed}</p>}
      {!history.failed && history.items.length === 0 && (
        <p className="m" style={{ fontSize: 13, lineHeight: 1.6, padding: "0 10px" }}>{t.noSearches}</p>
      )}
      {history.items.map((item) => (
        <div className={item.id === currentId ? "hrow sel" : "hrow"} key={item.id}>
          <button className="hbtn" onClick={() => onOpen(item.id)}>
            {item.title}
            <span className="m" style={{ display: "block", fontSize: 12 }}>{item.offer ? t.from(item.offer.price) : item.when}</span>
          </button>
          <button className="btn icon" aria-label={`${t.rename} ${item.title}`} onClick={() => onRename(item)}>
            <Pencil size={16} aria-hidden="true" />
          </button>
          <button className="btn icon" aria-label={`${t.delete} ${item.title}`} onClick={() => onDelete(item)}>
            <Trash2 size={16} aria-hidden="true" />
          </button>
        </div>
      ))}
    </div>
    <button className="btn new" style={{ border: 0, margin: 0 }} onClick={onAll}>{t.allSearches}</button>
    <button className="btn new" style={{ border: 0, margin: 0 }} onClick={onSaved}>{t.savedOffers}</button>
    <button className="btn new" style={{ border: 0, margin: 0 }} onClick={switchLanguage}>{t.other}</button>
    {email !== undefined && (
      <button className="btn new" style={{ border: 0, margin: 0 }} onClick={onAccount} title={email ?? undefined}>
        <CircleUser size={18} aria-hidden="true" style={{ flex: "none" }} />
        <span style={{ overflow: "hidden", textOverflow: "ellipsis" }}>{email ?? t.signIn}</span>
      </button>
    )}
  </aside>
)
