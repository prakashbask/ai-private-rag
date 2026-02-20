-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create custom types
CREATE TYPE document_type AS ENUM ('brief', 'memo', 'contract', 'case_summary', 'research', 'other');
CREATE TYPE user_role AS ENUM ('user', 'admin');

-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    role user_role DEFAULT 'user',
    google_id VARCHAR(255) UNIQUE,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Documents table
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    document_type document_type NOT NULL,
    matter_number VARCHAR(100),
    file_path VARCHAR(1000) NOT NULL,
    file_name VARCHAR(500) NOT NULL,
    file_size BIGINT NOT NULL,
    file_hash VARCHAR(64) NOT NULL,
    document_summary TEXT,
    uploaded_by INTEGER REFERENCES users(id),
    upload_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

-- Document chunks table with pgvector
CREATE TABLE document_chunks (
    id SERIAL PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chunk_text TEXT NOT NULL,
    embedding vector(1536),  -- Supports both 768 and 1536 dimensions
    chunk_index INTEGER NOT NULL,
    page_number INTEGER,
    section VARCHAR(255),
    document_summary_context TEXT,  -- For Summary-Augmented Chunking
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_document_chunk UNIQUE (document_id, chunk_index)
);

-- Query logs table
CREATE TABLE query_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    query_text TEXT NOT NULL,
    response_text TEXT,
    documents_accessed INTEGER[],
    retrieval_scores JSONB,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    response_time_ms INTEGER
);

-- Document access logs table
CREATE TABLE document_access_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    document_id INTEGER REFERENCES documents(id),
    access_type VARCHAR(50) NOT NULL,  -- 'view', 'download', 'query'
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- External API audit logs table
CREATE TABLE external_api_audit_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    api_provider VARCHAR(100) NOT NULL,  -- 'openai', 'cohere', 'google_drive'
    endpoint VARCHAR(500) NOT NULL,
    data_summary TEXT,  -- Summary, not full content
    response_status INTEGER,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance

-- Vector similarity index (HNSW)
CREATE INDEX ON document_chunks USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);

-- Alternative IVFFlat index (uncomment if preferred)
-- CREATE INDEX ON document_chunks USING ivfflat (embedding vector_cosine_ops)
-- WITH (lists = 100);

-- Full-text search indexes
CREATE INDEX ON documents USING gin (to_tsvector('english', title));
CREATE INDEX ON document_chunks USING gin (to_tsvector('english', chunk_text));

-- Metadata indexes
CREATE INDEX ON documents (document_type);
CREATE INDEX ON documents (matter_number);
CREATE INDEX ON documents (upload_date);
CREATE INDEX ON documents (uploaded_by);
CREATE INDEX ON document_chunks (document_id);
CREATE INDEX ON document_chunks (page_number);
CREATE INDEX ON document_chunks (section);

-- Composite indexes for common queries
CREATE INDEX ON documents (document_type, matter_number);
CREATE INDEX ON documents (uploaded_by, upload_date);

-- Audit log indexes
CREATE INDEX ON query_logs (user_id, timestamp);
CREATE INDEX ON query_logs (timestamp);
CREATE INDEX ON document_access_logs (user_id, timestamp);
CREATE INDEX ON document_access_logs (document_id, timestamp);
CREATE INDEX ON external_api_audit_logs (user_id, timestamp);
CREATE INDEX ON external_api_audit_logs (api_provider, timestamp);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_documents_updated_at BEFORE UPDATE ON documents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Function to set ef_search parameter for HNSW queries
-- This should be called before vector similarity queries:
-- SELECT set_config('pgvector.hnsw.ef_search', '64', false);
