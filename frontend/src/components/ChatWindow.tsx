import { useState, useRef, useEffect, useCallback } from 'react'
import { useChatStore } from '../store/chatStore'
import { apiClient } from '../services/api'
import { WebSocketClient, WebSocketMessage } from '../services/websocket'
import MessageBubble from './MessageBubble'

interface ChatWindowProps {
  conversationId: string | null
  userId: string
  onConversationCreated: (id: string, title: string) => void
}

const ChatWindow = ({ conversationId, userId, onConversationCreated }: ChatWindowProps) => {
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [streamingMessage, setStreamingMessage] = useState('')
  const [wsConnected, setWsConnected] = useState(false)
  const [error, setError] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const wsClientRef = useRef<WebSocketClient | null>(null)
  const connectedIdRef = useRef<string | null>(null)
  const { getConversationMessages, addMessage, llmConfig } = useChatStore()

  const messages = conversationId ? getConversationMessages(conversationId) : []
  const token = localStorage.getItem('token') || ''

  const connectWebSocket = useCallback(
    (id: string) => {
      if (!token) return Promise.resolve()

      const wsClient = new WebSocketClient(token, id)
      wsClientRef.current = wsClient
      connectedIdRef.current = id

      return wsClient
        .connect(
          (message: WebSocketMessage) => handleWebSocketMessage(message, id),
          (err: string) => {
            setError(err)
            console.error('WebSocket error:', err)
          },
          () => setWsConnected(false),
        )
        .then(() => setWsConnected(true))
        .catch((e) => {
          console.error('Failed to connect WebSocket:', e)
          setError('Failed to connect. Please try again.')
        })
    },
    [token],
  )

  // Auto-connect whenever we already have a conversation (e.g. selected from history).
  // Skips reconnecting if handleSendMessage already connected this id manually
  // (the lazy-create-on-first-message path below).
  useEffect(() => {
    if (!token || !conversationId) return
    if (connectedIdRef.current === conversationId && wsClientRef.current) return

    connectWebSocket(conversationId)

    return () => {
      wsClientRef.current?.disconnect()
      wsClientRef.current = null
      connectedIdRef.current = null
    }
  }, [conversationId, token, connectWebSocket])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, streamingMessage])

  const handleWebSocketMessage = (message: WebSocketMessage, targetConversationId: string) => {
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
        addMessage(targetConversationId, assistantMessage)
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
    if (!input.trim() || !llmConfig || loading) return

    const message = input
    setInput('')
    setError('')

    try {
      let targetId = conversationId

      // Claude-style: lazily create the conversation on the first message.
      if (!targetId) {
        setLoading(true)
        const newConv = await apiClient.createConversation(userId)
        targetId = newConv.id
        onConversationCreated(targetId, newConv.title || 'New Conversation')
        await connectWebSocket(targetId)
        setLoading(false)
      }

      if (!wsClientRef.current?.isConnected()) {
        setError('Not connected. Please try again.')
        return
      }

      const userMessage = {
        id: `user-${Date.now()}`,
        role: 'user' as const,
        content: message,
        timestamp: new Date().toISOString(),
      }
      addMessage(targetId, userMessage)

      wsClientRef.current.send(message, true)
    } catch (err) {
      console.error('Failed to send message:', err)
      setError('Failed to start conversation. Please try again.')
      setLoading(false)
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
                !conversationId ? 'bg-gray-400' : wsConnected ? 'bg-green-500' : 'bg-red-500'
              }`}
            />
            <span className="text-xs text-gray-600">
              {!conversationId ? 'Ready' : wsConnected ? 'Connected' : 'Disconnected'}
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
            <div ref={messagesEndRef} />
          </>
        )}
        {error && (
          <div className="flex justify-center">
            <div className="bg-red-50 text-red-700 px-4 py-2 rounded-lg text-sm">{error}</div>
          </div>
        )}
      </div>

      {/* Input Area */}
      <div className="border-t border-gray-200 p-6 bg-white">
        {conversationId && !wsConnected && (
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
            disabled={loading || !llmConfig}
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
          />
          <button
            type="submit"
            disabled={loading || !llmConfig || !input.trim()}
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
