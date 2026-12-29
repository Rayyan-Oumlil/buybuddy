import { useState } from "react"
import { Pencil, Trash2 } from "lucide-react"

import { t } from "@/lib/text"
import { ProductPicture } from "./ProductPicture"

export const Searches = ({ history, onOpen, onRename, onDelete }) => {
  const [filter, setFilter] = useState("")
  const listed = history.items.filter((item) => item.title.toLowerCase().includes(filter.toLowerCase()))

  return (
    <div className="feed">
      <div className="col">
        <h1 className="d" style={{ fontSize: 32 }}>{t.yourSearches}</h1>
        <input className="field" aria-label={t.filter} placeholder={t.filter} value={filter} onChange={(event) => setFilter(event.target.value)} />
        {history.failed && <p className="m" role="alert">{t.historyFailed}</p>}
        {!history.failed && listed.length === 0 && (
          <p className="m">{history.items.length === 0 ? t.noSearches : t.noMatch}</p>
        )}
        {listed.length > 0 && (
          <div className="list" style={{ flex: "none" }}>
            {listed.map((item) => (
              <div className="row" key={item.id}>
                <div className="thumb">
                  <ProductPicture image={item.offer?.image} size={40} />
                </div>
                <button className="hbtn" onClick={() => onOpen(item.id)}>
                  <b>{item.title}</b>
                  <span className="m" style={{ display: "block", fontSize: 13 }}>
                    {item.when}
                    {item.offer && ` · ${t.from(item.offer.price)}`}
                  </span>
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
        )}
      </div>
    </div>
  )
}
