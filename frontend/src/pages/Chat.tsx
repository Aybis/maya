import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useChatStore } from '../store/chatStore'
import ChatWindow from '../components/ChatWindow'
import ChatHistory from '../components/ChatHistory'
import FileUpload from '../components/FileUpload'
import { apiClient } from '../services/api'

const Chat = () => {
  const navigate = useNavigate()
  const [user, setUser] = useState<any>(null)
  const { currentConversationId, setCurrentConversation, conversations, addConversation, setLLMConfig } =
    useChatStore()
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const userData = localStorage.getItem('user')
    if (userData) {
      const parsedUser = JSON.parse(userData)
      setUser(parsedUser)
      loadConversations(parsedUser.id)
      loadActiveLLMConfig(parsedUser.id)
    }
  }, [])

  // Zustand store isn't persisted, so re-hydrate the active LLM config on refresh
  // (it may already be saved server-side even though local state reset to null).
  const loadActiveLLMConfig = async (userId: string) => {
    try {
      const config = await apiClient.getActiveLLMConfig(userId)
      setLLMConfig({
        provider: config.provider,
        model: config.model,
        temperature: config.temperature,
        maxTokens: config.max_tokens,
      })
    } catch {
      // No active config yet - user needs to configure one in Settings.
    }
  }

  const loadConversations = async (userId: string) => {
    try {
      const convs = await apiClient.listConversations(userId)
      convs.forEach((conv) => {
        addConversation({
          id: conv.id,
          title: conv.title || 'Untitled',
          messages: [],
        })
      })
      if (convs.length > 0) {
        setCurrentConversation(convs[0].id)
      }
    } catch (error) {
      console.error('Failed to load conversations:', error)
    } finally {
      setLoading(false)
    }
  }

  // Like Claude: "New Chat" just clears the selection.
  // The actual conversation is only created lazily on the first message send.
  const startNewChat = () => {
    setCurrentConversation(null)
  }

  const handleConversationCreated = (id: string, title: string) => {
    addConversation({ id, title, messages: [] })
    setCurrentConversation(id)
  }

  const handleLogout = () => {
    apiClient.logout()
    navigate('/login')
  }

  if (loading || !user) {
    return <div className="flex items-center justify-center h-screen">Loading...</div>
  }

  return (
    <div className="flex h-screen bg-gray-100">
      {/* Sidebar */}
      <div className="w-64 bg-white border-r border-gray-200 flex flex-col">
        <div className="p-4 border-b border-gray-200">
          <div className="mb-3 text-sm text-gray-700">
            <p className="font-semibold">👤 {user.username}</p>
            <p className="text-xs text-gray-500">{user.email}</p>
          </div>
          <button
            onClick={startNewChat}
            className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 mb-2"
          >
            + New Chat
          </button>
          <div className="space-y-2">
            <a
              href="/config"
              className="w-full block text-center px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 text-sm"
            >
              ⚙️ Settings
            </a>
            <a
              href="/analytics"
              className="w-full block text-center px-4 py-2 bg-purple-100 text-purple-700 rounded-lg hover:bg-purple-200 text-sm"
            >
              📊 Analytics
            </a>
          </div>
        </div>
        <ChatHistory conversations={conversations} />
        <div className="p-4 border-t border-gray-200 space-y-3">
          <FileUpload userId={user.id} />
          <button
            onClick={handleLogout}
            className="w-full px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 text-sm"
          >
            Logout
          </button>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        <ChatWindow
          conversationId={currentConversationId}
          userId={user.id}
          onConversationCreated={handleConversationCreated}
        />
      </div>
    </div>
  )
}

export default Chat
