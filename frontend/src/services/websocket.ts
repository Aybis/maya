export type WebSocketMessageType = 'start' | 'token' | 'complete' | 'error'

export interface WebSocketMessage {
  type: WebSocketMessageType
  data: string
}

export class WebSocketClient {
  private ws: WebSocket | null = null
  private url: string
  private token: string
  private conversationId: string
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 3000
  private intentionalDisconnect = false

  constructor(token: string, conversationId: string) {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000'
    const wsUrl = apiUrl.replace(/^http/, 'ws')
    this.url = `${wsUrl}/ws/chat/${conversationId}?token=${token}`
    this.token = token
    this.conversationId = conversationId
  }

  connect(
    onMessage: (message: WebSocketMessage) => void,
    onError: (error: string) => void,
    onClose: () => void,
  ): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        this.ws = new WebSocket(this.url)

        this.ws.onopen = () => {
          console.log('WebSocket connected')
          this.reconnectAttempts = 0
          resolve()
        }

        this.ws.onmessage = (event) => {
          try {
            const message: WebSocketMessage = JSON.parse(event.data)
            onMessage(message)
          } catch (e) {
            console.error('Error parsing WebSocket message:', e)
          }
        }

        this.ws.onerror = (event) => {
          const error = 'WebSocket error occurred'
          console.error(error, event)
          onError(error)
        }

        this.ws.onclose = () => {
          console.log('WebSocket disconnected')
          onClose()
          if (!this.intentionalDisconnect) {
            this.attemptReconnect(onMessage, onError, onClose)
          }
        }
      } catch (error) {
        reject(error)
      }
    })
  }

  send(message: string, useRag: boolean = true): void {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
      console.error('WebSocket is not connected')
      return
    }

    const data = JSON.stringify({
      message,
      use_rag: useRag,
    })

    this.ws.send(data)
  }

  disconnect(): void {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }

  isConnected(): boolean {
    return this.ws !== null && this.ws.readyState === WebSocket.OPEN
  }

  private attemptReconnect(
    onMessage: (message: WebSocketMessage) => void,
    onError: (error: string) => void,
    onClose: () => void,
  ): void {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      console.log(
        `Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`,
      )
      setTimeout(() => {
        this.connect(onMessage, onError, onClose).catch((e) => {
          console.error('Reconnect failed:', e)
        })
      }, this.reconnectDelay)
    }
  }
}
