import { useEffect, useRef, useState } from "react"

import { api } from "@/lib/api"
import { t } from "@/lib/text"
import { CopyButton } from "./CopyButton"

export const ShareDialog = ({ sessionId, onClose }) => {
  const dialog = useRef(null)
  const [link, setLink] = useState(null)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    dialog.current.showModal()
    api(`/history/${sessionId}/share`, { method: "POST" })
      .then(({ id }) => setLink(`${window.location.origin}/s/${id}`))
      .catch((error) => {
        console.error("Sharing failed:", error)
        setFailed(true)
      })
  }, [sessionId])

  return (
    <dialog ref={dialog} onCancel={onClose} aria-labelledby="share-title">
      <div className="card">
        <h2 id="share-title" className="d" style={{ fontSize: 22 }}>{t.shareTitle}</h2>
        <p className="m" style={{ lineHeight: 1.6 }}>{t.shareText}</p>
        {failed ? (
          <p role="alert" style={{ color: "#C2413A" }}>{t.dialogFailed}</p>
        ) : (
          <input className="field" readOnly aria-label={t.shareLink} value={link ?? t.shareWait} onFocus={(event) => event.target.select()} />
        )}
        <div style={{ display: "flex", gap: 8, justifyContent: "flex-end" }}>
          <button className="btn" type="button" onClick={onClose}>{t.close}</button>
          {link && <CopyButton text={link} />}
        </div>
      </div>
    </dialog>
  )
}
