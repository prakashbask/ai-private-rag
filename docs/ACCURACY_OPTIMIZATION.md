# Accuracy Optimization Guide

## pgvector Index Configuration

### HNSW Index (Recommended)

For best accuracy, use HNSW index with these settings:

```sql
CREATE INDEX ON document_chunks USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);
```

**Query-time tuning:**
```sql
SET pgvector.hnsw.ef_search = 64;  -- Higher = better recall, slower
```

**Recommended values:**
- `ef_search = 64`: Good balance (default)
- `ef_search = 128`: Better recall, slower queries
- `ef_search = 32`: Faster queries, lower recall

### IVFFlat Index (Alternative)

For very large collections (>10M vectors):

```sql
CREATE INDEX ON document_chunks USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

**Query-time tuning:**
```sql
SET ivfflat.probes = 10;  -- Higher = better recall
```

## Hybrid Search Tuning

Adjust weights in `.env`:

```env
HYBRID_SEARCH_VECTOR_WEIGHT=0.6
HYBRID_SEARCH_METADATA_WEIGHT=0.3
HYBRID_SEARCH_FULLTEXT_WEIGHT=0.1
```

**Recommendations:**
- Increase `VECTOR_WEIGHT` for semantic queries
- Increase `FULLTEXT_WEIGHT` for keyword-heavy queries
- Increase `METADATA_WEIGHT` when filtering by document type/matter

## Re-ranking Configuration

### Cross-Encoder (Default)

Uses `cross-encoder/ms-marco-MiniLM-L-6-v2` locally.

**Tuning:**
- Increase `RETRIEVAL_TOP_K` (initial candidates) for better recall
- Increase `RETRIEVAL_TOP_N` (final results) for more citations

### Cohere Rerank (Optional)

Better accuracy but requires external API:

```env
USE_COHERE_RERANK=true
COHERE_API_KEY=your_key
COHERE_RERANK_MODEL=rerank-english-v3.0
```

## Confidence Threshold

Adjust based on your accuracy requirements:

```env
RETRIEVAL_CONFIDENCE_THRESHOLD=0.7  # Higher = stricter, fewer false positives
```

**Recommendations:**
- `0.7`: Balanced (default)
- `0.8`: Stricter, fewer results
- `0.6`: More lenient, more results

## Summary-Augmented Chunking (SAC)

SAC is automatically applied to reduce Document-Level Retrieval Mismatch (DRM).

**How it works:**
- Document summary is generated during ingestion
- Summary is prepended to each chunk
- Helps LLM understand document context

**Tuning:**
- Modify summary generation in `ingestion.py`
- Adjust summary length (default: 1000 chars)

## Legal Document Optimizations

1. **Preserve Citations**: Legal citations are preserved in chunk metadata
2. **Section Awareness**: Section headings are maintained for better context
3. **Page Numbers**: Accurate page references for citations
4. **Matter Filtering**: Use matter_number filter for case-specific queries

## Query Optimization Tips

1. **Use Specific Terms**: Legal terminology improves matching
2. **Include Context**: Provide matter numbers or document types when known
3. **Phrase Queries**: Use exact phrases for better full-text matching
4. **Iterative Refinement**: Start broad, then narrow based on results

## Monitoring Accuracy

1. Review citation quality in query responses
2. Check confidence scores
3. Monitor "No matching document found" rate
4. Adjust thresholds based on user feedback
