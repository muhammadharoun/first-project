# Feature 7: Menu Item Image Upload

**Communication Pattern**: Request-Response (for upload) + Long Polling (for processing status)

## Overview

This feature enables restaurant staff to upload images for menu items with:
- **Visible upload progress bar** during file transfer
- **Real-time processing status updates** via long polling
- **Background image processing** (resize, optimize, generate thumbnails)
- **Robust error handling** with retry support and idempotency

## Business Requirements

1. **Upload Progress**: Users need to see visible progress during file upload (0-100%)
2. **Processing Status**: Clear indication when image is being processed (queued → processing → complete)
3. **Processing Time**: 30 seconds to 3 minutes for image optimization and thumbnail generation
4. **Error Handling**: Clear error messages with retry capability
5. **File Validation**: Only allow image files (JPEG, PNG, WebP, GIF) up to 10MB

## Why This Pattern?

### Request-Response for Upload
- **Immediate feedback**: Client gets instant response when upload completes
- **Native progress**: Browser's built-in upload progress events provide smooth UX
- **Simple implementation**: Standard HTTP multipart upload with FormData
- **Reliable**: No WebSocket complexity for file transfer

### Long Polling for Processing Status
- **Near real-time updates**: Status changes delivered within seconds
- **Efficient**: Server responds immediately on state change, or after timeout
- **Reconnection logic**: Client automatically reconnects with exponential backoff
- **Battery-friendly**: Less resource intensive than SSE for infrequent updates
- **Firewall-friendly**: Works in environments that block SSE/WebSocket

### Alternative Patterns Considered
- **WebSocket**: Overkill for one-directional status updates; adds complexity
- **SSE**: Good option, but long polling is simpler and more robust for this use case
- **Short Polling**: Too chatty; would hammer server with requests every 2-5 seconds

## Architecture

### Flow Diagram

```
Client                        Backend                      Image Processor
  |                             |                                |
  |---(1) POST /uploads/initiate--->|                            |
  |<--- upload_id, upload_url ---|                                |
  |                             |                                |
  |---(2) POST /uploads/{id} ---->|                              |
  |     (multipart file upload)   |                              |
  |<--- "queued" --------------|                                |
  |                             |---(3) Background Task -------->|
  |                             |         process_image_async    |
  |                             |                                |
  |---(4) GET /status (poll)--->|                                |
  |     timeout=25s, status=queued|                              |
  |     [wait 25s or until change]|                              |
  |<--- progress: 50% ----------|<---(5) Update DB: processing --|
  |                             |                                |
  |---(6) GET /status (poll)--->|                                |
  |<--- progress: 85% ----------|                                |
  |                             |                                |
  |---(7) GET /status (poll)--->|                                |
  |<--- completed, URLs --------|<---(8) Update DB: completed ---|
  |                             |                                |
  |---(9) GET /result --------->|                                |
  |<--- processed_url, ---------|                                |
  |     thumbnail_url            |                                |
```

### Database Schema

**ImageUpload Table**:
```sql
CREATE TABLE image_uploads (
    id SERIAL PRIMARY KEY,
    upload_id VARCHAR UNIQUE NOT NULL,          -- UUID for client reference
    menu_item_id INTEGER REFERENCES menu_items,
    restaurant_id INTEGER REFERENCES restaurants,

    -- Upload metadata
    filename VARCHAR NOT NULL,
    original_size INTEGER,
    content_type VARCHAR,

    -- Processing status
    status VARCHAR NOT NULL,                     -- initiated, uploading, queued, processing, completed, failed
    progress_percent FLOAT DEFAULT 0.0,

    -- Storage paths
    original_path VARCHAR,
    processed_path VARCHAR,
    thumbnail_path VARCHAR,

    -- Error tracking
    error_message VARCHAR,
    retry_count INTEGER DEFAULT 0,

    -- Idempotency
    idempotency_key VARCHAR UNIQUE,

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    uploaded_at TIMESTAMP,
    processing_started_at TIMESTAMP,
    completed_at TIMESTAMP
);
```

**MenuItem Update**:
```sql
ALTER TABLE menu_items ADD COLUMN image_url VARCHAR;
```

## API Endpoints

### 1. Initiate Upload Session
**POST** `/api/v1/uploads/initiate`

Creates an upload session and returns upload URL.

**Request**:
```json
{
  "menu_item_id": 123,
  "filename": "pizza.jpg",
  "content_type": "image/jpeg",
  "idempotency_key": "optional-unique-key-for-retries"
}
```

**Response** (200 OK):
```json
{
  "upload_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "menu_item_id": 123,
  "restaurant_id": 5,
  "upload_url": "/api/v1/uploads/a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "initiated",
  "created_at": "2025-10-05T10:30:00Z",
  "expires_at": "2025-10-05T11:30:00Z"
}
```

### 2. Upload File
**POST** `/api/v1/uploads/{upload_id}`

Upload image file via multipart/form-data.

**Request**:
```
Content-Type: multipart/form-data

file: [binary image data]
```

**Response** (200 OK):
```json
{
  "upload_id": "a1b2c3d4-...",
  "status": "queued",
  "message": "File uploaded successfully. Processing started.",
  "file_size": 2457600,
  "status_url": "/api/v1/uploads/a1b2c3d4-.../status"
}
```

### 3. Long Poll for Status
**GET** `/api/v1/uploads/{upload_id}/status`

**Query Parameters**:
- `timeout` (int, default=25): Seconds to wait for status change (5-60)
- `expected_status` (string, optional): Current status client knows about

**Response** (200 OK):
```json
{
  "upload_id": "a1b2c3d4-...",
  "status": "processing",
  "progress_percent": 75.0,
  "message": "Processing image... 75%",
  "uploaded_at": "2025-10-05T10:31:00Z",
  "processing_started_at": "2025-10-05T10:31:05Z",
  "retry_count": 0,
  "can_retry": true
}
```

**Status Values**:
- `initiated` - Session created, awaiting file
- `uploading` - File transfer in progress
- `queued` - Upload complete, queued for processing
- `processing` - Image being resized/optimized
- `completed` - Processing complete
- `failed` - Processing failed

### 4. Get Final Result
**GET** `/api/v1/uploads/{upload_id}/result`

Returns URLs to processed images (only when status = completed).

**Response** (200 OK):
```json
{
  "upload_id": "a1b2c3d4-...",
  "menu_item_id": 123,
  "status": "completed",
  "processed_url": "/api/v1/uploads/files/a1b2c3d4_optimized.jpg",
  "thumbnail_url": "/api/v1/uploads/files/a1b2c3d4_thumbnail.jpg",
  "original_size": 2457600,
  "processing_duration_ms": 45230,
  "completed_at": "2025-10-05T10:32:00Z"
}
```

### 5. Serve Files
**GET** `/api/v1/uploads/files/{filename}`

Serves processed image files.

### 6. Cancel Upload
**DELETE** `/api/v1/uploads/{upload_id}`

Cancels in-progress upload and cleans up files.

## Client Implementation

### JavaScript Example

```javascript
async function uploadImage(menuItemId, file) {
    // Step 1: Initiate session
    const session = await fetch('/api/v1/uploads/initiate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            menu_item_id: menuItemId,
            filename: file.name,
            content_type: file.type,
            idempotency_key: `upload_${Date.now()}_${Math.random()}`
        })
    }).then(r => r.json());

    const uploadId = session.upload_id;

    // Step 2: Upload file with progress
    const formData = new FormData();
    formData.append('file', file);

    const xhr = new XMLHttpRequest();
    xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable) {
            const percent = (e.loaded / e.total) * 100;
            updateProgressBar(percent);
        }
    });

    await new Promise((resolve, reject) => {
        xhr.addEventListener('load', () => {
            xhr.status === 200 ? resolve() : reject(new Error('Upload failed'));
        });
        xhr.open('POST', `/api/v1/uploads/${uploadId}`);
        xhr.send(formData);
    });

    // Step 3: Long poll for processing status
    let status = 'queued';
    while (status !== 'completed' && status !== 'failed') {
        const statusData = await fetch(
            `/api/v1/uploads/${uploadId}/status?timeout=25&expected_status=${status}`
        ).then(r => r.json());

        status = statusData.status;
        updateProgressBar(statusData.progress_percent);
        updateStatusMessage(statusData.message);

        if (status === 'completed') {
            const result = await fetch(`/api/v1/uploads/${uploadId}/result`).then(r => r.json());
            displayImages(result.processed_url, result.thumbnail_url);
        }
    }
}
```

## Image Processing

### Processing Steps

1. **Validation** (5%):
   - Verify file format (JPEG, PNG, WebP, GIF)
   - Check file size (max 10MB)
   - Validate image integrity

2. **Color Conversion** (30%):
   - Convert RGBA/LA/P to RGB for JPEG compatibility
   - Preserve transparency for PNG

3. **Resize Main Image** (50%):
   - Max dimensions: 1920x1080
   - Maintain aspect ratio
   - Use Lanczos resampling for quality

4. **Save Optimized Version** (70%):
   - JPEG format, quality=85
   - Optimize for web delivery

5. **Generate Thumbnail** (85%):
   - Dimensions: 300x300
   - Crop to fit (center crop)
   - JPEG quality=85

6. **Update Database** (100%):
   - Save file paths
   - Update menu item image_url
   - Mark as completed

### File Storage Structure

```
uploads/
├── originals/
│   └── {upload_id}_original.jpg
├── processed/
    ├── {upload_id}_optimized.jpg
    └── {upload_id}_thumbnail.jpg
```

## Error Handling

### Client-Side Errors
- **File too large**: Check size before upload
- **Invalid format**: Validate extension/MIME type
- **Session expired**: Show clear message, allow retry

### Server-Side Errors
- **Processing failed**: Store error message, allow retry
- **Network timeout**: Client reconnects with exponential backoff
- **Disk full**: Return 507 Insufficient Storage

### Retry Logic

```python
# Server tracks retry count
upload.retry_count += 1
if upload.retry_count >= 3:
    upload.status = UploadStatus.FAILED
    # No more retries allowed
```

## Security Considerations

1. **File Validation**:
   - Verify MIME type AND file signature
   - Use PIL to validate actual image data

2. **Size Limits**:
   - Max file size: 10MB
   - Max image dimensions: 1920x1080

3. **Path Sanitization**:
   - Use UUID-based filenames
   - Never trust user-provided paths

4. **Authentication** (future):
   - Require restaurant staff authentication
   - Verify menu_item belongs to staff's restaurant

## Performance Optimizations

1. **Background Processing**:
   - FastAPI BackgroundTasks for async processing
   - Doesn't block upload response

2. **Long Polling Efficiency**:
   - 25s timeout balances responsiveness vs server load
   - Client reconnects only on status change

3. **File Storage** (production):
   - Use CDN/S3 for serving images
   - Pre-signed URLs for direct upload to cloud

## Testing

### Manual Testing Flow

1. Create a menu item: POST `/api/v1/restaurants/menu-items`
2. Open `frontend/upload.html` in browser
3. Enter menu item ID
4. Select image file (< 10MB)
5. Click "Start Upload"
6. Watch progress bar during upload
7. Observe long polling indicator during processing
8. View processed images when complete

### Test Cases

- ✅ Valid JPEG upload
- ✅ Valid PNG upload
- ✅ File too large (> 10MB)
- ✅ Invalid format (PDF, SVG)
- ✅ Corrupt image file
- ✅ Session timeout (> 60 min)
- ✅ Network interruption during upload
- ✅ Idempotency key collision
- ✅ Menu item doesn't exist
- ✅ Long polling timeout behavior

## Dependencies

```
# Python packages
pip install Pillow  # Image processing
pip install python-multipart  # File upload support
```

Already installed:
- FastAPI
- SQLAlchemy
- Pydantic

## Production Considerations

1. **Cloud Storage**:
   - Replace local filesystem with S3/GCS
   - Use pre-signed URLs for uploads

2. **CDN**:
   - Serve images via CloudFront/CloudFlare
   - Cache optimized images

3. **Queue System**:
   - Replace BackgroundTasks with Celery/RabbitMQ
   - Better monitoring and retry logic

4. **Monitoring**:
   - Track upload success rate
   - Alert on processing failures
   - Monitor storage usage

## Files in This Implementation

- `backend/models/upload.py` - ImageUpload database model
- `backend/schemas/upload.py` - Pydantic validation schemas
- `backend/routers/uploads.py` - API endpoints
- `backend/image_processor.py` - Image processing logic
- `backend/config.py` - Upload configuration settings
- `frontend/upload.html` - Upload UI with progress bar

## Related Features

- **Feature 1**: Uses same Request-Response pattern for CRUD
- **Feature 2**: Could use SSE for status (alternative to long polling)
- **Feature 4**: Similar status tracking pattern for order processing

---

**Pattern Summary**: Request-Response for synchronous upload + Long Polling for asynchronous processing status = Optimal UX for file uploads with processing delays.
