import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../services/api'
import Layout from '../components/Layout'

interface Document {
  id: number
  title: string
  document_type: string
  matter_number: string | null
  file_name: string
  upload_date: string
}

export default function DocumentManagementPage() {
  const queryClient = useQueryClient()

  const { data: documents, isLoading } = useQuery<Document[]>({
    queryKey: ['documents'],
    queryFn: async () => {
      const response = await api.get('/api/documents/')
      return response.data
    },
  })

  const deleteMutation = useMutation({
    mutationFn: async (id: number) => {
      await api.delete(`/api/documents/${id}`)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['documents'] })
    },
  })

  if (isLoading) {
    return <div className="p-8">Loading documents...</div>
  }

  return (
    <Layout>
      <div className="max-w-7xl mx-auto py-8 px-4">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Document Management</h1>

        <div className="bg-white shadow overflow-hidden sm:rounded-md">
          <ul className="divide-y divide-gray-200">
            {documents?.map((doc) => (
              <li key={doc.id} className="px-6 py-4">
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <h3 className="text-lg font-medium text-gray-900">{doc.title}</h3>
                    <p className="text-sm text-gray-500">
                      {doc.document_type} • {doc.file_name} • {new Date(doc.upload_date).toLocaleDateString()}
                    </p>
                    {doc.matter_number && (
                      <p className="text-sm text-gray-500">Matter: {doc.matter_number}</p>
                    )}
                  </div>
                  <button
                    onClick={() => {
                      if (confirm('Are you sure you want to delete this document?')) {
                        deleteMutation.mutate(doc.id)
                      }
                    }}
                    className="ml-4 px-4 py-2 text-sm font-medium text-red-600 hover:text-red-800"
                  >
                    Delete
                  </button>
                </div>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </Layout>
  )
}
