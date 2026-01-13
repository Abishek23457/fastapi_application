"""File upload and management endpoints."""
import uuid
from typing import Any

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, Request
from fastapi.responses import FileResponse
from sqlmodel import Session, select, func, col

from app.api.deps import SessionDep, CurrentUser
from app.core import storage
from app.core.audit import log_file_action
from app.models import (
    FileUpload,
    FileUploadCreate,
    FileUploadPublic,
    FileUploadsPublic,
    Message,
    User,
)

router = APIRouter()


@router.post("/", response_model=FileUploadPublic)
async def upload_file(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    file: UploadFile = File(...),
    request: Request,
) -> Any:
    """
    Upload a new file.
    
    Maximum file size: 10MB
    Allowed types: images, documents, archives
    """
    # Save file to disk
    unique_filename, original_filename, file_size = await storage.save_upload_file(file)
    
    # Create database record
    file_data = FileUploadCreate(
        filename=unique_filename,
        original_filename=original_filename,
        file_size=file_size,
        content_type=file.content_type or "application/octet-stream",
        file_path=str(storage.get_file_path(unique_filename)),
    )
    
    db_file = FileUpload.model_validate(
        file_data,
        update={"owner_id": current_user.id}
    )
    
    session.add(db_file)
    session.commit()
    session.refresh(db_file)
    
    # Log the action
    log_file_action(
        session=session,
        user=current_user,
        action="upload",
        file_id=db_file.id,
        filename=original_filename,
        request=request,
    )
    
    return db_file


@router.get("/", response_model=FileUploadsPublic)
def get_files(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve files uploaded by the current user.
    """
    # Count total files for this user
    count_statement = select(func.count()).select_from(FileUpload).where(
        FileUpload.owner_id == current_user.id
    )
    count = session.exec(count_statement).one()
    
    # Get paginated files
    statement = (
        select(FileUpload)
        .where(FileUpload.owner_id == current_user.id)
        .offset(skip)
        .limit(limit)
        .order_by(col(FileUpload.created_at).desc())
    )
    files = session.exec(statement).all()
    
    return FileUploadsPublic(data=files, count=count)


@router.get("/{file_id}", response_model=FileUploadPublic)
def get_file(
    file_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """
    Get file metadata by ID.
    """
    file = session.get(FileUpload, file_id)
    
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Check ownership
    if file.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    return file


@router.get("/{file_id}/download")
def download_file(
    file_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> FileResponse:
    """
    Download a file.
    """
    file = session.get(FileUpload, file_id)
    
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Check ownership
    if file.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    # Check if file exists on disk
    if not storage.file_exists(file.filename):
        raise HTTPException(status_code=404, detail="File not found on disk")
    
    file_path = storage.get_file_path(file.filename)
    
    return FileResponse(
        path=file_path,
        filename=file.original_filename,
        media_type=file.content_type,
    )


@router.delete("/{file_id}", response_model=Message)
def delete_file(
    file_id: uuid.UUID,
    request: Request,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """
    Delete a file.
    """
    file = session.get(FileUpload, file_id)
    
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Check ownership
    if file.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    # Delete file from disk
    storage.delete_file(file.filename)
    
    # Log the action before deleting from database
    log_file_action(
        session=session,
        user=current_user,
        action="delete",
        file_id=file.id,
        filename=file.original_filename,
        request=request,
    )
    
    # Delete from database
    session.delete(file)
    session.commit()
    
    return Message(message="File deleted successfully")
