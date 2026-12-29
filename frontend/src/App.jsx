import { useEffect, useState } from "react"
import { Menu, Plus } from "lucide-react"

import { Chat } from "./components/Chat"
import { HistoryDialog } from "./components/HistoryDialog"
import { Landing, NotFound } from "./components/Landing"
import { Searches } from "./components/Searches"
import { Sidebar } from "./components/Sidebar"
import { useChat } from "./hooks/useChat"
import { useHistory } from "./hooks/useHistory"
import { useRoute } from "./hooks/useRoute"
import { api } from "./lib/api"
import { EXAMPLES } from "./lib/exampleResult"
import { t } from "./lib/text"

function App() {
  const [path, go] = useRoute()
  const [liveSearch, setLiveSearch] = useState(null) // null until the server says
  const [menuOpen, setMenuOpen] = useState(false)
  const [task, setTask] = useState(null)
  const chat = useChat()
  const history = useHistory(chat.answered)

  useEffect(() => {
    api("/health")
      .then((health) => setLiveSearch(health.live_search ?? null))
      .catch((error) => console.error("Health check failed:", error))
  }, [])

  const visit = (next) => () => {
    setMenuOpen(false)
    go(next)
  }
  const openApp = visit("/app")
  const newSearch = () => {
    chat.startNewConversation()
    openApp()
  }
  const openSearch = (id) => {
    openApp()
    chat.loadConversation(id)
  }
  const search = (text) => {
    newSearch()
    chat.sendMessage(text)
  }
  const tryExample = (key) => {
    if (liveSearch !== false) return search(EXAMPLES[key].question)
    openApp()
    chat.showExample(key)
  }

  if (path === "/") {
    return (
      <div className="w">
        <Landing onOpen={openApp} onSearch={search} onTry={tryExample} liveSearch={liveSearch} />
      </div>
    )
  }
  if (path !== "/app" && path !== "/searches") {
    return (
      <div className="w">
        <NotFound onHome={visit("/")} onOpen={openApp} />
      </div>
    )
  }

  const ask = (type) => (item) => {
    setMenuOpen(false)
    setTask({ type, item })
  }
  const sidebar = {
    history,
    currentId: path === "/app" ? chat.sessionId : null,
    onHome: visit("/"),
    onNew: newSearch,
    onOpen: openSearch,
    onAll: visit("/searches"),
    onRename: ask("rename"),
    onDelete: ask("delete"),
  }
  const heading =
    path === "/searches" ? t.searches : chat.messages.find((m) => m.role === "user")?.content || t.newSearch

  const remove = async (id) => {
    await history.remove(id)
    if (id === chat.sessionId) chat.startNewConversation()
  }

  return (
    <div className="w">
      <div className="shell">
        <Sidebar {...sidebar} />
        {menuOpen && (
          <>
            <div className="veil" onClick={() => setMenuOpen(false)} />
            <Sidebar {...sidebar} className="side drawer" />
          </>
        )}
        <main className="main">
          <div className="top">
            <button className="btn icon ph" aria-label={t.menu} onClick={() => setMenuOpen(true)}>
              <Menu size={22} aria-hidden="true" />
            </button>
            <span className="sp m" style={{ overflow: "hidden", whiteSpace: "nowrap", textOverflow: "ellipsis", minWidth: 0 }}>{heading}</span>
            <button className="btn icon ph" aria-label={t.newSearch} onClick={newSearch}>
              <Plus size={22} aria-hidden="true" />
            </button>
          </div>
          {path === "/searches" ? (
            <Searches history={history} onOpen={openSearch} onRename={ask("rename")} onDelete={ask("delete")} />
          ) : (
            <Chat chat={chat} liveSearch={liveSearch} />
          )}
        </main>
      </div>
      {task && <HistoryDialog task={task} onRename={history.rename} onDelete={remove} onClose={() => setTask(null)} />}
    </div>
  )
}

export default App
