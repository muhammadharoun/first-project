"""
Image Upload Schemas
Pydantic models for upload session management and status tracking
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class UploadStatusEnum(str, Enum):
    """Upload processing states (mirrors model enum)"""
    INITIATED = "initiated"
    UPLOADING = "uploading"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class UploadSessionCreate(BaseModel):
    """Request to initiate an upload session"""
    menu_item_id: int = Field(..., description="Menu item to attach image to")
    filename: str = Field(..., description="Original filename")
    content_type: str = Field(..., description="MIME type (e.g., image/jpeg)")
    idempotency_key: Optional[str] = Field(None, description="Client-generated unique key for retry safety")


class UploadSessionResponse(BaseModel):
    """Response from initiating upload session"""
    upload_id: str = Field(..., description="Unique upload session ID (UUID)")
    menu_item_id: int
    restaurant_id: int
    upload_url: str = Field(..., description="URL to POST file to")
    status: UploadStatusEnum
    created_at: datetime
    expires_at: Optional[datetime] = Field(None, description="Session expiration time")

    class Config:
        from_attributes = True


class UploadProgress(BaseModel):
    """Upload status information (for long polling)"""
    upload_id: str
    status: UploadStatusEnum
    progress_percent: float = Field(..., ge=0, le=100)
    message: str = Field(..., description="Human-readable status message")

    # Detailed state
    uploaded_at: Optional[datetime] = None
    processing_started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    # Results (when completed)
    processed_url: Optional[str] = Field(None, description="URL to optimized image")
    thumbnail_url: Optional[str] = Field(None, description="URL to thumbnail")

    # Error information (when failed)
    error_message: Optional[str] = None
    retry_count: int = 0
    can_retry: bool = True

    class Config:
        from_attributes = True


class UploadComplete(BaseModel):
    """Response when upload is fully complete"""
    upload_id: str
    menu_item_id: int
    status: UploadStatusEnum
    processed_url: str
    thumbnail_url: str
    original_size: int
    processing_duration_ms: Optional[int] = None
    completed_at: datetime


class UploadError(BaseModel):
    """Error response for failed uploads"""
    upload_id: str
    status: UploadStatusEnum
    error_message: str
    error_code: str  # e.g., "invalid_format", "file_too_large", "processing_failed"
    retry_count: int
    can_retry: bool
    failed_at: datetime


class LongPollRequest(BaseModel):
    """Parameters for long polling status endpoint"""
    timeout: int = Field(default=25, ge=5, le=60, description="Max seconds to wait for status change")
    expected_status: Optional[UploadStatusEnum] = Field(None, description="Current status client knows about")
