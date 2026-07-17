import axios, { AxiosInstance } from 'axios'

const API_BASE = `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api`

interface ChatRequest {
  conversation_id: string
  message: string
  use_rag?: boolean
  mcp_tools?: string[]
}

interface ChatResponse {
  conversation_id: string
  message_id: string
  response: string
  metadata?: Record<string, any>
}

interface ConversationResponse {
  id: string
  user_id: string
  title?: string
  created_at: string
  updated_at: string
}

interface LLMConfigResponse {
  id: string
  provider: string
  model: string
  temperature: number
  max_tokens: number
  active: boolean
}

class APIClient {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Add token to requests if available
    this.client.interceptors.request.use((config) => {
      const token = localStorage.getItem('token')
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    })
  }

  // Auth
  async register(credentials: { username: string; email: string; password: string }) {
    const { data } = await this.client.post('/auth/register', credentials)
    return data
  }

  async login(credentials: { username: string; password: string }) {
    const { data } = await this.client.post('/auth/login', credentials)
    return data
  }

  async logout() {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  // Health
  async getHealth() {
    const { data } = await this.client.get('/health')
    return data
  }

  // Chat
  async createConversation(userId: string, title?: string) {
    const { data } = await this.client.post('/chat/conversations', {
      user_id: userId,
      title: title || 'New Conversation',
    })
    return data as ConversationResponse
  }

  async listConversations(userId: string) {
    const { data } = await this.client.get('/chat/conversations', {
      params: { user_id: userId },
    })
    return data as ConversationResponse[]
  }

  async getConversation(conversationId: string) {
    const { data } = await this.client.get(`/chat/conversations/${conversationId}`)
    return data as ConversationResponse
  }

  async sendMessage(request: ChatRequest) {
    const { data } = await this.client.post('/chat/message', request)
    return data as ChatResponse
  }

  async deleteConversation(conversationId: string) {
    const { data } = await this.client.delete(`/chat/conversations/${conversationId}`)
    return data
  }

  // LLM Config
  async getActiveLLMConfig(userId: string) {
    const { data } = await this.client.get('/config/llm', {
      params: { user_id: userId },
    })
    return data as LLMConfigResponse
  }

  async setLLMConfig(userId: string, config: any) {
    const { data } = await this.client.post('/config/llm', {
      user_id: userId,
      ...config,
    })
    return data as LLMConfigResponse
  }

  async listLLMConfigs(userId: string) {
    const { data } = await this.client.get('/config/llm/all', {
      params: { user_id: userId },
    })
    return data as LLMConfigResponse[]
  }

  // File Upload
  async uploadFile(file: File, userId: string) {
    const formData = new FormData()
    formData.append('file', file)

    const { data } = await this.client.post('/upload/file', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      params: { user_id: userId },
    })
    return data
  }

  async listFiles(userId: string) {
    const { data } = await this.client.get('/upload/files', {
      params: { user_id: userId },
    })
    return data
  }

  async deleteFile(fileId: string) {
    const { data } = await this.client.delete(`/upload/files/${fileId}`)
    return data
  }

  // Web Scraping
  async scrapeURL(url: string, userId: string) {
    const { data } = await this.client.post('/scrape/', {
      url,
      use_playwright: false,
    })
    return data
  }

  // MCP
  async listMCPServers(userId: string) {
    const { data } = await this.client.get('/config/mcp', {
      params: { user_id: userId },
    })
    return data
  }

  async addMCPServer(userId: string, server: any) {
    const { data } = await this.client.post('/config/mcp', {
      user_id: userId,
      ...server,
    })
    return data
  }

  async deleteMCPServer(serverId: string) {
    const { data } = await this.client.delete(`/config/mcp/${serverId}`)
    return data
  }

  // Analytics
  async getStats() {
    const { data } = await this.client.get('/analytics/stats')
    return data
  }

  async getTimeline(days: number = 30) {
    const { data } = await this.client.get('/analytics/timeline', {
      params: { days },
    })
    return data
  }

  async getProviderComparison() {
    const { data } = await this.client.get('/analytics/providers')
    return data
  }
}

export const apiClient = new APIClient()
