# Document Management Guide

## Adding Documents

### Via Web Interface

1. Navigate to "Upload" page
2. Select file (PDF or DOCX)
3. Fill in metadata
4. Click "Upload"

### Supported Formats

- **PDF**: Full text extraction with page numbers preserved
- **DOCX**: Structure and headings preserved

### File Size Limits

- Maximum file size: 50MB (configurable)
- Recommended: <10MB for faster processing

## Document Metadata

- **Title**: Document name (defaults to filename)
- **Type**: brief, memo, contract, case_summary, research, other
- **Matter Number**: Case or matter identifier (optional)

## Removing Documents

1. Navigate to "Documents" page
2. Find document to delete
3. Click "Delete" button
4. Confirm deletion

**Note**: Deletion is soft-delete. Documents are marked inactive but chunks remain in database for audit purposes.

## Re-indexing Documents

To re-index a document:

1. Delete the document
2. Upload it again with same or updated metadata

## Google Drive Sync (Optional)

If enabled:

1. Configure `GOOGLE_DRIVE_FOLDER_ID` in environment
2. Documents in the folder will sync automatically
3. New documents added to Drive folder are imported
4. All sync operations are logged for audit

**Privacy Note**: Documents synced from Google Drive are accessible to Google. Use only if privacy requirements allow.

## Best Practices

1. **Organize by Matter**: Use consistent matter numbers for related documents
2. **Complete Documents**: Upload full documents, not excerpts
3. **Metadata Accuracy**: Provide accurate titles and types for better search
4. **Regular Updates**: Re-upload documents if they are updated
