import { useState, useEffect } from 'react'
import { useChatStore } from '../store/chatStore'
import { apiClient } from '../services/api'

interface ConfigPanelProps {
  userId: string
}

const PROVIDERS = ['openai', 'anthropic', 'openrouter', 'local', 'bedrock', 'google']

const ConfigPanel = ({ userId }: ConfigPanelProps) => {
  const { setLLMConfig } = useChatStore()
  const [formData, setFormData] = useState({
    provider: 'openai',
    model: 'gpt-4',
    apiKey: '',
    apiBase: '',
    temperature: 0.7,
    maxTokens: 2000,
  })
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target
    setFormData((prev) => ({
      ...prev,
      [name]: name === 'temperature' || name === 'maxTokens' ? Number(value) : value,
    }))
  }

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setMessage('')

    try {
      await apiClient.setLLMConfig(userId, {
        provider: formData.provider,
        model: formData.model,
        api_key: formData.apiKey,
        api_base: formData.apiBase,
        temperature: formData.temperature,
        max_tokens: formData.maxTokens,
        active: true,
      })

      setLLMConfig({
        provider: formData.provider,
        model: formData.model,
        temperature: formData.temperature,
        maxTokens: formData.maxTokens,
      })

      setMessage('✓ LLM Configuration saved successfully!')
    } catch (error) {
      console.error('Failed to save config:', error)
      setMessage('✗ Failed to save configuration')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="bg-white rounded-lg shadow p-6 max-w-2xl">
      <h2 className="text-2xl font-bold mb-6 text-gray-900">LLM Configuration</h2>

      <form onSubmit={handleSave} className="space-y-5">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Provider</label>
            <select
              name="provider"
              value={formData.provider}
              onChange={handleChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {PROVIDERS.map((p) => (
                <option key={p} value={p}>
                  {p.charAt(0).toUpperCase() + p.slice(1)}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Model</label>
            <input
              type="text"
              name="model"
              value={formData.model}
              onChange={handleChange}
              placeholder="e.g., gpt-4, claude-3-opus"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">API Key</label>
          <input
            type="password"
            name="apiKey"
            value={formData.apiKey}
            onChange={handleChange}
            placeholder="Enter your API key (not stored in DB)"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">API Base (optional)</label>
          <input
            type="text"
            name="apiBase"
            value={formData.apiBase}
            onChange={handleChange}
            placeholder="e.g., https://api.openai.com/v1 (for custom endpoints)"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Temperature</label>
            <input
              type="number"
              name="temperature"
              value={formData.temperature}
              onChange={handleChange}
              min="0"
              max="2"
              step="0.1"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <span className="text-xs text-gray-500 mt-1 block">0 = deterministic, 1 = balanced, 2 = creative</span>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Max Tokens</label>
            <input
              type="number"
              name="maxTokens"
              value={formData.maxTokens}
              onChange={handleChange}
              min="1"
              step="100"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={saving}
          className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 font-medium"
        >
          {saving ? 'Saving...' : 'Save Configuration'}
        </button>

        {message && (
          <div
            className={`p-3 rounded-lg text-sm ${
              message.startsWith('✓') ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'
            }`}
          >
            {message}
          </div>
        )}
      </form>

      <div className="mt-8 space-y-4">
        <div className="p-4 bg-blue-50 rounded-lg text-sm text-blue-900">
          <p className="font-semibold mb-2">Supported Providers:</p>
          <ul className="space-y-1 text-xs">
            <li>• <strong>OpenAI:</strong> GPT models (gpt-4, gpt-3.5-turbo)</li>
            <li>• <strong>Anthropic:</strong> Claude models (claude-3-opus, claude-3-sonnet)</li>
            <li>• <strong>OpenRouter:</strong> Any model via OpenRouter (see below)</li>
            <li>• <strong>Local:</strong> Ollama models (requires local Ollama server)</li>
            <li>• <strong>Bedrock:</strong> AWS Bedrock models</li>
            <li>• <strong>Google:</strong> Gemini models</li>
          </ul>
        </div>

        <div className="p-4 bg-purple-50 rounded-lg border border-purple-200">
          <p className="font-semibold mb-3 text-purple-900 text-sm">🚀 OpenRouter Configuration</p>
          <div className="text-xs text-purple-800 space-y-2">
            <p><strong>Get API Key:</strong> Sign up at <a href="https://openrouter.ai" target="_blank" rel="noopener noreferrer" className="underline hover:text-purple-600">openrouter.ai</a></p>
            <p><strong>Model Format:</strong> Use format <code className="bg-purple-100 px-1 rounded">provider/model-name</code></p>
            <p><strong>Popular Models:</strong></p>
            <ul className="ml-3 space-y-1 font-mono text-xs">
              <li>• <code className="bg-purple-100 px-1 rounded">openai/gpt-4</code> - Advanced reasoning</li>
              <li>• <code className="bg-purple-100 px-1 rounded">anthropic/claude-3-opus</code> - Long context</li>
              <li>• <code className="bg-purple-100 px-1 rounded">meta-llama/llama-2-70b</code> - Open source</li>
              <li>• <code className="bg-purple-100 px-1 rounded">mistralai/mistral-large</code> - Cost efficient</li>
              <li>• <code className="bg-purple-100 px-1 rounded">google/gemini-pro</code> - Multimodal</li>
            </ul>
            <p><strong>Browse all models:</strong> <a href="https://openrouter.ai/docs#models" target="_blank" rel="noopener noreferrer" className="underline hover:text-purple-600">openrouter.ai/docs#models</a></p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ConfigPanel
