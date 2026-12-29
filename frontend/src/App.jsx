import { useEffect, useState } from "react"
import { Menu, Plus, Share2 } from "lucide-react"

import { Account } from "./components/Account"
import { Chat } from "./components/Chat"
import { HistoryDialog } from "./components/HistoryDialog"
import { Landing, NotFound } from "./components/Landing"
import { Privacy } from "./components/Privacy"
import { Saved } from "./components/Saved"
import { Searches } from "./components/Searches"
import { ShareDialog } from "./components/ShareDialog"
import { Shared } from "./components/Shared"
import { Sidebar } from "./components/Sidebar"
import { useAccount } from "./hooks/useAccount"
import { useChat } from "./hooks/useChat"
import { useHistory } from "./hooks/useHistory"
import { useRoute } from "./hooks/useRoute"
import { SavedOffers, useSaved } from "./hooks/useSaved"
import { api } from "./lib/api"
import { EXAMPLES } from "./lib/exampleResult"
import { t } from "./lib/text"

function App() {
  const [path, go] = useRoute()
  const [liveSearch, setLiveSearch] = useState(null) // null until the server says
  const [menuOpen, setMenuOpen] = useState(false)
  const [task, setTask] = useState(null)
  const chat = useChat()
  const [sharing, setSharing] = useState(false)
  const account = useAccount()
  const history = useHistory(chat.answered, account.email)
  const [googleSignIn, setGoogleSignIn] = useState(false)
  const saved = useSaved(account.email, () => go("/account"))

  useEffect(() => {
    api("/health")
      .then((health) => {
        setLiveSearch(health.live_search ?? null)
        setGoogleSignIn(Boolean(health.google_sign_in))
      })
      .catch((error) => console.error("Health check failed:", error))
  }, [])

  useEffect(() => {
    if (path === "/welcome") go("/app", { replace: true })
  }, [path, go])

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
        <Landing
          onOpen={openApp}
          onSearch={search}
          onTry={tryExample}
          onAccount={visit("/account")}
          onPrivacy={visit("/privacy")}
          email={account.email}
          liveSearch={liveSearch}
        />
      </div>
    )
  }
  if (path === "/privacy") {
    return (
      <div className="w">
        <Privacy onHome={visit("/")} />
      </div>
    )
  }
  if (path.startsWith("/s/")) {
    return (
      <div className="w">
        <Shared id={path.slice(3)} onHome={visit("/")} onOpen={newSearch} />
      </div>
    )
  }
  if (!["/app", "/welcome", "/searches", "/saved", "/account"].includes(path)) {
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
    email: account.email,
    onAccount: visit("/account"),
    onHome: visit("/"),
    onNew: newSearch,
    onOpen: openSearch,
    onAll: visit("/searches"),
    onSaved: visit("/saved"),
    onRename: ask("rename"),
    onDelete: ask("delete"),
  }
  const question = chat.messages.find((m) => m.role === "user")?.content
  const heading = { "/searches": t.searches, "/saved": t.savedOffers, "/account": t.yourAccount }[path] ?? (question || t.newSearch)
  const canShare = path === "/app" && chat.sessionId && !chat.isLoading && chat.messages.some((m) => m.products?.length > 0)

  const leave = async (action, form) => {
    await account.leave(action, form)
    chat.startNewConversation()
  }
  const remove = async (id) => {
    await history.remove(id)
    if (id === chat.sessionId) chat.startNewConversation()
  }

  return (
    <SavedOffers.Provider value={saved}>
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
            {canShare && (
              <button className="btn" onClick={() => setSharing(true)}>
                <Share2 size={17} aria-hidden="true" />
                {t.share}
              </button>
            )}
            <button className="btn icon ph" aria-label={t.newSearch} onClick={newSearch}>
              <Plus size={22} aria-hidden="true" />
            </button>
          </div>
          {path === "/searches" ? (
            <Searches history={history} onOpen={openSearch} onRename={ask("rename")} onDelete={ask("delete")} />
          ) : path === "/saved" ? (
            <Saved email={account.email} saved={saved} onSignIn={visit("/account")} onSearch={search} />
          ) : path === "/account" ? (
            <Account account={account} googleSignIn={googleSignIn} onDone={openApp} onLeave={leave} onPrivacy={visit("/privacy")} />
          ) : (
            <Chat chat={chat} liveSearch={liveSearch} />
          )}
        </main>
      </div>
      {saved.problem && <p className="toast" role="alert">{t.errors[saved.problem] ?? t.dialogFailed}</p>}
      {sharing && <ShareDialog sessionId={chat.sessionId} onClose={() => setSharing(false)} />}
      {task && <HistoryDialog task={task} onRename={history.rename} onDelete={remove} onClose={() => setTask(null)} />}
    </div>
    </SavedOffers.Provider>
  )
}

export default App
