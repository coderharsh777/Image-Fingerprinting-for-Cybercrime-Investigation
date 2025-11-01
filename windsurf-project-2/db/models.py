"""
Database Models

Defines SQLAlchemy models for the database schema.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Fingerprint(Base):
    """
    Model for storing image fingerprints.
    
    Stores perceptual hashes and metadata for each image.
    """
    __tablename__ = 'fingerprints'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # File information
    filename = Column(String(255), nullable=False)
    filepath = Column(String(512), nullable=False, unique=True)
    file_size = Column(Integer)  # in bytes
    
    # Image properties
    width = Column(Integer)
    height = Column(Integer)
    format = Column(String(50))
    mode = Column(String(50))
    
    # Perceptual hashes
    phash = Column(String(64), nullable=False, index=True)
    dhash = Column(String(64), nullable=False, index=True)
    whash = Column(String(64), nullable=False, index=True)
    ahash = Column(String(64), index=True)
    
    # Metadata
    exif_data = Column(Text)  # JSON string of EXIF data
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # User information
    added_by = Column(String(100))
    
    # Additional fields
    notes = Column(Text)
    tags = Column(String(255))  # Comma-separated tags
    
    def __repr__(self):
        return f"<Fingerprint(id={self.id}, filename='{self.filename}')>"
    
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'filename': self.filename,
            'filepath': self.filepath,
            'file_size': self.file_size,
            'width': self.width,
            'height': self.height,
            'format': self.format,
            'mode': self.mode,
            'phash': self.phash,
            'dhash': self.dhash,
            'whash': self.whash,
            'ahash': self.ahash,
            'exif_data': self.exif_data,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'added_by': self.added_by,
            'notes': self.notes,
            'tags': self.tags
        }


class AuditLog(Base):
    """
    Model for audit trail logging.
    
    Records all operations for forensic chain-of-custody.
    """
    __tablename__ = 'audit_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Audit information
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    user = Column(String(100))
    action = Column(String(50), nullable=False)  # ADD, DELETE, SEARCH, EXPORT, etc.
    
    # Details
    target_type = Column(String(50))  # FINGERPRINT, DATABASE, SYSTEM
    target_id = Column(Integer)
    details = Column(Text)  # JSON string with additional details
    
    # Result
    success = Column(Boolean, default=True)
    error_message = Column(Text)
    
    # Session information
    session_id = Column(String(100))
    ip_address = Column(String(50))
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, action='{self.action}', timestamp='{self.timestamp}')>"
    
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'user': self.user,
            'action': self.action,
            'target_type': self.target_type,
            'target_id': self.target_id,
            'details': self.details,
            'success': self.success,
            'error_message': self.error_message,
            'session_id': self.session_id,
            'ip_address': self.ip_address
        }
