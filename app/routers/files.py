"""
File management routes: upload, download, list, delete, and share files.
"""
import uuid
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List
from app.database import get_db
from app.models import User, File as FileModel, SharedFile
from app.schemas import (
    FileResponse,
    FileListResponse,
    ShareFileRequest,
    ShareFileResponse,
    UnshareFileRequest
)
from app.deps import get_current_active_user
from app.s3 import (
    upload_file_to_s3,
    delete_file_from_s3,
    generate_download_url
)
from app.config import settings

router = APIRouter(prefix="/files", tags=["files"])


def validate_file(file: UploadFile) -> None:
    """
    Validate file type and size.
    
    Args:
        file: UploadFile object
        
    Raises:
        HTTPException: If file validation fails
    """
    # Check file type
    if file.content_type not in settings.ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed types: {', '.join(settings.ALLOWED_MIME_TYPES)}"
        )


@router.post("/upload", response_model=FileResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Upload a file to S3 and store metadata in database.
    
    Args:
        file: The file to upload
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        File metadata
        
    Raises:
        HTTPException: If file validation fails or upload fails
    """
    # Validate file type
    validate_file(file)
    
    # Read file content
    file_content = await file.read()
    file_size = len(file_content)
    
    # Check file size
    if file_size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE / (1024 * 1024)}MB"
        )
    
    # Generate unique S3 key
    file_extension = file.filename.split('.')[-1] if '.' in file.filename else ''
    s3_key = f"{current_user.id}/{uuid.uuid4()}.{file_extension}"
    
    # Upload to S3
    upload_success = upload_file_to_s3(
        file_content=file_content,
        s3_key=s3_key,
        content_type=file.content_type
    )
    
    if not upload_success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload file to storage"
        )
    
    # Save metadata to database
    db_file = FileModel(
        filename=file.filename,
        filesize=file_size,
        filetype=file.content_type,
        s3_key=s3_key,
        owner_id=current_user.id
    )
    
    db.add(db_file)
    db.commit()
    db.refresh(db_file)
    
    return db_file


@router.get("/", response_model=List[FileListResponse])
async def list_files(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    List all files accessible by the current user (owned and shared).
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        List of files with presigned download URLs
    """
    # Get files owned by user
    owned_files = db.query(FileModel).filter(FileModel.owner_id == current_user.id).all()
    
    # Get files shared to user
    shared_files = db.query(FileModel).join(SharedFile).filter(
        SharedFile.shared_to_user_id == current_user.id
    ).all()
    
    # Combine and deduplicate
    all_files = {}
    for file in owned_files:
        all_files[file.id] = (file, False)  # False = not shared (owned)
    
    for file in shared_files:
        if file.id not in all_files:
            all_files[file.id] = (file, True)  # True = shared
    
    # Generate presigned URLs and format response
    result = []
    for file, is_shared in all_files.values():
        download_url = generate_download_url(file.s3_key, file.filename)
        result.append(FileListResponse(
            id=file.id,
            filename=file.filename,
            filesize=file.filesize,
            filetype=file.filetype,
            owner_id=file.owner_id,
            uploaded_at=file.uploaded_at,
            download_url=download_url,
            is_shared=is_shared
        ))
    
    return result


@router.get("/{file_id}/download")
async def get_download_url(
    file_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a presigned URL for downloading a file.
    Only accessible by owner or users with whom the file is shared.
    
    Args:
        file_id: ID of the file to download
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Presigned download URL
        
    Raises:
        HTTPException: If file not found or user doesn't have access
    """
    # Get file
    file = db.query(FileModel).filter(FileModel.id == file_id).first()
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Check access: owner or shared to user
    has_access = False
    if file.owner_id == current_user.id:
        has_access = True
    else:
        shared = db.query(SharedFile).filter(
            SharedFile.file_id == file_id,
            SharedFile.shared_to_user_id == current_user.id
        ).first()
        if shared:
            has_access = True
    
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this file"
        )
    
    # Generate presigned URL
    download_url = generate_download_url(file.s3_key, file.filename)
    
    return {"download_url": download_url, "filename": file.filename}


@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file(
    file_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a file. Only the owner can delete.
    Deletes both S3 object and database metadata.
    
    Args:
        file_id: ID of the file to delete
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: If file not found or user is not the owner
    """
    # Get file
    file = db.query(FileModel).filter(FileModel.id == file_id).first()
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Check if user is the owner
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the file owner can delete the file"
        )
    
    # Delete from S3
    delete_file_from_s3(file.s3_key)
    
    # Delete from database (cascade will handle shared_files)
    db.delete(file)
    db.commit()
    
    return None


@router.post("/{file_id}/share", response_model=ShareFileResponse, status_code=status.HTTP_200_OK)
async def share_file(
    file_id: int,
    share_request: ShareFileRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Share a file with another user by username.
    Only the owner can share files.
    
    Args:
        file_id: ID of the file to share
        share_request: Request containing username to share with
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Share confirmation message
        
    Raises:
        HTTPException: If file not found, user not owner, or target user not found
    """
    # Get file
    file = db.query(FileModel).filter(FileModel.id == file_id).first()
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Check if user is the owner
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the file owner can share the file"
        )
    
    # Find target user
    target_user = db.query(User).filter(User.username == share_request.username).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if trying to share with self
    if target_user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot share file with yourself"
        )
    
    # Check if already shared
    existing_share = db.query(SharedFile).filter(
        SharedFile.file_id == file_id,
        SharedFile.shared_to_user_id == target_user.id
    ).first()
    
    if existing_share:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File is already shared with this user"
        )
    
    # Create share record
    shared_file = SharedFile(
        file_id=file_id,
        owner_id=current_user.id,
        shared_to_user_id=target_user.id
    )
    
    db.add(shared_file)
    db.commit()
    db.refresh(shared_file)
    
    return ShareFileResponse(
        message="File shared successfully",
        file_id=file_id,
        shared_to_username=target_user.username
    )


@router.delete("/{file_id}/share", status_code=status.HTTP_200_OK)
async def unshare_file(
    file_id: int,
    unshare_request: UnshareFileRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Unshare a file from a user.
    Only the owner can unshare files.
    
    Args:
        file_id: ID of the file to unshare
        unshare_request: Request containing username to unshare from
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Unshare confirmation message
        
    Raises:
        HTTPException: If file not found, user not owner, or share not found
    """
    # Get file
    file = db.query(FileModel).filter(FileModel.id == file_id).first()
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Check if user is the owner
    if file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the file owner can unshare the file"
        )
    
    # Find target user
    target_user = db.query(User).filter(User.username == unshare_request.username).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Find and delete share record
    shared_file = db.query(SharedFile).filter(
        SharedFile.file_id == file_id,
        SharedFile.shared_to_user_id == target_user.id
    ).first()
    
    if not shared_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File is not shared with this user"
        )
    
    db.delete(shared_file)
    db.commit()
    
    return {"message": "File unshared successfully"}

