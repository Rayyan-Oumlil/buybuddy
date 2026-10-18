import { User, Bot } from "lucide-react"

export const MessageBubble = ({ role, content }) => {
  const isUser = role === "user"

  // Always show the bubble, even if content is empty (for user messages)
  const displayContent = content || (isUser ? "" : "")

  return (
    <div className={`flex gap-3 ${isUser ? "justify-end" : "justify-start"} animate-fade-in`}>
      {!isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-white flex items-center justify-center shadow-card border border-gray-200">
          <Bot className="w-5 h-5 text-black" />
        </div>
      )}
      <div
        className={`max-w-[80%] px-4 py-3 rounded-2xl shadow-card transition-all duration-200 hover:shadow-hover ${
          isUser
            ? "bg-chat-user text-chat-user-foreground"
            : "bg-chat-assistant text-chat-assistant-foreground border border-gray-300"
        }`}
      >
        <p className="text-sm leading-relaxed whitespace-pre-wrap">{displayContent}</p>
      </div>
      {isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-white flex items-center justify-center shadow-card border border-gray-200">
          <User className="w-5 h-5 text-black" />
        </div>
      )}
    </div>
  )
}
