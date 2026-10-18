import { useState, useRef, useEffect } from "react"
import { Send, Loader2, ThumbsDown, Sparkles } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { MessageBubble } from "./MessageBubble"
import { ProductCard } from "./ProductCard"
import { PriceComparison } from "./PriceComparison"
import { useChat } from "@/hooks/useChat"

export const ChatInterface = ({ chatHook }) => {
  const [input, setInput] = useState("")
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)
  
  // Use chatHook from props or fallback to useChat
  const { messages, isLoading, sessionId, sendMessage } = chatHook || useChat()

  const scrollToBottom = () => {
    // Use setTimeout to ensure DOM is fully updated
    setTimeout(() => {
      messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
    }, 50)
  }

  useEffect(() => {
    // Scroll to bottom when messages change, but only if there are messages
    if (messages.length > 0) {
      // Delay to ensure DOM is fully updated, especially when loading conversations
      setTimeout(() => {
        scrollToBottom()
      }, 200)
    }
  }, [messages.length, messages])

  useEffect(() => {
    if (!isLoading && inputRef.current) {
      inputRef.current.focus()
    }
  }, [isLoading, messages])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!input.trim() || isLoading) return

    await sendMessage(input)
    setInput("")
    setTimeout(() => {
      inputRef.current?.focus()
    }, 0)
  }

  const handleSuggestionClick = (suggestion) => {
    setInput(suggestion)
    inputRef.current?.focus()
  }

  const handleNegativeFeedback = async () => {
    if (!sessionId || isLoading) return
    await sendMessage("I don't like it")
  }

  const suggestions = [
    "gaming laptop under 1500€",
    "Android smartphone",
    "wireless headphones",
  ]

  return (
    <div className="flex-1 flex flex-col h-full bg-background overflow-hidden">
      <div className="flex-1 overflow-y-auto pb-24">
        <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center min-h-[60vh] space-y-8 animate-fade-in pb-32">
              <div className="relative">
                <div className="w-20 h-20 rounded-full bg-white flex items-center justify-center shadow-hover">
                  <Sparkles className="w-10 h-10 text-blue-600" />
                </div>
                <div className="absolute -inset-4 bg-white opacity-20 blur-xl rounded-full animate-pulse"></div>
              </div>
              <div className="text-center space-y-2">
                <h1 className="text-4xl font-bold text-foreground">
                  BuyBuddy
                </h1>
                <p className="text-foreground/70 max-w-md">
                  Your intelligent assistant to find the best prices and compare products instantly
                </p>
              </div>
              <div className="space-y-2 w-full max-w-md">
                <p className="text-sm text-foreground text-center">Try for example:</p>
                <div className="space-y-2">
                  {suggestions.map((suggestion, index) => (
                    <button
                      key={index}
                      onClick={() => handleSuggestionClick(suggestion)}
                      className="w-full text-left p-3 rounded-lg bg-muted hover:bg-muted/90 transition-all duration-200 text-sm text-muted-foreground hover:shadow-card"
                    >
                      {suggestion}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            [...messages]
              .sort((a, b) => {
                // Sort by timestamp if available, otherwise by id
                const timeA = a.timestamp ? new Date(a.timestamp).getTime() : parseInt(a.id) || 0
                const timeB = b.timestamp ? new Date(b.timestamp).getTime() : parseInt(b.id) || 0
                return timeA - timeB
              })
              .map((message, messageIndex, sortedMessages) => {
              // Check if this message is a duplicate of the previous one
              const isDuplicate = messageIndex > 0 && 
                sortedMessages[messageIndex - 1].role === message.role &&
                sortedMessages[messageIndex - 1].content === message.content &&
                JSON.stringify(sortedMessages[messageIndex - 1].products) === JSON.stringify(message.products)
              
              if (isDuplicate) {
                return null // Skip duplicate messages
              }
              
              return (
                <div key={message.id} className="space-y-4">
                  <MessageBubble role={message.role} content={message.content || ""} />
                  {message.priceComparison && (
                    <div className="ml-11">
                      <PriceComparison
                        bestDeal={message.priceComparison.best_deal}
                        priceRange={message.priceComparison.price_range}
                        totalCompared={message.priceComparison.total_compared}
                      />
                    </div>
                  )}
                  {/* Don't display productMessage separately if it's already in content to avoid duplication */}
                  {message.products && message.products.length > 0 && (
                    <div className="ml-11 space-y-3">
                      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                        {message.products.map((product, index) => (
                          <ProductCard key={index} {...product} />
                        ))}
                      </div>
                      {message.role === "assistant" && (
                        <Button variant="outline" size="sm" className="text-white border-white/30 hover:bg-white/10 hover:text-white" onClick={handleNegativeFeedback} disabled={isLoading}>
                          <ThumbsDown className="w-4 h-4 mr-2" />
                          I don't like these results
                        </Button>
                      )}
                    </div>
                  )}
                  {message.error && (
                    <div className="ml-11 bg-destructive/10 border border-destructive/20 rounded-lg p-3 text-sm text-destructive">
                      {message.error}
                    </div>
                  )}
                </div>
              )
            }).filter(Boolean)
          )}
          {isLoading && (
            <div className="flex gap-3 justify-start animate-fade-in">
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gradient-primary flex items-center justify-center shadow-card">
                <Loader2 className="w-5 h-5 text-white animate-spin" />
              </div>
              <div className="bg-chat-assistant text-chat-assistant-foreground px-4 py-3 rounded-2xl shadow-card">
                <div className="flex gap-1">
                  <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce"></div>
                  <div
                    className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce"
                    style={{ animationDelay: "0.1s" }}
                  ></div>
                  <div
                    className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce"
                    style={{ animationDelay: "0.2s" }}
                  ></div>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>

      <div className="fixed bottom-0 left-64 right-0 py-8 pb-10">
        <div className="max-w-4xl mx-auto px-4">
          <form onSubmit={handleSubmit} className="flex gap-3 items-end justify-center">
            <div className="flex-1 max-w-2xl transition-all duration-500 ease-out">
              <Input
                ref={inputRef}
                type="text"
                      placeholder="What are you looking for today?"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                disabled={isLoading}
                className="w-full border-0 bg-muted focus:bg-muted focus:ring-0 rounded-full px-6 py-5 text-base text-muted-foreground transition-all duration-500 shadow-lg hover:shadow-xl focus:shadow-2xl placeholder:text-muted-foreground/60"
              />
            </div>
            <Button 
              type="submit" 
              disabled={!input.trim() || isLoading} 
              size="icon"
              className="h-11 w-11 rounded-full bg-primary hover:bg-primary/90 transition-all duration-300 shadow-lg hover:shadow-xl shrink-0 [&_svg]:text-white"
            >
              {isLoading ? (
                <Loader2 className="w-5 h-5 animate-spin" style={{ color: 'white' }} />
              ) : (
                <Send className="w-5 h-5" style={{ color: 'white' }} />
              )}
            </Button>
          </form>
        </div>
      </div>
    </div>
  )
}
