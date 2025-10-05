# Feature 7: Image Upload - Quick Setup Guide

## Prerequisites

1. **Install Pillow** (Python image processing library):
```bash
pip install Pillow
```

2. **Install python-multipart** (for file upload support):
```bash
pip install python-multipart
```

## Database Setup

Run from `backend/` directory:

```bash
python create_tables.py
```

This creates the `image_uploads` table and adds `image_url` column to `menu_items`.

## Start the Backend

From `backend/` directory:

```bash
python main.py
```

Backend runs on: http://localhost:8000

## Test the Feature

### Option 1: Web Interface (Recommended)

1. Open `frontend/upload.html` in your browser
2. Or navigate to: http://localhost:8080/upload.html (if serving frontend)

### Option 2: API Testing (Swagger UI)

Navigate to: http://localhost:8000/docs

Test endpoints in order:
1. **POST** `/api/v1/uploads/initiate` - Create upload session
2. **POST** `/api/v1/uploads/{upload_id}` - Upload file
3. **GET** `/api/v1/uploads/{upload_id}/status` - Check status (long polling)
4. **GET** `/api/v1/uploads/{upload_id}/result` - Get final URLs

## Quick Test Flow

1. **Create a menu item first** (or use existing ID):
```bash
# Example: Create menu item for restaurant ID 1
curl -X POST http://localhost:8000/api/v1/restaurants/1/menu-items \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Pizza", "description": "Test", "price": 12.99}'
```

Note the `id` returned (e.g., 1).

2. **Open upload.html**:
   - Enter the menu item ID
   - Select an image file (JPEG/PNG, < 10MB)
   - Click "Start Upload"

3. **Watch the process**:
   - ✅ Upload progress bar (0-70%)
   - 🔄 Long polling indicator
   - ✅ Processing complete (optimized + thumbnail)

## How It Works

### 3-Step Process:

**Step 1: Initiate Upload** (Request-Response)
- POST `/uploads/initiate` with menu_item_id, filename
- Returns `upload_id` and `upload_url`
- ~5ms response time

**Step 2: Upload File** (Request-Response with native progress)
- POST `/uploads/{upload_id}` with file data
- Browser shows native upload progress
- Returns "queued" status
- Background task starts processing

**Step 3: Long Polling for Status** (Long Polling)
- GET `/uploads/{upload_id}/status?timeout=25`
- Server waits up to 25s for status change
- Returns immediately on state change
- Client reconnects automatically
- Processing: queued → processing → completed

### Processing Steps:

1. Validate image (format, size, integrity)
2. Convert color space (RGBA → RGB)
3. Resize to max 1920x1080 (maintain aspect ratio)
4. Save optimized JPEG (quality=85)
5. Generate 300x300 thumbnail (crop to fit)
6. Update menu_item.image_url
7. Mark upload as completed

**Total processing time**: 2-60 seconds (configurable)

## File Storage

Images saved to:
```
backend/uploads/
├── originals/
│   └── {upload_id}_original.jpg
└── processed/
    ├── {upload_id}_optimized.jpg
    └── {upload_id}_thumbnail.jpg
```

In production, replace with S3/CDN.

## Configuration

Edit `backend/config.py`:

```python
# File Upload Settings
UPLOAD_DIR: str = "uploads"
MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
ALLOWED_IMAGE_TYPES: list = ["image/jpeg", "image/png", "image/webp", "image/gif"]
UPLOAD_SESSION_EXPIRE_MINUTES: int = 60

# Image Processing Settings
MAX_IMAGE_WIDTH: int = 1920
MAX_IMAGE_HEIGHT: int = 1080
THUMBNAIL_WIDTH: int = 300
THUMBNAIL_HEIGHT: int = 300
IMAGE_QUALITY: int = 85  # JPEG quality (0-100)
```

## Troubleshooting

### Error: "Module 'PIL' not found"
```bash
pip install Pillow
```

### Error: "Upload session expired"
- Sessions expire after 60 minutes
- Refresh page and retry

### Error: "File too large"
- Max file size: 10MB
- Compress image or change MAX_FILE_SIZE

### Error: "Invalid image file"
- Only JPEG, PNG, WebP, GIF allowed
- File must be valid image (not corrupt)

### Long polling timeout
- Default timeout: 25 seconds
- Client automatically reconnects
- Max 20 polls (~8 minutes total)

## API Endpoints Summary

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/uploads/initiate` | Create upload session |
| POST | `/uploads/{id}` | Upload file |
| GET | `/uploads/{id}/status` | Long poll for status |
| GET | `/uploads/{id}/result` | Get final URLs (when complete) |
| GET | `/uploads/files/{filename}` | Serve image file |
| DELETE | `/uploads/{id}` | Cancel upload |

## Example cURL Commands

### 1. Initiate Upload
```bash
curl -X POST http://localhost:8000/api/v1/uploads/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "menu_item_id": 1,
    "filename": "pizza.jpg",
    "content_type": "image/jpeg",
    "idempotency_key": "unique-key-123"
  }'
```

### 2. Upload File
```bash
curl -X POST http://localhost:8000/api/v1/uploads/YOUR_UPLOAD_ID \
  -F "file=@/path/to/pizza.jpg"
```

### 3. Check Status (Long Polling)
```bash
curl -X GET "http://localhost:8000/api/v1/uploads/YOUR_UPLOAD_ID/status?timeout=25&expected_status=queued"
```

### 4. Get Result
```bash
curl -X GET http://localhost:8000/api/v1/uploads/YOUR_UPLOAD_ID/result
```

## Next Steps

- View implementation details: `backend/implementations/feature7/README.md`
- Customize image processing settings
- Add authentication (require restaurant staff token)
- Deploy to production with S3/CDN

---

**Pattern Used**: Request-Response (upload) + Long Polling (status) = Optimal UX for file uploads with processing delays!
