import { useState, useRef, useEffect } from 'react'
import { useChatStore } from '../store/chatStore'
import { WebSocketClient, WebSocketMessage } from '../services/websocket'
import MessageBubble from './MessageBubble'

interface ChatWindowProps {
  conversationId: string
  userId: string
}

const ChatWindow = ({ conversationId, userId }: ChatWindowProps) => {
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [streamingMessage, setStreamingMessage] = useState('')
  const [wsConnected, setWsConnected] = useState(false)
  const [error, setError] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const wsClientRef = useRef<WebSocketClient | null>(null)
  const { getConversationMessages, addMessage, llmConfig } = useChatStore()

  const messages = getConversationMessages(conversationId)
  const token = localStorage.getItem('token') || ''

  // Initialize WebSocket connection
  useEffect(() => {
    if (!token) return

    const wsClient = new WebSocketClient(token, conversationId)
    wsClientRef.current = wsClient

    wsClient
      .connect(
        (message: WebSocketMessage) => handleWebSocketMessage(message),
        (error: string) => {
          setError(error)
          console.error('WebSocket error:', error)
        },
        () => setWsConnected(false),
      )
      .then(() => setWsConnected(true))
      .catch((e) => {
        console.error('Failed to connect WebSocket:', e)
        setError('Failed to connect. Using fallback mode.')
      })

    return () => {
      wsClient.disconnect()
    }
  }, [conversationId, token])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, streamingMessage])

  const handleWebSocketMessage = (message: WebSocketMessage) => {
    switch (message.type) {
      case 'start':
        setStreamingMessage('')
        setLoading(true)
        break

      case 'token':
        setStreamingMessage((prev) => prev + message.data)
        break

      case 'complete':
        // Save complete message
        const assistantMessage = {
          id: `assistant-${Date.now()}`,
          role: 'assistant' as const,
          content: message.data,
          timestamp: new Date().toISOString(),
        }
        addMessage(conversationId, assistantMessage)
        setStreamingMessage('')
        setLoading(false)
        setError('')
        break

      case 'error':
        setError(message.data)
        setLoading(false)
        setStreamingMessage('')
        break
    }
  }

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || !llmConfig || !wsConnected) return

    // Add user message to UI
    const userMessage = {
      id: `user-${Date.now()}`,
      role: 'user' as const,
      content: input,
      timestamp: new Date().toISOString(),
    }
    addMessage(conversationId, userMessage)

    const message = input
    setInput('')
    setError('')

    // Send via WebSocket
    if (wsClientRef.current) {
      wsClientRef.current.send(message, true)
    }
  }

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="px-6 py-4 border-b border-gray-200 bg-white">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-gray-900">Chat</h2>
          <div className="flex items-center gap-2">
            <div
              className={`h-2 w-2 rounded-full ${
                wsConnected ? 'bg-green-500' : 'bg-red-500'
              }`}
            />
            <span className="text-xs text-gray-600">
              {wsConnected ? 'Connected' : 'Disconnected'}
            </span>
          </div>
        </div>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.length === 0 && !streamingMessage ? (
          <div className="flex items-center justify-center h-full text-gray-500">
            Start typing to begin a conversation...
          </div>
        ) : (
          <>
            {messages.map((msg) => (
              <MessageBubble key={msg.id} message={msg} />
            ))}
            {streamingMessage && (
              <div className="flex justify-start">
                <div className="max-w-xs lg:max-w-md px-4 py-2 rounded-lg bg-gray-200 text-gray-900 rounded-bl-none">
                  <p className="break-words">{streamingMessage}</p>
                  <span className="text-xs text-gray-600 block mt-1">
                    ⏳ Generating...
                  </span>
                </div>
              </div>
            )}
            {error && (
              <div className="flex justify-center">
                <div className="bg-red-50 text-red-700 px-4 py-2 rounded-lg text-sm">
                  {error}
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </>
        )}
      </div>

      {/* Input Area */}
      <div className="border-t border-gray-200 p-6 bg-white">
        {!wsConnected && (
          <div className="mb-3 p-3 bg-yellow-50 border border-yellow-200 rounded-lg text-sm text-yellow-800">
            WebSocket disconnected. Attempting to reconnect...
          </div>
        )}
        <form onSubmit={handleSendMessage} className="flex gap-4">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type your message..."
            disabled={loading || !llmConfig || !wsConnected}
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
          />
          <button
            type="submit"
            disabled={loading || !llmConfig || !input.trim() || !wsConnected}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400"
          >
            {loading ? '⏳ Sending...' : 'Send'}
          </button>
        </form>
        {!llmConfig && (
          <p className="text-red-500 text-sm mt-2">Please configure an LLM in Settings</p>
        )}
      </div>
    </div>
  )
}

export default ChatWindow
