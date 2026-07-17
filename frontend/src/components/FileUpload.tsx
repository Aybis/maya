import { useState, useRef } from 'react'
import { apiClient } from '../services/api'

interface FileUploadProps {
  userId: string
}

const FileUpload = ({ userId }: FileUploadProps) => {
  const [uploading, setUploading] = useState(false)
  const [files, setFiles] = useState<any[]>([])
  const [scrapingUrl, setScrapingUrl] = useState('')
  const [scrapingLoading, setScrapingLoading] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [expandedMode, setExpandedMode] = useState(false)

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    setUploading(true)
    try {
      const result = await apiClient.uploadFile(file, userId)
      setFiles([...files, result])
      if (fileInputRef.current) fileInputRef.current.value = ''
      alert(`✓ File uploaded with ${result.chunks_count} chunks`)
    } catch (error: any) {
      alert(`✗ Error: ${error.response?.data?.detail || 'Upload failed'}`)
      console.error('Failed to upload file:', error)
    } finally {
      setUploading(false)
    }
  }

  const handleScrapeUrl = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!scrapingUrl) return

    setScrapingLoading(true)
    try {
      const result = await apiClient.scrapeURL(scrapingUrl, userId)
      setFiles([...files, { filename: `Scraped: ${scrapingUrl}`, chunks_count: result.chunks_count }])
      setScrapingUrl('')
      alert(`✓ URL scraped with ${result.chunks_count} chunks`)
    } catch (error: any) {
      alert(`✗ Error: ${error.response?.data?.detail || 'Scraping failed'}`)
      console.error('Failed to scrape URL:', error)
    } finally {
      setScrapingLoading(false)
    }
  }

  const handleDeleteFile = async (fileId: string) => {
    try {
      await apiClient.deleteFile(fileId)
      setFiles(files.filter((f) => f.file_id !== fileId))
    } catch (error) {
      console.error('Failed to delete file:', error)
    }
  }

  if (expandedMode) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4 max-h-96 overflow-y-auto">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-bold text-gray-900">Upload for RAG</h3>
            <button
              onClick={() => setExpandedMode(false)}
              className="text-gray-500 hover:text-gray-700 text-2xl"
            >
              ✕
            </button>
          </div>

          {/* File Upload */}
          <div className="mb-6">
            <label className="block">
              <input
                ref={fileInputRef}
                type="file"
                onChange={handleFileUpload}
                disabled={uploading}
                className="hidden"
                accept=".pdf,.txt,.docx"
              />
              <button
                onClick={() => fileInputRef.current?.click()}
                disabled={uploading}
                className="w-full px-4 py-3 text-sm font-medium bg-blue-600 hover:bg-blue-700 text-white rounded-lg disabled:bg-gray-400"
              >
                {uploading ? '⏳ Uploading...' : '📄 Upload File (PDF, DOCX, TXT)'}
              </button>
            </label>
          </div>

          {/* Web Scraping */}
          <form onSubmit={handleScrapeUrl} className="space-y-3">
            <input
              type="url"
              value={scrapingUrl}
              onChange={(e) => setScrapingUrl(e.target.value)}
              placeholder="https://example.com"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
            />
            <button
              type="submit"
              disabled={scrapingLoading || !scrapingUrl}
              className="w-full px-4 py-2 text-sm font-medium bg-green-600 hover:bg-green-700 text-white rounded-lg disabled:bg-gray-400"
            >
              {scrapingLoading ? '⏳ Scraping...' : '🌐 Scrape URL'}
            </button>
          </form>

          {/* Files List */}
          {files.length > 0 && (
            <div className="mt-6 border-t pt-4">
              <h4 className="text-sm font-semibold text-gray-700 mb-3">RAG Index ({files.length})</h4>
              <div className="space-y-2 max-h-48 overflow-y-auto">
                {files.map((file, i) => (
                  <div key={i} className="flex items-center justify-between text-xs bg-gray-50 p-2 rounded">
                    <div className="flex-1">
                      <p className="truncate font-medium">{file.filename}</p>
                      <p className="text-gray-500">{file.chunks_count} chunks</p>
                    </div>
                    <button
                      onClick={() => handleDeleteFile(file.file_id)}
                      className="text-red-500 hover:text-red-700 ml-2 flex-shrink-0"
                    >
                      ✕
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    )
  }

  return (
    <button
      onClick={() => setExpandedMode(true)}
      className="w-full px-3 py-2 text-sm bg-gradient-to-r from-blue-600 to-green-600 hover:from-blue-700 hover:to-green-700 text-white rounded-lg font-medium"
    >
      📚 RAG Setup {files.length > 0 && `(${files.length})`}
    </button>
  )
}

export default FileUpload
