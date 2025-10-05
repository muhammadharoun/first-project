"""
Feature 7: Image Upload for Menu Items
Request-Response for upload + Long Polling for processing status
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import asyncio
import os
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from database import get_db
from config import get_settings
from models.upload import ImageUpload, UploadStatus
from models.restaurant import MenuItem, Restaurant
from schemas.upload import (
    UploadSessionCreate, UploadSessionResponse, UploadProgress,
    UploadComplete, UploadError, UploadStatusEnum
)
from auth import verify_token
from image_processor import process_image_async, validate_image_file

router = APIRouter(prefix="/uploads", tags=["uploads"])
settings = get_settings()


# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.join(settings.UPLOAD_DIR, "originals"), exist_ok=True)
os.makedirs(os.path.join(settings.UPLOAD_DIR, "processed"), exist_ok=True)


@router.post("/initiate", response_model=UploadSessionResponse)
async def initiate_upload_session(
    session_data: UploadSessionCreate,
    db: Session = Depends(get_db)
):
    """
    Step 1: Initiate upload session
    Creates an upload record and returns upload_id for client

    Request-Response pattern: immediate response with upload URL
    """
    # Validate menu item exists
    menu_item = db.query(MenuItem).filter(MenuItem.id == session_data.menu_item_id).first()
    if not menu_item:
        raise HTTPException(status_code=404, detail="Menu item not found")

    # Validate content type
    if session_data.content_type not in settings.ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid content type. Allowed: {', '.join(settings.ALLOWED_IMAGE_TYPES)}"
        )

    # Check for existing upload with same idempotency key (if provided)
    if session_data.idempotency_key:
        existing_upload = db.query(ImageUpload).filter(
            ImageUpload.idempotency_key == session_data.idempotency_key
        ).first()

        if existing_upload:
            # Return existing upload session (idempotent)
            return UploadSessionResponse(
                upload_id=existing_upload.upload_id,
                menu_item_id=existing_upload.menu_item_id,
                restaurant_id=existing_upload.restaurant_id,
                upload_url=f"/api/v1/uploads/{existing_upload.upload_id}",
                status=UploadStatusEnum(existing_upload.status.value),
                created_at=existing_upload.created_at,
                expires_at=existing_upload.created_at + timedelta(minutes=settings.UPLOAD_SESSION_EXPIRE_MINUTES)
            )

    # Create new upload session
    upload_id = str(uuid.uuid4())

    new_upload = ImageUpload(
        upload_id=upload_id,
        menu_item_id=session_data.menu_item_id,
        restaurant_id=menu_item.restaurant_id,
        filename=session_data.filename,
        content_type=session_data.content_type,
        status=UploadStatus.INITIATED,
        progress_percent=0.0,
        idempotency_key=session_data.idempotency_key
    )

    db.add(new_upload)
    db.commit()
    db.refresh(new_upload)

    return UploadSessionResponse(
        upload_id=new_upload.upload_id,
        menu_item_id=new_upload.menu_item_id,
        restaurant_id=new_upload.restaurant_id,
        upload_url=f"/api/v1/uploads/{new_upload.upload_id}",
        status=UploadStatusEnum(new_upload.status.value),
        created_at=new_upload.created_at,
        expires_at=new_upload.created_at + timedelta(minutes=settings.UPLOAD_SESSION_EXPIRE_MINUTES)
    )


@router.post("/{upload_id}")
async def upload_file(
    upload_id: str,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Step 2: Upload file
    Receives file via multipart/form-data
    Client shows upload progress using browser's native progress events

    Request-Response pattern: immediate response after file received
    Background task starts processing
    """
    # Get upload session
    upload = db.query(ImageUpload).filter(ImageUpload.upload_id == upload_id).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload session not found")

    # Check session hasn't expired
    if upload.created_at < datetime.now(timezone.utc) - timedelta(minutes=settings.UPLOAD_SESSION_EXPIRE_MINUTES):
        upload.status = UploadStatus.FAILED
        upload.error_message = "Upload session expired"
        db.commit()
        raise HTTPException(status_code=410, detail="Upload session expired")

    # Check session is in valid state
    if upload.status not in [UploadStatus.INITIATED, UploadStatus.UPLOADING]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot upload in current state: {upload.status.value}"
        )

    # Update status to uploading
    upload.status = UploadStatus.UPLOADING
    db.commit()

    try:
        # Save uploaded file
        file_ext = os.path.splitext(upload.filename)[1]
        original_filename = f"{upload_id}_original{file_ext}"
        original_path = os.path.join(settings.UPLOAD_DIR, "originals", original_filename)

        # Write file in chunks (simulates progress on client side)
        with open(original_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        # Get file size
        file_size = os.path.getsize(original_path)

        # Validate file
        is_valid, error_msg = validate_image_file(
            original_path,
            upload.content_type,
            settings.MAX_FILE_SIZE
        )

        if not is_valid:
            upload.status = UploadStatus.FAILED
            upload.error_message = error_msg
            db.commit()

            # Clean up invalid file
            if os.path.exists(original_path):
                os.remove(original_path)

            raise HTTPException(status_code=400, detail=error_msg)

        # Update upload record
        upload.original_path = original_path
        upload.original_size = file_size
        upload.uploaded_at = datetime.now(timezone.utc)
        upload.status = UploadStatus.QUEUED
        upload.progress_percent = 5.0
        db.commit()

        # Start background processing
        background_tasks.add_task(process_image_async, upload_id, db)

        return {
            "upload_id": upload_id,
            "status": "queued",
            "message": "File uploaded successfully. Processing started.",
            "file_size": file_size,
            "status_url": f"/api/v1/uploads/{upload_id}/status"
        }

    except HTTPException:
        raise
    except Exception as e:
        upload.status = UploadStatus.FAILED
        upload.error_message = f"Upload failed: {str(e)}"
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{upload_id}/status", response_model=UploadProgress)
async def get_upload_status_long_poll(
    upload_id: str,
    timeout: int = Query(default=25, ge=5, le=60, description="Seconds to wait for status change"),
    expected_status: Optional[str] = Query(None, description="Current status client knows about"),
    db: Session = Depends(get_db)
):
    """
    Step 3: Long polling for status updates
    Client calls this repeatedly to get processing status

    Long Polling pattern:
    - If status has changed, return immediately
    - If status unchanged, wait up to {timeout} seconds for change
    - Client should reconnect with exponential backoff
    """
    upload = db.query(ImageUpload).filter(ImageUpload.upload_id == upload_id).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")

    start_time = datetime.now(timezone.utc)
    check_interval = 0.5  # Check every 500ms

    while (datetime.now(timezone.utc) - start_time).total_seconds() < timeout:
        # Refresh upload from DB
        db.refresh(upload)

        # If status changed or is terminal, return immediately
        if expected_status is None or upload.status.value != expected_status:
            return build_upload_progress_response(upload)

        if upload.status in [UploadStatus.COMPLETED, UploadStatus.FAILED]:
            return build_upload_progress_response(upload)

        # Wait before checking again
        await asyncio.sleep(check_interval)

    # Timeout reached, return current status anyway
    db.refresh(upload)
    return build_upload_progress_response(upload)


@router.get("/{upload_id}/result")
async def get_upload_result(
    upload_id: str,
    db: Session = Depends(get_db)
):
    """
    Get final upload result (for completed uploads)
    Returns URLs to processed images
    """
    upload = db.query(ImageUpload).filter(ImageUpload.upload_id == upload_id).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")

    if upload.status == UploadStatus.COMPLETED:
        processing_duration = None
        if upload.completed_at and upload.processing_started_at:
            processing_duration = int(
                (upload.completed_at - upload.processing_started_at).total_seconds() * 1000
            )

        return UploadComplete(
            upload_id=upload.upload_id,
            menu_item_id=upload.menu_item_id,
            status=UploadStatusEnum(upload.status.value),
            processed_url=f"/api/v1/uploads/files/{os.path.basename(upload.processed_path)}",
            thumbnail_url=f"/api/v1/uploads/files/{os.path.basename(upload.thumbnail_path)}",
            original_size=upload.original_size,
            processing_duration_ms=processing_duration,
            completed_at=upload.completed_at
        )
    elif upload.status == UploadStatus.FAILED:
        return UploadError(
            upload_id=upload.upload_id,
            status=UploadStatusEnum(upload.status.value),
            error_message=upload.error_message,
            error_code="processing_failed",
            retry_count=upload.retry_count,
            can_retry=upload.retry_count < 3,
            failed_at=upload.created_at
        )
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Upload not complete. Current status: {upload.status.value}"
        )


@router.get("/files/{filename}")
async def serve_uploaded_file(filename: str):
    """
    Serve uploaded image files
    In production, use CDN or object storage (S3, etc.)
    """
    # Check in processed directory first
    processed_path = os.path.join(settings.UPLOAD_DIR, "processed", filename)
    if os.path.exists(processed_path):
        return FileResponse(processed_path)

    # Check originals
    originals_path = os.path.join(settings.UPLOAD_DIR, "originals", filename)
    if os.path.exists(originals_path):
        return FileResponse(originals_path)

    raise HTTPException(status_code=404, detail="File not found")


@router.delete("/{upload_id}")
async def cancel_upload(
    upload_id: str,
    db: Session = Depends(get_db)
):
    """
    Cancel an in-progress upload
    Cleans up files and marks upload as failed
    """
    upload = db.query(ImageUpload).filter(ImageUpload.upload_id == upload_id).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")

    if upload.status in [UploadStatus.COMPLETED]:
        raise HTTPException(status_code=400, detail="Cannot cancel completed upload")

    # Clean up files
    if upload.original_path and os.path.exists(upload.original_path):
        os.remove(upload.original_path)
    if upload.processed_path and os.path.exists(upload.processed_path):
        os.remove(upload.processed_path)
    if upload.thumbnail_path and os.path.exists(upload.thumbnail_path):
        os.remove(upload.thumbnail_path)

    # Mark as failed
    upload.status = UploadStatus.FAILED
    upload.error_message = "Cancelled by user"
    db.commit()

    return {"message": "Upload cancelled", "upload_id": upload_id}


# Helper Functions

def build_upload_progress_response(upload: ImageUpload) -> UploadProgress:
    """Build UploadProgress response from ImageUpload model"""

    # Determine message based on status
    status_messages = {
        UploadStatus.INITIATED: "Upload session created. Awaiting file.",
        UploadStatus.UPLOADING: "Receiving file...",
        UploadStatus.QUEUED: "Upload complete. Queued for processing.",
        UploadStatus.PROCESSING: f"Processing image... {upload.progress_percent:.0f}%",
        UploadStatus.COMPLETED: "Processing complete!",
        UploadStatus.FAILED: f"Failed: {upload.error_message}"
    }

    response = UploadProgress(
        upload_id=upload.upload_id,
        status=UploadStatusEnum(upload.status.value),
        progress_percent=upload.progress_percent,
        message=status_messages.get(upload.status, "Processing..."),
        uploaded_at=upload.uploaded_at,
        processing_started_at=upload.processing_started_at,
        completed_at=upload.completed_at,
        retry_count=upload.retry_count,
        can_retry=upload.retry_count < 3
    )

    # Add URLs if completed
    if upload.status == UploadStatus.COMPLETED:
        if upload.processed_path:
            response.processed_url = f"/api/v1/uploads/files/{os.path.basename(upload.processed_path)}"
        if upload.thumbnail_path:
            response.thumbnail_url = f"/api/v1/uploads/files/{os.path.basename(upload.thumbnail_path)}"

    # Add error if failed
    if upload.status == UploadStatus.FAILED:
        response.error_message = upload.error_message

    return response
