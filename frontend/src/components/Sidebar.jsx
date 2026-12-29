import { Pencil, Plus, Trash2 } from "lucide-react"

import { Logo } from "./Logo"

export const Sidebar = ({ className = "side", history, currentId, onHome, onNew, onOpen, onAll, onRename, onDelete }) => (
  <aside className={className}>
    <Logo onClick={onHome} />
    <button className="btn new" onClick={onNew}>
      <Plus size={18} strokeWidth={2.2} aria-hidden="true" />
      New search
    </button>
    <div className="hlist">
      {history.failed && <p className="m" role="alert" style={{ fontSize: 13, padding: "0 10px" }}>History could not be loaded.</p>}
      {!history.failed && history.items.length === 0 && (
        <p className="m" style={{ fontSize: 13, lineHeight: 1.6, padding: "0 10px" }}>Your searches will show up here.</p>
      )}
      {history.items.map((item) => (
        <div className={item.id === currentId ? "hrow sel" : "hrow"} key={item.id}>
          <button className="hbtn" onClick={() => onOpen(item.id)}>
            {item.title}
            <span className="m" style={{ display: "block", fontSize: 12 }}>{item.offer ? `from ${item.offer.price}` : item.when}</span>
          </button>
          <button className="btn icon" aria-label={`Rename ${item.title}`} onClick={() => onRename(item)}>
            <Pencil size={16} aria-hidden="true" />
          </button>
          <button className="btn icon" aria-label={`Delete ${item.title}`} onClick={() => onDelete(item)}>
            <Trash2 size={16} aria-hidden="true" />
          </button>
        </div>
      ))}
    </div>
    <button className="btn new" style={{ border: 0 }} onClick={onAll}>All searches</button>
  </aside>
)
