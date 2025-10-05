"""
Image Processing Utilities
Background image processing: resize, optimize, generate thumbnails
"""

import os
import asyncio
from PIL import Image
from pathlib import Path
from datetime import datetime, timezone
from typing import Tuple, Optional
from sqlalchemy.orm import Session

from config import get_settings
from models.upload import ImageUpload, UploadStatus
from models.restaurant import MenuItem

settings = get_settings()


class ImageProcessingError(Exception):
    """Custom exception for image processing errors"""
    pass


async def process_image_async(upload_id: str, db: Session) -> bool:
    """
    Process uploaded image asynchronously
    - Validates image format
    - Resizes to max dimensions
    - Generates optimized version
    - Creates thumbnail
    - Updates database with results

    Returns True if successful, False otherwise
    """
    try:
        # Get upload record
        upload = db.query(ImageUpload).filter(ImageUpload.upload_id == upload_id).first()
        if not upload:
            raise ImageProcessingError(f"Upload {upload_id} not found")

        # Update status to processing
        upload.status = UploadStatus.PROCESSING
        upload.processing_started_at = datetime.now(timezone.utc)
        upload.progress_percent = 10.0
        db.commit()

        # Validate original file exists
        if not upload.original_path or not os.path.exists(upload.original_path):
            raise ImageProcessingError("Original file not found")

        # Open and validate image
        try:
            with Image.open(upload.original_path) as img:
                # Validate format
                if img.format.lower() not in ['jpeg', 'jpg', 'png', 'webp', 'gif']:
                    raise ImageProcessingError(f"Unsupported image format: {img.format}")

                upload.progress_percent = 20.0
                db.commit()

                # Convert RGBA to RGB if needed (for JPEG compatibility)
                if img.mode in ('RGBA', 'LA', 'P'):
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                    img = background

                upload.progress_percent = 30.0
                db.commit()

                # Resize main image if needed
                resized_img = resize_image(
                    img,
                    max_width=settings.MAX_IMAGE_WIDTH,
                    max_height=settings.MAX_IMAGE_HEIGHT
                )

                upload.progress_percent = 50.0
                db.commit()

                # Save optimized version
                processed_path = get_processed_path(upload.original_path, "optimized")
                os.makedirs(os.path.dirname(processed_path), exist_ok=True)

                resized_img.save(
                    processed_path,
                    format='JPEG',
                    quality=settings.IMAGE_QUALITY,
                    optimize=True
                )

                upload.processed_path = processed_path
                upload.progress_percent = 70.0
                db.commit()

                # Generate thumbnail
                thumbnail = resize_image(
                    img,
                    max_width=settings.THUMBNAIL_WIDTH,
                    max_height=settings.THUMBNAIL_HEIGHT,
                    crop_to_fit=True
                )

                upload.progress_percent = 85.0
                db.commit()

                # Save thumbnail
                thumbnail_path = get_processed_path(upload.original_path, "thumbnail")
                thumbnail.save(
                    thumbnail_path,
                    format='JPEG',
                    quality=settings.IMAGE_QUALITY,
                    optimize=True
                )

                upload.thumbnail_path = thumbnail_path
                upload.progress_percent = 95.0
                db.commit()

                # Simulate processing delay (30s-3min as per requirements)
                # In production, this would be actual processing time
                await asyncio.sleep(2)  # Reduced for demo, increase to 30+ for realistic testing

                # Update menu item with processed image URL
                menu_item = db.query(MenuItem).filter(MenuItem.id == upload.menu_item_id).first()
                if menu_item:
                    menu_item.image_url = f"/uploads/{os.path.basename(processed_path)}"

                # Mark as completed
                upload.status = UploadStatus.COMPLETED
                upload.progress_percent = 100.0
                upload.completed_at = datetime.now(timezone.utc)
                upload.error_message = None
                db.commit()

                return True

        except Exception as img_error:
            raise ImageProcessingError(f"Image processing failed: {str(img_error)}")

    except Exception as e:
        # Mark upload as failed
        upload.status = UploadStatus.FAILED
        upload.error_message = str(e)
        upload.retry_count += 1
        db.commit()
        return False


def resize_image(
    img: Image.Image,
    max_width: int,
    max_height: int,
    crop_to_fit: bool = False
) -> Image.Image:
    """
    Resize image maintaining aspect ratio
    If crop_to_fit=True, crops to exact dimensions (for thumbnails)
    """
    original_width, original_height = img.size

    if crop_to_fit:
        # Calculate dimensions to crop to target aspect ratio
        target_ratio = max_width / max_height
        current_ratio = original_width / original_height

        if current_ratio > target_ratio:
            # Image is wider, crop width
            new_width = int(original_height * target_ratio)
            offset = (original_width - new_width) // 2
            img = img.crop((offset, 0, offset + new_width, original_height))
        elif current_ratio < target_ratio:
            # Image is taller, crop height
            new_height = int(original_width / target_ratio)
            offset = (original_height - new_height) // 2
            img = img.crop((0, offset, original_width, offset + new_height))

        # Now resize to target dimensions
        return img.resize((max_width, max_height), Image.Resampling.LANCZOS)
    else:
        # Just resize maintaining aspect ratio
        if original_width <= max_width and original_height <= max_height:
            return img  # No resize needed

        ratio = min(max_width / original_width, max_height / original_height)
        new_size = (int(original_width * ratio), int(original_height * ratio))
        return img.resize(new_size, Image.Resampling.LANCZOS)


def get_processed_path(original_path: str, suffix: str) -> str:
    """Generate path for processed images (optimized, thumbnail)"""
    path_obj = Path(original_path)
    parent = path_obj.parent
    stem = path_obj.stem

    return str(parent / f"{stem}_{suffix}.jpg")


def validate_image_file(file_path: str, content_type: str, max_size: int) -> Tuple[bool, Optional[str]]:
    """
    Validate uploaded image file
    Returns: (is_valid, error_message)
    """
    # Check file exists
    if not os.path.exists(file_path):
        return False, "File not found"

    # Check file size
    file_size = os.path.getsize(file_path)
    if file_size > max_size:
        return False, f"File too large: {file_size} bytes (max: {max_size})"

    # Check content type
    if content_type not in settings.ALLOWED_IMAGE_TYPES:
        return False, f"Invalid content type: {content_type}"

    # Try to open as image
    try:
        with Image.open(file_path) as img:
            img.verify()  # Verify it's a valid image
        return True, None
    except Exception as e:
        return False, f"Invalid image file: {str(e)}"
