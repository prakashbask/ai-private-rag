export interface User {
  id: number
  email: string
  name: string
  role: string
}

export interface Document {
  id: number
  title: string
  document_type: string
  matter_number: string | null
  file_name: string
  upload_date: string
}

export interface Citation {
  document_id: number
  document_title: string
  page_number: number | null
  section: string | null
  chunk_text: string
  score: number
}

export interface QueryResponse {
  answer: string
  citations: Citation[]
  confidence: number
  sources_found: boolean
}
