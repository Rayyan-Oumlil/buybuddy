import { useEffect, useRef, useState } from "react"

export const HistoryDialog = ({ task, onRename, onDelete, onClose }) => {
  const dialog = useRef(null)
  const [draft, setDraft] = useState(task.item.title)
  const [failed, setFailed] = useState(false)
  const [busy, setBusy] = useState(false)
  const renaming = task.type === "rename"

  useEffect(() => {
    dialog.current.showModal()
  }, [])

  const submit = async (event) => {
    event.preventDefault()
    if (renaming && !draft.trim()) return
    setBusy(true)
    try {
      await (renaming ? onRename(task.item.id, draft.trim()) : onDelete(task.item.id))
      onClose()
    } catch (error) {
      console.error("Error changing history:", error)
      setFailed(true)
      setBusy(false)
    }
  }

  return (
    <dialog ref={dialog} onCancel={onClose} aria-labelledby="history-dialog-title">
      <form className="card" onSubmit={submit}>
        <h2 id="history-dialog-title" className="d" style={{ fontSize: 22 }}>{renaming ? "Rename search" : "Delete this search?"}</h2>
        {renaming ? (
          <input className="field" aria-label="New name" value={draft} maxLength={80} onChange={(event) => setDraft(event.target.value)} autoFocus />
        ) : (
          <p className="m">“{task.item.title}” will be removed. This can&apos;t be undone.</p>
        )}
        {failed && <p role="alert" style={{ color: "#C2413A" }}>That didn&apos;t work. Try again.</p>}
        <div style={{ display: "flex", gap: 8, justifyContent: "flex-end" }}>
          <button className="btn" type="button" onClick={onClose}>Cancel</button>
          <button className="btn go" type="submit" disabled={busy} style={renaming ? undefined : { background: "#C2413A", borderColor: "#C2413A" }}>
            {renaming ? "Save" : "Delete"}
          </button>
        </div>
      </form>
    </dialog>
  )
}
