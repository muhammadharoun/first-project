"""
Image Upload Models
Track upload sessions and processing status for menu item images
"""

from sqlalchemy import Column, Integer, String, DateTime, Enum, Float, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum


class UploadStatus(enum.Enum):
    """Upload processing states"""
    INITIATED = "initiated"        # Session created, awaiting file
    UPLOADING = "uploading"        # File transfer in progress
    QUEUED = "queued"             # Upload complete, queued for processing
    PROCESSING = "processing"      # Image being resized/optimized
    COMPLETED = "completed"        # Processing complete, ready to use
    FAILED = "failed"             # Processing failed


class ImageUpload(Base):
    """
    Track image upload sessions for menu items
    Supports idempotency, retries, and detailed status tracking
    """
    __tablename__ = "image_uploads"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(String, unique=True, nullable=False, index=True)  # UUID for client reference
    menu_item_id = Column(Integer, ForeignKey("menu_items.id"), nullable=False)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False)

    # Upload metadata
    filename = Column(String, nullable=False)
    original_size = Column(Integer, nullable=True)  # bytes
    content_type = Column(String, nullable=True)

    # Processing status
    status = Column(Enum(UploadStatus, values_callable=lambda x: [e.value for e in x]), default=UploadStatus.INITIATED, nullable=False)
    progress_percent = Column(Float, default=0.0)  # 0-100

    # Storage paths
    original_path = Column(String, nullable=True)   # Path to uploaded file
    processed_path = Column(String, nullable=True)  # Path to optimized image
    thumbnail_path = Column(String, nullable=True)  # Path to thumbnail

    # Error tracking
    error_message = Column(String, nullable=True)
    retry_count = Column(Integer, default=0)

    # Idempotency
    idempotency_key = Column(String, unique=True, nullable=True, index=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    uploaded_at = Column(DateTime(timezone=True), nullable=True)  # When file was received
    processing_started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    menu_item = relationship("MenuItem", back_populates="uploads")
    restaurant = relationship("Restaurant")
