# File Upload System

## Overview
The Learning Management System now supports file uploads for learning materials including PDFs, PowerPoint presentations, Word documents, images, videos, and audio files.

## Features
- ✅ **Multiple File Types**: PDF, PPT, PPTX, DOC, DOCX, Images, Videos, Audio
- ✅ **Drag & Drop Interface**: Modern frontend with progress tracking
- ✅ **File Validation**: MIME type detection and security checks
- ✅ **Deduplication**: Prevents duplicate files using SHA256 hashing
- ✅ **Rate Limiting**: Upload endpoints are rate-limited for security
- ✅ **Access Control**: Files are linked to learning modules with permissions
- ✅ **Download Management**: Configurable download permissions per file

## API Endpoints

### Upload Files
```http
POST /api/v1/content/modules/{module_id}/upload
Content-Type: multipart/form-data

file: <file>
description: <optional description>
is_downloadable: <true/false>
```

### Bulk Upload
```http
POST /api/v1/content/modules/{module_id}/upload-multiple
Content-Type: multipart/form-data

files: <multiple files>
descriptions: <optional array of descriptions>
is_downloadable: <true/false>
```

### List Files
```http
GET /api/v1/content/modules/{module_id}/files
Authorization: Bearer <token>
```

### Download File
```http
GET /api/v1/content/files/{file_id}/download
Authorization: Bearer <token>
```

### Update File Metadata
```http
PUT /api/v1/content/files/{file_id}
Content-Type: application/json

{
  "description": "Updated description",
  "is_downloadable": true
}
```

### Delete File
```http
DELETE /api/v1/content/files/{file_id}
Authorization: Bearer <token>
```

## Configuration

### File Limits (backend/app/core/config.py)
```python
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
MAX_FILES_PER_MODULE = 20
UPLOAD_DIR = "uploads"
```

### Allowed File Types
- **Documents**: PDF, DOC, DOCX, PPT, PPTX
- **Images**: JPEG, PNG, GIF, WebP
- **Videos**: MP4, WebM
- **Audio**: MP3, WAV
- **Text**: TXT, CSV

## Database Schema

### file_attachments
- `id` - Unique identifier
- `module_id` - Associated learning module
- `filename` - Generated unique filename
- `original_filename` - User's original filename
- `file_path` - Path on disk
- `file_size` - Size in bytes
- `mime_type` - Detected MIME type
- `file_hash` - SHA256 hash for deduplication
- `description` - Optional description
- `is_downloadable` - Download permission flag
- `uploaded_by` - User who uploaded the file
- `uploaded_at` - Upload timestamp

### file_processing_jobs
- `id` - Job identifier
- `file_id` - Associated file
- `job_type` - Processing type (thumbnail, conversion, etc.)
- `status` - pending, processing, completed, failed
- `result_path` - Path to processed result
- `error_message` - Error details if failed
- `created_at` - Job creation time
- `completed_at` - Job completion time

## Security Features

### File Validation
- MIME type detection using Python's `mimetypes` library
- File extension validation
- Dangerous extension blocking (.exe, .bat, .cmd, etc.)
- File size limits

### Access Control
- Files are scoped to learning modules
- User permissions are checked for upload/download
- JWT authentication required for all operations

### Rate Limiting
- Upload endpoints: 10 uploads per minute
- Download endpoints: Standard API rate limits
- Bulk upload: Same limits apply per file

## Frontend Components

### FileUpload Component
```tsx
import { FileUpload } from './components/content/FileUpload'

<FileUpload 
  moduleId={moduleId}
  onUploadSuccess={(files) => console.log('Uploaded:', files)}
  maxFiles={20}
  maxSize={50 * 1024 * 1024}
/>
```

### FileList Component
```tsx
import { FileList } from './components/content/FileList'

<FileList 
  moduleId={moduleId}
  onFileDeleted={(fileId) => console.log('Deleted:', fileId)}
/>
```

## Installation & Setup

1. **Install Dependencies**
   ```bash
   # Backend - no additional dependencies needed
   # Frontend
   npm install react-dropzone
   ```

2. **Create Database Tables**
   ```bash
   cd backend
   python migrate_file_storage.py
   ```

3. **Create Upload Directory**
   ```bash
   mkdir backend/uploads
   ```

4. **Start Server**
   ```bash
   cd backend
   python -c "import uvicorn; uvicorn.run('app.main:app', host='0.0.0.0', port=8000, reload=True)"
   ```

## Testing

Run the test script to verify everything is working:
```bash
cd backend
python test_file_upload.py
```

## Troubleshooting

### Common Issues

1. **Import Error: python-magic**
   - Fixed: We use Python's built-in `mimetypes` library instead
   - No additional system dependencies required

2. **Upload Directory Missing**
   ```bash
   mkdir backend/uploads
   ```

3. **Database Tables Missing**
   ```bash
   python migrate_file_storage.py
   ```

4. **File Size Too Large**
   - Check `MAX_FILE_SIZE` in config.py
   - Default is 50MB, increase if needed

5. **MIME Type Not Allowed**
   - Check `ALLOWED_FILE_TYPES` in config.py
   - Add new MIME types as needed

## File Storage Structure
```
backend/
├── uploads/
│   ├── 2024/
│   │   ├── 01/
│   │   │   ├── document_abc123.pdf
│   │   │   └── presentation_def456.pptx
│   │   └── 02/
│   └── ...
```

Files are organized by year/month for better management and performance.