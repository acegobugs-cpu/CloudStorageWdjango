"""
SQLAlchemy ORM models for database tables.
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, BigInteger
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class User(Base):
    """User model for authentication and authorization."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    owned_files = relationship("File", back_populates="owner", foreign_keys="File.owner_id")
    shared_files = relationship("SharedFile", back_populates="shared_to_user", foreign_keys="SharedFile.shared_to_user_id")


class File(Base):
    """File model for storing file metadata."""
    __tablename__ = "files"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    filesize = Column(BigInteger, nullable=False)  # Use BigInteger for large file sizes
    filetype = Column(String, nullable=False)  # MIME type
    s3_key = Column(String, nullable=False, unique=True)  # S3 object key
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="owned_files", foreign_keys=[owner_id])
    shared_with = relationship("SharedFile", back_populates="file", cascade="all, delete-orphan")


class SharedFile(Base):
    """SharedFile model for tracking file sharing between users."""
    __tablename__ = "shared_files"
    
    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(Integer, ForeignKey("files.id"), nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    shared_to_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    shared_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    file = relationship("File", back_populates="shared_with")
    shared_to_user = relationship("User", back_populates="shared_files", foreign_keys=[shared_to_user_id])

