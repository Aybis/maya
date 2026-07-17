import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import ConfigPanel from '../components/ConfigPanel'
import { apiClient } from '../services/api'

const Config = () => {
  const navigate = useNavigate()
  const [user, setUser] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const userData = localStorage.getItem('user')
    if (userData) {
      const parsedUser = JSON.parse(userData)
      setUser(parsedUser)
    }
    setLoading(false)
  }, [])

  const handleLogout = () => {
    apiClient.logout()
    navigate('/login')
  }

  if (loading || !user) {
    return <div className="flex items-center justify-center h-screen">Loading...</div>
  }

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <div className="max-w-4xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Configuration</h1>
          <div className="space-x-3">
            <a
              href="/chat"
              className="inline-block px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              Back to Chat
            </a>
            <button
              onClick={handleLogout}
              className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700"
            >
              Logout
            </button>
          </div>
        </div>
        <ConfigPanel userId={user.id} />
      </div>
    </div>
  )
}

export default Config
