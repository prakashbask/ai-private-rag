import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import api from '../services/api'
import Layout from '../components/Layout'

interface Citation {
  document_id: number
  document_title: string
  page_number: number | null
  section: string | null
  chunk_text: string
  score: number
}

interface QueryResponse {
  answer: string
  citations: Citation[]
  confidence: number
  sources_found: boolean
}

export default function QueryPage() {
  const [query, setQuery] = useState('')
  const [response, setResponse] = useState<QueryResponse | null>(null)

  const queryMutation = useMutation({
    mutationFn: async (queryText: string) => {
      const response = await api.post<QueryResponse>('/api/queries/', { query: queryText })
      return response.data
    },
    onSuccess: (data) => {
      setResponse(data)
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (query.trim()) {
      queryMutation.mutate(query)
    }
  }

  return (
    <Layout>
      <div className="max-w-4xl mx-auto py-8 px-4">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Query Legal Documents</h1>

        <form onSubmit={handleSubmit} className="mb-8">
          <div className="flex gap-4">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Enter your question about the legal documents..."
              className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <button
              type="submit"
              disabled={queryMutation.isPending}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {queryMutation.isPending ? 'Searching...' : 'Search'}
            </button>
          </div>
        </form>

        {queryMutation.isError && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
            Failed to process query. Please try again.
          </div>
        )}

        {response && (
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="mb-4">
              <h2 className="text-xl font-semibold text-gray-900 mb-2">Answer</h2>
              <p className="text-gray-700 whitespace-pre-wrap">{response.answer}</p>
              {response.sources_found && (
                <p className="text-sm text-gray-500 mt-2">
                  Confidence: {(response.confidence * 100).toFixed(1)}%
                </p>
              )}
            </div>

            {response.citations.length > 0 && (
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-3">Citations</h3>
                <div className="space-y-3">
                  {response.citations.map((citation, idx) => (
                    <div key={idx} className="border border-gray-200 rounded p-4">
                      <div className="flex justify-between items-start mb-2">
                        <div>
                          <p className="font-medium text-gray-900">{citation.document_title}</p>
                          <p className="text-sm text-gray-600">
                            {citation.page_number && `Page ${citation.page_number}`}
                            {citation.page_number && citation.section && ' • '}
                            {citation.section && `Section: ${citation.section}`}
                          </p>
                        </div>
                        <span className="text-xs text-gray-500">
                          {(citation.score * 100).toFixed(1)}% match
                        </span>
                      </div>
                      <p className="text-sm text-gray-700 mt-2">{citation.chunk_text}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </Layout>
  )
}
