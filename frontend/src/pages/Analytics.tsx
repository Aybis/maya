import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { apiClient } from '../services/api'

interface UserStats {
  chat: {
    total_messages: number
    total_tokens: number
    input_tokens: number
    output_tokens: number
    avg_latency_ms: number
    messages_with_rag: number
    providers_used: number
  }
  files: {
    total_files: number
    total_chunks: number
    avg_upload_time_ms: number
  }
  model_usage: Array<{
    provider: string
    model: string
    count: number
  }>
}

interface TimelineStats {
  daily_messages: Array<{
    date: string
    messages: number
    tokens: number
  }>
  daily_files: Array<{
    date: string
    files: number
    chunks: number
  }>
}

const Analytics = () => {
  const navigate = useNavigate()
  const [user, setUser] = useState<any>(null)
  const [stats, setStats] = useState<UserStats | null>(null)
  const [timeline, setTimeline] = useState<TimelineStats | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const userData = localStorage.getItem('user')
    if (userData) {
      const parsedUser = JSON.parse(userData)
      setUser(parsedUser)
      loadAnalytics()
    }
  }, [])

  const loadAnalytics = async () => {
    try {
      const [statsData, timelineData] = await Promise.all([
        apiClient.getStats?.() || Promise.resolve(null),
        apiClient.getTimeline?.() || Promise.resolve(null),
      ])

      setStats(statsData)
      setTimeline(timelineData)
    } catch (error) {
      console.error('Failed to load analytics:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    apiClient.logout()
    navigate('/login')
  }

  if (loading) {
    return <div className="flex items-center justify-center h-screen">Loading...</div>
  }

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="flex justify-between items-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900">📊 Analytics</h1>
          <div className="space-x-3">
            <a
              href="/chat"
              className="inline-block px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              Back to Chat
            </a>
            <button
              onClick={handleLogout}
              className="inline-block px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700"
            >
              Logout
            </button>
          </div>
        </div>

        {stats ? (
          <>
            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
              {/* Chat Stats */}
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">💬 Chat Activity</h3>
                <div className="space-y-2">
                  <p className="text-sm text-gray-600">
                    Messages: <span className="font-bold text-lg">{stats.chat.total_messages}</span>
                  </p>
                  <p className="text-sm text-gray-600">
                    Total Tokens: <span className="font-bold">{stats.chat.total_tokens}</span>
                  </p>
                  <p className="text-sm text-gray-600">
                    Avg Latency: <span className="font-bold">{stats.chat.avg_latency_ms}ms</span>
                  </p>
                  <p className="text-sm text-gray-600">
                    With RAG:{' '}
                    <span className="font-bold">
                      {stats.chat.messages_with_rag} (
                      {stats.chat.total_messages > 0
                        ? Math.round(
                            (stats.chat.messages_with_rag / stats.chat.total_messages) * 100,
                          )
                        : 0}
                      %)
                    </span>
                  </p>
                </div>
              </div>

              {/* File Stats */}
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">📁 Files & RAG</h3>
                <div className="space-y-2">
                  <p className="text-sm text-gray-600">
                    Files Uploaded: <span className="font-bold text-lg">{stats.files.total_files}</span>
                  </p>
                  <p className="text-sm text-gray-600">
                    Total Chunks: <span className="font-bold">{stats.files.total_chunks}</span>
                  </p>
                  <p className="text-sm text-gray-600">
                    Avg Upload Time:{' '}
                    <span className="font-bold">{stats.files.avg_upload_time_ms}ms</span>
                  </p>
                  {stats.files.total_files > 0 && (
                    <p className="text-sm text-gray-600">
                      Avg Chunks/File:{' '}
                      <span className="font-bold">
                        {(stats.files.total_chunks / stats.files.total_files).toFixed(0)}
                      </span>
                    </p>
                  )}
                </div>
              </div>

              {/* Provider Stats */}
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">🤖 Providers</h3>
                <div className="space-y-2">
                  <p className="text-sm text-gray-600">
                    Providers Used: <span className="font-bold">{stats.chat.providers_used}</span>
                  </p>
                  {stats.model_usage.length > 0 && (
                    <>
                      <p className="text-sm font-semibold text-gray-700 mt-3">Most Used:</p>
                      <div className="space-y-1">
                        {stats.model_usage.slice(0, 3).map((usage, i) => (
                          <p key={i} className="text-sm text-gray-600">
                            {usage.provider}/{usage.model}:{' '}
                            <span className="font-bold">{usage.count}</span>
                          </p>
                        ))}
                      </div>
                    </>
                  )}
                </div>
              </div>
            </div>

            {/* Token Breakdown */}
            <div className="bg-white rounded-lg shadow p-6 mb-8">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">🔢 Token Usage</h3>
              <div className="grid grid-cols-3 gap-4">
                <div>
                  <p className="text-sm text-gray-600">Input Tokens</p>
                  <p className="text-2xl font-bold text-blue-600">{stats.chat.input_tokens}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Output Tokens</p>
                  <p className="text-2xl font-bold text-green-600">{stats.chat.output_tokens}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Total Tokens</p>
                  <p className="text-2xl font-bold text-purple-600">{stats.chat.total_tokens}</p>
                </div>
              </div>
            </div>

            {/* Model Usage Table */}
            {stats.model_usage.length > 0 && (
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">📈 All Models</h3>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b border-gray-200">
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">
                          Provider
                        </th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">
                          Model
                        </th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">
                          Uses
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {stats.model_usage.map((usage, i) => (
                        <tr key={i} className="border-b border-gray-100">
                          <td className="py-3 px-4 text-sm text-gray-700">{usage.provider}</td>
                          <td className="py-3 px-4 text-sm text-gray-700">{usage.model}</td>
                          <td className="py-3 px-4 text-sm font-semibold text-gray-900">
                            {usage.count}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* Summary */}
            <div className="mt-8 p-6 bg-blue-50 rounded-lg border border-blue-200">
              <p className="text-sm text-blue-900">
                💡 <strong>Summary:</strong> You've sent{' '}
                <span className="font-bold">{stats.chat.total_messages}</span> messages using{' '}
                <span className="font-bold">{stats.chat.providers_used}</span> different LLM
                provider(s), with <span className="font-bold">{stats.files.total_files}</span> files
                uploaded containing <span className="font-bold">{stats.files.total_chunks}</span>{' '}
                chunks for RAG.
              </p>
            </div>
          </>
        ) : (
          <div className="text-center py-12">
            <p className="text-gray-500">No analytics data available yet. Start chatting to see stats!</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default Analytics
