"""
Image Hasher Module

Implements perceptual hashing algorithms for image fingerprinting:
- pHash (Perceptual Hash): Robust against minor modifications
- dHash (Difference Hash): Fast duplicate detection
- wHash (Wavelet Hash): Good for scaled images

Uses the imagehash library for hash computation.
"""

import os
import logging
from typing import Dict, Optional, List, Tuple
from PIL import Image
import imagehash
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

from .preprocessor import ImagePreprocessor

logger = logging.getLogger(__name__)


class ImageHasher:
    """
    Generates perceptual hashes for images.
    
    This class provides methods to compute multiple types of perceptual
    hashes for robust image fingerprinting.
    """
    
    def __init__(self, hash_size: int = 8, preprocessor: Optional[ImagePreprocessor] = None):
        """
        Initialize the hasher.
        
        Args:
            hash_size: Size of the hash (default: 8, resulting in 64-bit hash)
            preprocessor: ImagePreprocessor instance (creates new if None)
        """
        self.hash_size = hash_size
        self.preprocessor = preprocessor or ImagePreprocessor()
        logger.info(f"ImageHasher initialized with hash_size={hash_size}")
    
    def compute_phash(self, img: Image.Image) -> str:
        """
        Compute perceptual hash (pHash).
        
        pHash is robust against minor modifications like compression,
        scaling, and slight color adjustments.
        
        Args:
            img: PIL Image object
            
        Returns:
            Hexadecimal string representation of the hash
        """
        try:
            hash_obj = imagehash.phash(img, hash_size=self.hash_size)
            return str(hash_obj)
        except Exception as e:
            logger.error(f"Failed to compute pHash: {e}")
            return ""
    
    def compute_dhash(self, img: Image.Image) -> str:
        """
        Compute difference hash (dHash).
        
        dHash is fast and efficient for detecting exact duplicates
        and near-duplicates.
        
        Args:
            img: PIL Image object
            
        Returns:
            Hexadecimal string representation of the hash
        """
        try:
            hash_obj = imagehash.dhash(img, hash_size=self.hash_size)
            return str(hash_obj)
        except Exception as e:
            logger.error(f"Failed to compute dHash: {e}")
            return ""
    
    def compute_whash(self, img: Image.Image) -> str:
        """
        Compute wavelet hash (wHash).
        
        wHash is excellent for detecting scaled or resized images.
        
        Args:
            img: PIL Image object
            
        Returns:
            Hexadecimal string representation of the hash
        """
        try:
            hash_obj = imagehash.whash(img, hash_size=self.hash_size)
            return str(hash_obj)
        except Exception as e:
            logger.error(f"Failed to compute wHash: {e}")
            return ""
    
    def compute_average_hash(self, img: Image.Image) -> str:
        """
        Compute average hash (aHash).
        
        aHash is simple and fast, good for basic duplicate detection.
        
        Args:
            img: PIL Image object
            
        Returns:
            Hexadecimal string representation of the hash
        """
        try:
            hash_obj = imagehash.average_hash(img, hash_size=self.hash_size)
            return str(hash_obj)
        except Exception as e:
            logger.error(f"Failed to compute aHash: {e}")
            return ""
    
    def compute_all_hashes(self, img: Image.Image) -> Dict[str, str]:
        """
        Compute all hash types for an image.
        
        Args:
            img: PIL Image object
            
        Returns:
            Dictionary with hash types as keys and hash strings as values
        """
        hashes = {
            'phash': self.compute_phash(img),
            'dhash': self.compute_dhash(img),
            'whash': self.compute_whash(img),
            'ahash': self.compute_average_hash(img)
        }
        
        logger.debug(f"Computed all hashes: {list(hashes.keys())}")
        return hashes
    
    def compute_hashes(self, filepath: str) -> Optional[Dict[str, str]]:
        """
        Compute hashes for an image file.
        
        Args:
            filepath: Path to the image file
            
        Returns:
            Dictionary of hashes or None if failed
        """
        try:
            # Preprocess image
            img = self.preprocessor.preprocess(filepath)
            if img is None:
                logger.error(f"Failed to preprocess image: {filepath}")
                return None
            
            # Compute all hashes
            hashes = self.compute_all_hashes(img)
            
            # Validate hashes
            if not all(hashes.values()):
                logger.warning(f"Some hashes failed for: {filepath}")
                return None
            
            logger.info(f"Successfully computed hashes for: {filepath}")
            return hashes
            
        except Exception as e:
            logger.error(f"Failed to compute hashes for {filepath}: {e}")
            return None
    
    def compute_hashes_with_metadata(self, filepath: str) -> Optional[Dict]:
        """
        Compute hashes and extract metadata for an image.
        
        Args:
            filepath: Path to the image file
            
        Returns:
            Dictionary containing hashes and metadata or None if failed
        """
        try:
            # Compute hashes
            hashes = self.compute_hashes(filepath)
            if hashes is None:
                return None
            
            # Get metadata
            metadata = self.preprocessor.get_image_metadata(filepath)
            
            # Combine hashes and metadata
            result = {
                'hashes': hashes,
                'metadata': metadata
            }
            
            logger.info(f"Computed hashes with metadata for: {filepath}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to compute hashes with metadata: {e}")
            return None
    
    def batch_process(self, filepaths: List[str], 
                     max_workers: int = 4,
                     show_progress: bool = True) -> List[Tuple[str, Optional[Dict]]]:
        """
        Process multiple images in parallel.
        
        Args:
            filepaths: List of image file paths
            max_workers: Number of parallel workers
            show_progress: Whether to show progress bar
            
        Returns:
            List of tuples (filepath, result_dict)
        """
        results = []
        
        logger.info(f"Starting batch processing of {len(filepaths)} images "
                   f"with {max_workers} workers")
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_filepath = {
                executor.submit(self.compute_hashes_with_metadata, fp): fp
                for fp in filepaths
            }
            
            # Process results with progress bar
            if show_progress:
                pbar = tqdm(total=len(filepaths), desc="Processing images")
            
            for future in as_completed(future_to_filepath):
                filepath = future_to_filepath[future]
                try:
                    result = future.result()
                    results.append((filepath, result))
                    
                    if result is None:
                        logger.warning(f"Failed to process: {filepath}")
                    
                except Exception as e:
                    logger.error(f"Exception processing {filepath}: {e}")
                    results.append((filepath, None))
                
                if show_progress:
                    pbar.update(1)
            
            if show_progress:
                pbar.close()
        
        success_count = sum(1 for _, result in results if result is not None)
        logger.info(f"Batch processing complete: {success_count}/{len(filepaths)} "
                   f"images processed successfully")
        
        return results
    
    def scan_folder(self, folder_path: str, 
                   recursive: bool = True,
                   max_workers: int = 4,
                   show_progress: bool = True) -> List[Tuple[str, Optional[Dict]]]:
        """
        Scan a folder and process all images.
        
        Args:
            folder_path: Path to the folder
            recursive: Whether to scan subfolders
            max_workers: Number of parallel workers
            show_progress: Whether to show progress bar
            
        Returns:
            List of tuples (filepath, result_dict)
        """
        logger.info(f"Scanning folder: {folder_path} (recursive={recursive})")
        
        # Collect all image files
        image_files = []
        
        if recursive:
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    filepath = os.path.join(root, file)
                    if self.preprocessor.is_supported_format(filepath):
                        image_files.append(filepath)
        else:
            for file in os.listdir(folder_path):
                filepath = os.path.join(folder_path, file)
                if os.path.isfile(filepath) and \
                   self.preprocessor.is_supported_format(filepath):
                    image_files.append(filepath)
        
        logger.info(f"Found {len(image_files)} image files")
        
        if not image_files:
            logger.warning("No image files found")
            return []
        
        # Process all images
        return self.batch_process(image_files, max_workers, show_progress)
    
    @staticmethod
    def hamming_distance(hash1: str, hash2: str) -> int:
        """
        Calculate Hamming distance between two hashes.
        
        Args:
            hash1: First hash string
            hash2: Second hash string
            
        Returns:
            Hamming distance (number of differing bits)
        """
        try:
            # Convert hex strings to imagehash objects
            h1 = imagehash.hex_to_hash(hash1)
            h2 = imagehash.hex_to_hash(hash2)
            
            # Calculate Hamming distance
            distance = h1 - h2
            return distance
            
        except Exception as e:
            logger.error(f"Failed to calculate Hamming distance: {e}")
            return 999  # Return large number to indicate error
