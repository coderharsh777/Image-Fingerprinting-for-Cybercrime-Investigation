"""
Image Preprocessor Module

Handles image preprocessing operations including:
- Loading images from various formats
- Resizing and normalization
- Grayscale conversion
- EXIF data extraction
- Error handling for corrupted images
"""

import os
from typing import Optional, Tuple, Dict, Any
from PIL import Image, ExifTags
import numpy as np
import logging

logger = logging.getLogger(__name__)


class ImagePreprocessor:
    """
    Preprocesses images for consistent hashing.
    
    This class handles all image preprocessing operations to ensure
    consistent hash generation across different image formats and sizes.
    """
    
    SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}
    
    def __init__(self, target_size: Tuple[int, int] = (512, 512), 
                 convert_grayscale: bool = True):
        """
        Initialize the preprocessor.
        
        Args:
            target_size: Target size for resizing (width, height)
            convert_grayscale: Whether to convert images to grayscale
        """
        self.target_size = target_size
        self.convert_grayscale = convert_grayscale
        logger.info(f"ImagePreprocessor initialized: size={target_size}, "
                   f"grayscale={convert_grayscale}")
    
    def is_supported_format(self, filepath: str) -> bool:
        """
        Check if the file format is supported.
        
        Args:
            filepath: Path to the image file
            
        Returns:
            True if format is supported, False otherwise
        """
        ext = os.path.splitext(filepath)[1].lower()
        return ext in self.SUPPORTED_FORMATS
    
    def load_image(self, filepath: str) -> Optional[Image.Image]:
        """
        Load an image from file with error handling.
        
        Args:
            filepath: Path to the image file
            
        Returns:
            PIL Image object or None if loading failed
        """
        try:
            if not os.path.exists(filepath):
                logger.error(f"File not found: {filepath}")
                return None
            
            if not self.is_supported_format(filepath):
                logger.error(f"Unsupported format: {filepath}")
                return None
            
            # Open image
            img = Image.open(filepath)
            
            # Convert to RGB if necessary (handles RGBA, P, etc.)
            if img.mode not in ('RGB', 'L'):
                img = img.convert('RGB')
                logger.debug(f"Converted image mode to RGB: {filepath}")
            
            logger.debug(f"Image loaded successfully: {filepath} "
                        f"(size: {img.size}, mode: {img.mode})")
            return img
            
        except Exception as e:
            logger.error(f"Failed to load image {filepath}: {e}")
            return None
    
    def resize_image(self, img: Image.Image) -> Image.Image:
        """
        Resize image to target size.
        
        Args:
            img: PIL Image object
            
        Returns:
            Resized PIL Image object
        """
        try:
            if img.size != self.target_size:
                # Use LANCZOS for high-quality downsampling
                img = img.resize(self.target_size, Image.Resampling.LANCZOS)
                logger.debug(f"Image resized to {self.target_size}")
            return img
        except Exception as e:
            logger.error(f"Failed to resize image: {e}")
            return img
    
    def convert_to_grayscale(self, img: Image.Image) -> Image.Image:
        """
        Convert image to grayscale.
        
        Args:
            img: PIL Image object
            
        Returns:
            Grayscale PIL Image object
        """
        try:
            if img.mode != 'L':
                img = img.convert('L')
                logger.debug("Image converted to grayscale")
            return img
        except Exception as e:
            logger.error(f"Failed to convert to grayscale: {e}")
            return img
    
    def extract_exif(self, filepath: str) -> Dict[str, Any]:
        """
        Extract EXIF metadata from image.
        
        Args:
            filepath: Path to the image file
            
        Returns:
            Dictionary of EXIF data
        """
        exif_data = {}
        
        try:
            img = Image.open(filepath)
            exif = img._getexif()
            
            if exif:
                for tag_id, value in exif.items():
                    tag = ExifTags.TAGS.get(tag_id, tag_id)
                    exif_data[tag] = str(value)
                
                logger.debug(f"Extracted {len(exif_data)} EXIF tags")
            else:
                logger.debug("No EXIF data found")
                
        except Exception as e:
            logger.warning(f"Failed to extract EXIF data: {e}")
        
        return exif_data
    
    def get_image_metadata(self, filepath: str) -> Dict[str, Any]:
        """
        Get comprehensive image metadata.
        
        Args:
            filepath: Path to the image file
            
        Returns:
            Dictionary containing image metadata
        """
        metadata = {
            'filename': os.path.basename(filepath),
            'filepath': os.path.abspath(filepath),
            'file_size': 0,
            'format': None,
            'width': 0,
            'height': 0,
            'mode': None,
            'exif': {}
        }
        
        try:
            # File information
            if os.path.exists(filepath):
                metadata['file_size'] = os.path.getsize(filepath)
            
            # Image information
            img = Image.open(filepath)
            metadata['format'] = img.format
            metadata['width'], metadata['height'] = img.size
            metadata['mode'] = img.mode
            
            # EXIF data
            metadata['exif'] = self.extract_exif(filepath)
            
            logger.debug(f"Metadata extracted for {filepath}")
            
        except Exception as e:
            logger.error(f"Failed to extract metadata: {e}")
        
        return metadata
    
    def preprocess(self, filepath: str) -> Optional[Image.Image]:
        """
        Complete preprocessing pipeline.
        
        Args:
            filepath: Path to the image file
            
        Returns:
            Preprocessed PIL Image object or None if failed
        """
        try:
            # Load image
            img = self.load_image(filepath)
            if img is None:
                return None
            
            # Resize
            img = self.resize_image(img)
            
            # Convert to grayscale if required
            if self.convert_grayscale:
                img = self.convert_to_grayscale(img)
            
            logger.info(f"Image preprocessed successfully: {filepath}")
            return img
            
        except Exception as e:
            logger.error(f"Preprocessing failed for {filepath}: {e}")
            return None
    
    def preprocess_array(self, img: Image.Image) -> Optional[np.ndarray]:
        """
        Preprocess image and return as numpy array.
        
        Args:
            img: PIL Image object
            
        Returns:
            Numpy array or None if failed
        """
        try:
            # Resize
            img = self.resize_image(img)
            
            # Convert to grayscale if required
            if self.convert_grayscale:
                img = self.convert_to_grayscale(img)
            
            # Convert to numpy array
            arr = np.array(img)
            
            logger.debug(f"Image converted to array: shape={arr.shape}")
            return arr
            
        except Exception as e:
            logger.error(f"Failed to convert to array: {e}")
            return None
