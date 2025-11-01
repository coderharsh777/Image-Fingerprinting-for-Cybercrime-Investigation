"""
Core module for image fingerprinting.

This module contains the core functionality for:
- Image hashing (perceptual hashing)
- Image preprocessing
- Similarity matching
- Tamper detection
"""

from .hasher import ImageHasher
from .matcher import ImageMatcher
from .preprocessor import ImagePreprocessor
from .tamper_detector import TamperDetector

__all__ = [
    'ImageHasher',
    'ImageMatcher',
    'ImagePreprocessor',
    'TamperDetector'
]
