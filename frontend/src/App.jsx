import { useState } from "react"
import { ChatInterface } from "./components/ChatInterface"
import { ConversationSidebar } from "./components/ConversationSidebar"
import { ProfilePage } from "./components/ProfilePage"
import { useChat } from "./hooks/useChat"
import { Toaster } from "./components/ui/toaster"

function App() {
  const chatHook = useChat()
  const [currentView, setCurrentView] = useState("chat") // "chat" or "profile"

  return (
    <div className="flex w-full h-screen bg-background overflow-hidden">
      <Toaster />
      <ConversationSidebar
        onNewConversation={chatHook.startNewConversation}
        onLoadConversation={chatHook.loadConversation}
        currentSessionId={chatHook.sessionId}
        onOpenProfile={() => setCurrentView("profile")}
      />
      <div className="flex-1 ml-64">
        {currentView === "chat" ? (
          <ChatInterface chatHook={chatHook} />
        ) : (
          <ProfilePage onBack={() => setCurrentView("chat")} />
        )}
      </div>
    </div>
  )
}

export default App
