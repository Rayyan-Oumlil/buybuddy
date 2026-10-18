import { Plus, MessageSquare, Trash2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import { useEffect, useState } from "react"
import { ScrollArea } from "@/components/ui/scroll-area"
import { toast } from "@/hooks/use-toast"
import axios from "axios"

const API_BASE_URL = "/api/v1"

export const ConversationSidebar = ({
  onNewConversation,
  onLoadConversation,
  currentSessionId,
  onOpenProfile,
}) => {
  const [conversations, setConversations] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [editingSessionId, setEditingSessionId] = useState(null)
  const [editTitle, setEditTitle] = useState("")
  const [clickTimeout, setClickTimeout] = useState(null)

  useEffect(() => {
    loadConversations()
  }, [])

  // Rafraîchir la liste quand le sessionId change (nouvelle conversation créée)
  useEffect(() => {
    if (currentSessionId) {
      // Petit délai pour laisser le temps au backend de sauvegarder
      const timer = setTimeout(() => {
        loadConversations()
      }, 500)
      return () => clearTimeout(timer)
    }
  }, [currentSessionId])

  // Cleanup timeout on unmount
  useEffect(() => {
    return () => {
      if (clickTimeout) {
        clearTimeout(clickTimeout)
      }
    }
  }, [clickTimeout])

  const loadConversations = async () => {
    setIsLoading(true)
    try {
      console.log("🔄 [Sidebar] Loading conversations...")
      console.log("🔄 [Sidebar] API URL:", `${API_BASE_URL}/history/conversations?limit=50`)
      const response = await axios.get(`${API_BASE_URL}/history/conversations?limit=50`, {
        timeout: 10000, // 10 second timeout
        headers: {
          'Content-Type': 'application/json',
        }
      })
      console.log("✅ [Sidebar] Response received:", response.status, response.data?.length || 0, "conversations")
      const data = response.data || []
      
      if (!Array.isArray(data)) {
        console.error("❌ [Sidebar] Response is not an array:", data)
        setConversations([])
        setIsLoading(false)
        return
      }
      
      // Group by session_id and keep the conversation with custom_title if available, otherwise the first one
      const uniqueConversations = Object.values(
        data.reduce((acc, conv) => {
          if (!conv.session_id) {
            console.warn("⚠️ [Sidebar] Conversation without session_id:", conv)
            return acc
          }
          if (!acc[conv.session_id]) {
            acc[conv.session_id] = conv
          } else {
            // If current conversation has a custom_title and the stored one doesn't, use current
            // Or if current is more recent and has custom_title, use it
            if (conv.custom_title && !acc[conv.session_id].custom_title) {
              acc[conv.session_id] = conv
            } else if (conv.custom_title && acc[conv.session_id].custom_title) {
              // If both have custom_title, prefer the more recent one
              const convTime = new Date(conv.timestamp || conv.created_at || 0).getTime()
              const accTime = new Date(acc[conv.session_id].timestamp || acc[conv.session_id].created_at || 0).getTime()
              if (convTime > accTime) {
                acc[conv.session_id] = conv
              }
            }
          }
          return acc
        }, {})
      )
      
      console.log("✅ [Sidebar] Unique conversations:", uniqueConversations.length)
      setConversations(uniqueConversations)
    } catch (error) {
      console.error("❌ [Sidebar] Error loading conversations:", error)
      console.error("❌ [Sidebar] Error details:", error.response?.data || error.message)
      setConversations([]) // Set empty array on error
      toast({
        title: "Error",
        description: error.response?.data?.detail || error.message || "Unable to load history",
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  const deleteConversation = async (sessionId, e) => {
    e.stopPropagation() // Empêcher le chargement de la conversation
    
    if (!confirm("Are you sure you want to delete this conversation?")) {
      return
    }

    try {
      // Supprimer sur le backend
      await axios.delete(`${API_BASE_URL}/history/conversation/${sessionId}`)
      
      // Supprimer localement
      setConversations(prev => prev.filter(conv => conv.session_id !== sessionId))
      
      toast({
        title: "Conversation deleted",
        description: "The conversation has been deleted from history",
      })
      
      // Si c'était la conversation actuelle, créer une nouvelle
      if (currentSessionId === sessionId) {
        onNewConversation()
      }
    } catch (error) {
      console.error("Error deleting conversation:", error)
      const errorMessage = error.response?.data?.detail || error.message || "Unable to delete conversation"
      toast({
        title: "Error",
        description: errorMessage,
        variant: "destructive",
      })
    }
  }

  const handleDoubleClick = (conv, e) => {
    e.preventDefault()
    e.stopPropagation()
    
    // Clear any pending single click
    if (clickTimeout) {
      clearTimeout(clickTimeout)
      setClickTimeout(null)
    }
    
    setEditingSessionId(conv.session_id)
    setEditTitle(conv.custom_title || generateTitle(conv.user_message, conv.custom_title))
  }
  
  const handleSingleClick = (sessionId) => {
    // Only load conversation if not editing
    if (editingSessionId !== sessionId) {
      // Use a small delay to detect if it's actually a double click
      const timeout = setTimeout(() => {
        if (editingSessionId !== sessionId) {
          onLoadConversation(sessionId)
        }
      }, 200)
      setClickTimeout(timeout)
    }
  }

  const handleTitleSave = async (sessionId, e) => {
    e.stopPropagation()
    if (e.key === "Enter") {
      try {
        await axios.patch(`${API_BASE_URL}/history/conversation/${sessionId}/title`, null, {
          params: { title: editTitle }
        })
        
        // Update locally - ensure custom_title is properly set
        const trimmedTitle = editTitle.trim() || null
        setConversations(prev => prev.map(conv => 
          conv.session_id === sessionId 
            ? { ...conv, custom_title: trimmedTitle }
            : conv
        ))
        
        setEditingSessionId(null)
        setEditTitle("")
        
        // Reload conversations to ensure we have the latest data from backend
        setTimeout(() => {
          loadConversations()
        }, 100)
        
        toast({
          title: "Title updated",
          description: "The conversation title has been updated",
        })
      } catch (error) {
        console.error("Error updating title:", error)
          toast({
            title: "Error",
            description: "Unable to update title",
            variant: "destructive",
          })
      }
    } else if (e.key === "Escape") {
      setEditingSessionId(null)
      setEditTitle("")
    }
  }

  const formatDate = (timestamp) => {
    if (!timestamp) return ""
    const date = new Date(timestamp)
    const now = new Date()
    const diff = now.getTime() - date.getTime()
    const days = Math.floor(diff / (1000 * 60 * 60 * 24))

    // Format time in 24h format (HH:MM)
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    const time24h = `${hours}:${minutes}`

    // For today, show "Today, HH:MM"
    if (days === 0) {
      return `Today, ${time24h}`
    }
    
    // For yesterday, show "Yesterday, HH:MM"
    if (days === 1) {
      return `Yesterday, ${time24h}`
    }
    
    // For dates within the current year, show "Month Day, HH:MM" (e.g., "Jan 15, 14:30")
    // For older dates, show "Month Day, Year, HH:MM" (e.g., "Jan 15, 2023, 14:30")
    const currentYear = now.getFullYear()
    const dateYear = date.getFullYear()
    
    if (dateYear === currentYear) {
      const dateStr = date.toLocaleDateString("en-US", { month: "short", day: "numeric" })
      return `${dateStr}, ${time24h}`
    } else {
      const dateStr = date.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" })
      return `${dateStr}, ${time24h}`
    }
  }

  const generateTitle = (message, customTitle) => {
    // Always prioritize custom_title if it exists
    if (customTitle) return customTitle
    if (!message) return "New conversation"
    
    // Extract product keywords
    const productKeywords = ["laptop", "phone", "dress", "robe", "shoes", "chaussures", "air force", "nike", "iphone", "smartphone"]
    const lowerMessage = message.toLowerCase()
    
    for (const keyword of productKeywords) {
      if (lowerMessage.includes(keyword)) {
        const index = lowerMessage.indexOf(keyword)
        const start = Math.max(0, index - 10)
        const end = Math.min(message.length, index + keyword.length + 20)
        return message.substring(start, end).trim() || message.substring(0, 30) + "..."
      }
    }
    
    return message.length > 30 ? message.substring(0, 30) + "..." : message
  }

  return (
    <div className="w-64 bg-sidebar border-r border-white/5 flex flex-col h-screen flex-shrink-0 fixed left-0 top-0 bottom-0">
      {/* Logo */}
      <div className="w-full p-2 border-b border-white/5 bg-sidebar">
        <img 
          src="/logo.png" 
          alt="BuyBuddy Logo" 
          className="w-full h-auto object-contain"
          style={{ backgroundColor: 'transparent' }}
        />
      </div>
      
      <div className="p-4">
        <Button
          onClick={onNewConversation}
          className="w-full bg-sidebar-accent hover:bg-sidebar-accent/80 text-sidebar-accent-foreground"
          size="sm"
        >
          <Plus className="w-4 h-4 mr-2" />
                New Conversation
        </Button>
      </div>

      <ScrollArea className="flex-1 p-2">
        <div className="space-y-1">
          {isLoading ? (
            <div className="p-4 text-center text-sm text-gray-400">
              Loading...
            </div>
          ) : conversations.length === 0 ? (
            <div className="p-4 text-center text-sm text-gray-400">
              No conversations
            </div>
          ) : (
            conversations.map((conv) => (
              <div
                key={conv.session_id}
                className={`relative w-full rounded-lg transition-colors hover:bg-sidebar-accent group ${
                  currentSessionId === conv.session_id ? "bg-sidebar-accent" : ""
                }`}
              >
                <button
                  onClick={(e) => {
                    e.preventDefault()
                    handleSingleClick(conv.session_id)
                  }}
                  onDoubleClick={(e) => handleDoubleClick(conv, e)}
                  className="w-full text-left p-3 flex items-start gap-2 pr-10"
                >
                  <MessageSquare className={`w-4 h-4 transition-colors flex-shrink-0 ${
                    currentSessionId === conv.session_id ? "text-white" : "text-gray-400"
                  }`} style={{ marginTop: '2px' }} />
                  <div className="flex-1 min-w-0">
                    {editingSessionId === conv.session_id ? (
                      <input
                        type="text"
                        value={editTitle}
                        onChange={(e) => setEditTitle(e.target.value)}
                        onKeyDown={(e) => handleTitleSave(conv.session_id, e)}
                        onBlur={() => {
                          setEditingSessionId(null)
                          setEditTitle("")
                        }}
                        className="w-full bg-transparent border border-gray-600 rounded px-2 py-1 text-sm font-medium text-white focus:outline-none focus:border-white mb-1"
                        autoFocus
                        onClick={(e) => e.stopPropagation()}
                      />
                    ) : (
                      <p className={`text-sm font-medium leading-tight line-clamp-2 mb-1 ${
                        currentSessionId === conv.session_id ? "text-white" : "text-gray-400"
                      }`}>
                        {generateTitle(conv.user_message, conv.custom_title)}
                      </p>
                    )}
                    <p className={`text-xs ${
                      currentSessionId === conv.session_id ? "text-white/70" : "text-gray-500"
                    }`}>
                      {formatDate(conv.timestamp || conv.created_at)}
                    </p>
                  </div>
                </button>
                <button
                  onClick={(e) => deleteConversation(conv.session_id, e)}
                  className={`absolute right-2 top-1/2 -translate-y-1/2 opacity-0 group-hover:opacity-100 transition-opacity p-1.5 rounded hover:bg-red-500/20 hover:text-red-400 ${
                    currentSessionId === conv.session_id ? "text-white" : "text-gray-400"
                  }`}
                  title="Delete"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))
          )}
        </div>
      </ScrollArea>

      {/* User Profile Section */}
      <div className="border-t border-white/5 p-3">
        <button
          className="w-full flex items-center gap-3 p-2 rounded-lg transition-colors hover:bg-sidebar-accent group"
          onClick={() => {
            if (onOpenProfile) {
              onOpenProfile()
            }
          }}
        >
          <div className="w-10 h-10 rounded-full bg-blue-600 flex items-center justify-center flex-shrink-0 shadow-md">
            <span className="text-white font-semibold text-sm">RO</span>
          </div>
          <div className="flex-1 min-w-0 text-left">
            <p className="text-sm font-medium text-white line-clamp-1">
              Rayyan Oumlil
            </p>
            <p className="text-xs text-white/70 line-clamp-1">
              rayyanoumlil@gmail.com
            </p>
          </div>
        </button>
      </div>
    </div>
  )
}
