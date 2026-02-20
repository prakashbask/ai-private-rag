import { useQuery } from '@tanstack/react-query'
import api from '../services/api'
import Layout from '../components/Layout'

export default function AdminPage() {
  const { data: privacyStatus } = useQuery({
    queryKey: ['privacy-status'],
    queryFn: async () => {
      const response = await api.get('/api/admin/privacy/status')
      return response.data
    },
  })

  return (
    <Layout>
      <div className="max-w-7xl mx-auto py-8 px-4">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Admin Panel</h1>

        <div className="grid grid-cols-1 gap-6">
          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Privacy Status</h2>
            {privacyStatus && (
              <dl className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <dt className="text-sm font-medium text-gray-500">Privacy Mode</dt>
                  <dd className="mt-1 text-sm text-gray-900">{privacyStatus.privacy_mode}</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">Block Outbound Connections</dt>
                  <dd className="mt-1 text-sm text-gray-900">{privacyStatus.block_outbound_connections ? 'Yes' : 'No'}</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">OpenAI Embeddings</dt>
                  <dd className="mt-1 text-sm text-gray-900">{privacyStatus.use_openai_embeddings ? 'Enabled' : 'Disabled'}</dd>
                </div>
                <div>
                  <dt className="text-sm font-medium text-gray-500">OpenAI LLM</dt>
                  <dd className="mt-1 text-sm text-gray-900">{privacyStatus.use_openai_llm ? 'Enabled' : 'Disabled'}</dd>
                </div>
              </dl>
            )}
          </div>
        </div>
      </div>
    </Layout>
  )
}
