"""File storage utilities."""
import os
import uuid
from pathlib import Path
from typing import BinaryIO

from fastapi import UploadFile, HTTPException

# Configuration
UPLOAD_DIR = Path("./uploads")
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB in bytes
ALLOWED_EXTENSIONS = {
    # Images
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg",
    # Documents
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".txt", ".csv", ".md",
    # Archives
    ".zip", ".tar", ".gz",
}

# Ensure upload directory exists
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def get_file_extension(filename: str) -> str:
    """Get file extension from filename."""
    return Path(filename).suffix.lower()


def is_allowed_file(filename: str) -> bool:
    """Check if file extension is allowed."""
    extension = get_file_extension(filename)
    return extension in ALLOWED_EXTENSIONS


def generate_unique_filename(original_filename: str) -> str:
    """Generate a unique filename while preserving extension."""
    extension = get_file_extension(original_filename)
    unique_name = f"{uuid.uuid4()}{extension}"
    return unique_name


def get_file_path(filename: str) -> Path:
    """Get full path for a file in the upload directory."""
    return UPLOAD_DIR / filename


async def save_upload_file(upload_file: UploadFile) -> tuple[str, str, int]:
    """
    Save an uploaded file to disk.
    
    Args:
        upload_file: FastAPI UploadFile object
    
    Returns:
        Tuple of (unique_filename, original_filename, file_size)
    
    Raises:
        HTTPException: If file is too large or has invalid extension
    """
    # Validate file extension
    if not upload_file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")
    
    if not is_allowed_file(upload_file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed extensions: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Generate unique filename
    unique_filename = generate_unique_filename(upload_file.filename)
    file_path = get_file_path(unique_filename)
    
    # Save file and check size
    file_size = 0
    try:
        with open(file_path, "wb") as f:
            while chunk := await upload_file.read(8192):  # Read in 8KB chunks
                file_size += len(chunk)
                
                # Check file size limit
                if file_size > MAX_FILE_SIZE:
                    # Delete partially written file
                    f.close()
                    file_path.unlink(missing_ok=True)
                    raise HTTPException(
                        status_code=413,
                        detail=f"File too large. Maximum size: {MAX_FILE_SIZE / 1024 / 1024}MB"
                    )
                
                f.write(chunk)
    except HTTPException:
        raise
    except Exception as e:
        # Clean up on error
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")
    
    return unique_filename, upload_file.filename or "unknown", file_size


def delete_file(filename: str) -> bool:
    """
    Delete a file from the upload directory.
    
    Args:
        filename: Name of the file to delete
    
    Returns:
        True if file was deleted, False if file didn't exist
    """
    file_path = get_file_path(filename)
    
    if file_path.exists():
        file_path.unlink()
        return True
    
    return False


def get_file_size(filename: str) -> int:
    """Get size of a file in bytes."""
    file_path = get_file_path(filename)
    
    if file_path.exists():
        return file_path.stat().st_size
    
    return 0


def file_exists(filename: str) -> bool:
    """Check if a file exists in the upload directory."""
    file_path = get_file_path(filename)
    return file_path.exists()
