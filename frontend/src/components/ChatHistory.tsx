import { useChatStore, Conversation } from '../store/chatStore'
import { useState } from 'react'
import { apiClient } from '../services/api'

interface ChatHistoryProps {
  conversations: Conversation[]
}

const ChatHistory = ({ conversations }: ChatHistoryProps) => {
  const { currentConversationId, setCurrentConversation } = useChatStore()
  const [hoveredId, setHoveredId] = useState<string | null>(null)

  const handleDelete = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation()
    try {
      await apiClient.deleteConversation(id)
      // Note: UI update would require store update
      window.location.reload()
    } catch (error) {
      console.error('Failed to delete conversation:', error)
    }
  }

  return (
    <div className="flex-1 overflow-y-auto">
      {conversations.length === 0 ? (
        <div className="p-4 text-gray-500 text-sm">No conversations yet</div>
      ) : (
        <div className="space-y-2 p-4">
          {conversations.map((conv) => (
            <div
              key={conv.id}
              onClick={() => setCurrentConversation(conv.id)}
              onMouseEnter={() => setHoveredId(conv.id)}
              onMouseLeave={() => setHoveredId(null)}
              className={`p-3 rounded-lg cursor-pointer transition ${
                currentConversationId === conv.id
                  ? 'bg-blue-100 text-blue-900'
                  : 'hover:bg-gray-100'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium truncate flex-1">{conv.title}</span>
                {hoveredId === conv.id && (
                  <button
                    onClick={(e) => handleDelete(conv.id, e)}
                    className="text-red-500 hover:text-red-700 text-sm"
                  >
                    ×
                  </button>
                )}
              </div>
              <span className="text-xs text-gray-500">{conv.messages.length} messages</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default ChatHistory
