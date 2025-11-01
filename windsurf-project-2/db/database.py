"""
Database Operations Module

Handles all database interactions using SQLAlchemy.
"""

import os
import json
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from sqlalchemy import create_engine, func, or_
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from .models import Base, Fingerprint, AuditLog

logger = logging.getLogger(__name__)


class Database:
    """
    Database manager for image fingerprints.
    
    Provides methods for CRUD operations, search, and maintenance.
    """
    
    def __init__(self, db_path: str = 'data/fingerprints.db'):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Create engine
        self.engine = create_engine(
            f'sqlite:///{db_path}',
            connect_args={'check_same_thread': False},
            poolclass=StaticPool
        )
        
        # Create tables
        Base.metadata.create_all(self.engine)
        
        # Create session factory
        self.Session = sessionmaker(bind=self.engine)
        
        logger.info(f"Database initialized: {db_path}")
    
    def get_session(self) -> Session:
        """Get a new database session."""
        return self.Session()
    
    def add_fingerprint(self, filename: str, filepath: str,
                       phash: str, dhash: str, whash: str,
                       ahash: str = '', metadata: Optional[Dict] = None,
                       added_by: str = 'system') -> Optional[int]:
        """
        Add a new fingerprint to the database.
        
        Args:
            filename: Name of the image file
            filepath: Full path to the image file
            phash: Perceptual hash
            dhash: Difference hash
            whash: Wavelet hash
            ahash: Average hash
            metadata: Additional metadata dictionary
            added_by: Username who added the fingerprint
            
        Returns:
            ID of the new fingerprint or None if failed
        """
        session = self.get_session()
        
        try:
            # Check if filepath already exists
            existing = session.query(Fingerprint).filter_by(filepath=filepath).first()
            if existing:
                logger.warning(f"Fingerprint already exists for: {filepath}")
                session.close()
                return existing.id
            
            # Create fingerprint record
            fingerprint = Fingerprint(
                filename=filename,
                filepath=filepath,
                phash=phash,
                dhash=dhash,
                whash=whash,
                ahash=ahash,
                added_by=added_by
            )
            
            # Add metadata if provided
            if metadata:
                fingerprint.file_size = metadata.get('file_size', 0)
                fingerprint.width = metadata.get('width', 0)
                fingerprint.height = metadata.get('height', 0)
                fingerprint.format = metadata.get('format', '')
                fingerprint.mode = metadata.get('mode', '')
                
                # Store EXIF data as JSON
                if 'exif' in metadata:
                    fingerprint.exif_data = json.dumps(metadata['exif'])
            
            session.add(fingerprint)
            session.commit()
            
            fingerprint_id = fingerprint.id
            
            # Log the action
            self.log_action(
                action='ADD',
                target_type='FINGERPRINT',
                target_id=fingerprint_id,
                user=added_by,
                details=f"Added fingerprint for {filename}"
            )
            
            logger.info(f"Fingerprint added: ID={fingerprint_id}, file={filename}")
            session.close()
            return fingerprint_id
            
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to add fingerprint: {e}")
            session.close()
            return None
    
    def get_fingerprint(self, fingerprint_id: int) -> Optional[Dict]:
        """
        Get a fingerprint by ID.
        
        Args:
            fingerprint_id: ID of the fingerprint
            
        Returns:
            Dictionary with fingerprint data or None if not found
        """
        session = self.get_session()
        
        try:
            fingerprint = session.query(Fingerprint).filter_by(id=fingerprint_id).first()
            
            if fingerprint:
                result = fingerprint.to_dict()
                session.close()
                return result
            
            session.close()
            return None
            
        except Exception as e:
            logger.error(f"Failed to get fingerprint: {e}")
            session.close()
            return None
    
    def get_all_fingerprints(self, limit: Optional[int] = None,
                            offset: int = 0) -> List[Dict]:
        """
        Get all fingerprints from database.
        
        Args:
            limit: Maximum number of results
            offset: Number of results to skip
            
        Returns:
            List of fingerprint dictionaries
        """
        session = self.get_session()
        
        try:
            query = session.query(Fingerprint).order_by(Fingerprint.created_at.desc())
            
            if limit:
                query = query.limit(limit).offset(offset)
            
            fingerprints = query.all()
            results = [fp.to_dict() for fp in fingerprints]
            
            session.close()
            return results
            
        except Exception as e:
            logger.error(f"Failed to get fingerprints: {e}")
            session.close()
            return []
    
    def search_by_filename(self, filename: str) -> List[Dict]:
        """
        Search fingerprints by filename.
        
        Args:
            filename: Filename to search for (supports partial match)
            
        Returns:
            List of matching fingerprint dictionaries
        """
        session = self.get_session()
        
        try:
            fingerprints = session.query(Fingerprint).filter(
                Fingerprint.filename.like(f'%{filename}%')
            ).all()
            
            results = [fp.to_dict() for fp in fingerprints]
            session.close()
            return results
            
        except Exception as e:
            logger.error(f"Failed to search by filename: {e}")
            session.close()
            return []
    
    def delete_fingerprint(self, fingerprint_id: int, user: str = 'system') -> bool:
        """
        Delete a fingerprint from database.
        
        Args:
            fingerprint_id: ID of the fingerprint to delete
            user: Username performing the deletion
            
        Returns:
            True if successful, False otherwise
        """
        session = self.get_session()
        
        try:
            fingerprint = session.query(Fingerprint).filter_by(id=fingerprint_id).first()
            
            if fingerprint:
                filename = fingerprint.filename
                session.delete(fingerprint)
                session.commit()
                
                # Log the action
                self.log_action(
                    action='DELETE',
                    target_type='FINGERPRINT',
                    target_id=fingerprint_id,
                    user=user,
                    details=f"Deleted fingerprint for {filename}"
                )
                
                logger.info(f"Fingerprint deleted: ID={fingerprint_id}")
                session.close()
                return True
            
            session.close()
            return False
            
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to delete fingerprint: {e}")
            session.close()
            return False
    
    def update_fingerprint(self, fingerprint_id: int, **kwargs) -> bool:
        """
        Update a fingerprint record.
        
        Args:
            fingerprint_id: ID of the fingerprint
            **kwargs: Fields to update
            
        Returns:
            True if successful, False otherwise
        """
        session = self.get_session()
        
        try:
            fingerprint = session.query(Fingerprint).filter_by(id=fingerprint_id).first()
            
            if fingerprint:
                for key, value in kwargs.items():
                    if hasattr(fingerprint, key):
                        setattr(fingerprint, key, value)
                
                session.commit()
                logger.info(f"Fingerprint updated: ID={fingerprint_id}")
                session.close()
                return True
            
            session.close()
            return False
            
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to update fingerprint: {e}")
            session.close()
            return False
    
    def get_statistics(self) -> Dict:
        """
        Get database statistics.
        
        Returns:
            Dictionary with statistics
        """
        session = self.get_session()
        
        try:
            total_fingerprints = session.query(func.count(Fingerprint.id)).scalar()
            total_size = session.query(func.sum(Fingerprint.file_size)).scalar() or 0
            
            # Get database file size
            db_size = 0
            if os.path.exists(self.db_path):
                db_size = os.path.getsize(self.db_path)
            
            stats = {
                'total_fingerprints': total_fingerprints,
                'total_image_size_bytes': total_size,
                'total_image_size_mb': round(total_size / (1024 * 1024), 2),
                'database_size_bytes': db_size,
                'database_size_mb': round(db_size / (1024 * 1024), 2)
            }
            
            session.close()
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get statistics: {e}")
            session.close()
            return {}
    
    def log_action(self, action: str, target_type: str = '',
                  target_id: Optional[int] = None, user: str = 'system',
                  details: str = '', success: bool = True,
                  error_message: str = '') -> None:
        """
        Log an action to the audit trail.
        
        Args:
            action: Action performed (ADD, DELETE, SEARCH, etc.)
            target_type: Type of target (FINGERPRINT, DATABASE, etc.)
            target_id: ID of the target
            user: Username performing the action
            details: Additional details
            success: Whether the action succeeded
            error_message: Error message if failed
        """
        session = self.get_session()
        
        try:
            log_entry = AuditLog(
                action=action,
                target_type=target_type,
                target_id=target_id,
                user=user,
                details=details,
                success=success,
                error_message=error_message
            )
            
            session.add(log_entry)
            session.commit()
            session.close()
            
        except Exception as e:
            logger.error(f"Failed to log action: {e}")
            session.close()
    
    def get_audit_logs(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """
        Get audit log entries.
        
        Args:
            limit: Maximum number of entries
            offset: Number of entries to skip
            
        Returns:
            List of audit log dictionaries
        """
        session = self.get_session()
        
        try:
            logs = session.query(AuditLog).order_by(
                AuditLog.timestamp.desc()
            ).limit(limit).offset(offset).all()
            
            results = [log.to_dict() for log in logs]
            session.close()
            return results
            
        except Exception as e:
            logger.error(f"Failed to get audit logs: {e}")
            session.close()
            return []
    
    def vacuum(self) -> bool:
        """
        Optimize database (VACUUM).
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.engine.execute('VACUUM')
            logger.info("Database vacuumed successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to vacuum database: {e}")
            return False
    
    def backup(self, backup_path: str) -> bool:
        """
        Create a backup of the database.
        
        Args:
            backup_path: Path for the backup file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            logger.info(f"Database backed up to: {backup_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to backup database: {e}")
            return False
