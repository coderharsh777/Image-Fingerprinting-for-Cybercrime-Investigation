"""
Database module for image fingerprinting.

This module handles all database operations including:
- Database initialization and connection
- CRUD operations for fingerprints
- Search and query operations
- Database maintenance
"""

from .database import Database
from .models import Base, Fingerprint, AuditLog

__all__ = ['Database', 'Base', 'Fingerprint', 'AuditLog']
