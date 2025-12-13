"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional


# User Schemas
class UserBase(BaseModel):
    """Base user schema."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr


class UserCreate(UserBase):
    """Schema for user registration."""
    password: str = Field(..., min_length=8)


class UserResponse(UserBase):
    """Schema for user response."""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Auth Schemas
class Token(BaseModel):
    """Schema for JWT token response."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema for token data."""
    username: Optional[str] = None


# File Schemas
class FileBase(BaseModel):
    """Base file schema."""
    filename: str
    filesize: int
    filetype: str


class FileCreate(FileBase):
    """Schema for file creation."""
    s3_key: str
    owner_id: int


class FileResponse(FileBase):
    """Schema for file response."""
    id: int
    owner_id: int
    uploaded_at: datetime
    
    class Config:
        from_attributes = True


class FileListResponse(FileResponse):
    """Schema for file list response with presigned URL."""
    download_url: str
    is_shared: bool = False  # True if file is shared to user, False if owned


# Share Schemas
class ShareFileRequest(BaseModel):
    """Schema for sharing a file."""
    username: str = Field(..., min_length=3, max_length=50)


class ShareFileResponse(BaseModel):
    """Schema for share file response."""
    message: str
    file_id: int
    shared_to_username: str


class UnshareFileRequest(BaseModel):
    """Schema for unsharing a file."""
    username: str = Field(..., min_length=3, max_length=50)

