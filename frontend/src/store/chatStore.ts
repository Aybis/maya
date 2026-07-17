import { create } from 'zustand'

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: string
}

export interface Conversation {
  id: string
  title: string
  messages: Message[]
}

export interface LLMConfig {
  provider: string
  model: string
  temperature: number
  maxTokens: number
  apiKey?: string
  apiBase?: string
}

interface ChatStore {
  // Conversations
  conversations: Conversation[]
  currentConversationId: string | null
  addConversation: (conversation: Conversation) => void
  setCurrentConversation: (id: string | null) => void

  // Messages
  addMessage: (conversationId: string, message: Message) => void
  getConversationMessages: (conversationId: string) => Message[]

  // LLM Config
  llmConfig: LLMConfig | null
  setLLMConfig: (config: LLMConfig) => void

  // UI State
  isLoading: boolean
  setIsLoading: (loading: boolean) => void
}

export const useChatStore = create<ChatStore>((set, get) => ({
  conversations: [],
  currentConversationId: null,
  llmConfig: null,
  isLoading: false,

  addConversation: (conversation: Conversation) =>
    set((state) =>
      state.conversations.some((c) => c.id === conversation.id)
        ? state
        : { conversations: [...state.conversations, conversation] }
    ),

  setCurrentConversation: (id: string | null) =>
    set({ currentConversationId: id }),

  addMessage: (conversationId: string, message: Message) =>
    set((state) => ({
      conversations: state.conversations.map((conv) =>
        conv.id === conversationId
          ? { ...conv, messages: [...conv.messages, message] }
          : conv
      ),
    })),

  getConversationMessages: (conversationId: string) => {
    const state = get()
    const conversation = state.conversations.find((c) => c.id === conversationId)
    return conversation?.messages || []
  },

  setLLMConfig: (config: LLMConfig) =>
    set({ llmConfig: config }),

  setIsLoading: (loading: boolean) =>
    set({ isLoading: loading }),
}))
