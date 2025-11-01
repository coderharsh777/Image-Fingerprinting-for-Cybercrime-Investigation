"""
Tamper Detection Module

Detects if an image has been tampered with using:
- Error Level Analysis (ELA)
- Metadata analysis
- Statistical analysis
"""

import os
import logging
from typing import Dict, Optional, Tuple
from PIL import Image
import numpy as np
import cv2

logger = logging.getLogger(__name__)


class TamperDetector:
    """
    Detects image tampering and manipulation.
    
    Uses multiple techniques to identify edited images.
    """
    
    def __init__(self, ela_quality: int = 90, min_confidence: int = 70):
        """
        Initialize the tamper detector.
        
        Args:
            ela_quality: JPEG quality for ELA (default: 90)
            min_confidence: Minimum confidence score for tamper detection (0-100)
        """
        self.ela_quality = ela_quality
        self.min_confidence = min_confidence
        logger.info(f"TamperDetector initialized: ela_quality={ela_quality}, "
                   f"min_confidence={min_confidence}")
    
    def error_level_analysis(self, image_path: str) -> Optional[np.ndarray]:
        """
        Perform Error Level Analysis (ELA) on an image.
        
        ELA highlights areas of different compression levels, which can
        indicate tampering.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            ELA result as numpy array or None if failed
        """
        try:
            # Load original image
            original = Image.open(image_path)
            
            # Convert to RGB if necessary
            if original.mode != 'RGB':
                original = original.convert('RGB')
            
            # Save with specified quality
            temp_path = image_path + '.temp.jpg'
            original.save(temp_path, 'JPEG', quality=self.ela_quality)
            
            # Load compressed version
            compressed = Image.open(temp_path)
            
            # Calculate difference
            original_array = np.array(original).astype(np.float32)
            compressed_array = np.array(compressed).astype(np.float32)
            
            ela_array = np.abs(original_array - compressed_array)
            
            # Enhance for visualization
            ela_array = ela_array * 10  # Amplify differences
            ela_array = np.clip(ela_array, 0, 255).astype(np.uint8)
            
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            logger.debug(f"ELA completed for {image_path}")
            return ela_array
            
        except Exception as e:
            logger.error(f"ELA failed for {image_path}: {e}")
            return None
    
    def analyze_metadata(self, image_path: str) -> Dict[str, any]:
        """
        Analyze image metadata for signs of editing.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary with metadata analysis results
        """
        analysis = {
            'has_exif': False,
            'editing_software': None,
            'modification_date': None,
            'suspicious': False
        }
        
        try:
            img = Image.open(image_path)
            exif = img._getexif()
            
            if exif:
                analysis['has_exif'] = True
                
                # Check for editing software
                software_tags = [0x0131, 0x013B]  # Software, Artist
                for tag in software_tags:
                    if tag in exif:
                        software = str(exif[tag])
                        analysis['editing_software'] = software
                        
                        # Common editing software
                        editing_tools = [
                            'photoshop', 'gimp', 'paint.net', 'lightroom',
                            'pixlr', 'affinity', 'corel'
                        ]
                        
                        if any(tool in software.lower() for tool in editing_tools):
                            analysis['suspicious'] = True
                
                # Check modification date
                if 0x0132 in exif:  # DateTime
                    analysis['modification_date'] = str(exif[0x0132])
            
            logger.debug(f"Metadata analysis completed for {image_path}")
            
        except Exception as e:
            logger.error(f"Metadata analysis failed: {e}")
        
        return analysis
    
    def detect_cloning(self, image_path: str) -> Dict[str, any]:
        """
        Detect clone stamping or copy-paste tampering.
        
        Uses feature matching to find duplicated regions.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary with cloning detection results
        """
        result = {
            'cloning_detected': False,
            'confidence': 0,
            'regions': []
        }
        
        try:
            # Load image
            img = cv2.imread(image_path)
            if img is None:
                return result
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Detect features using ORB
            orb = cv2.ORB_create(nfeatures=1000)
            keypoints, descriptors = orb.detectAndCompute(gray, None)
            
            if descriptors is None or len(descriptors) < 2:
                return result
            
            # Match features to themselves
            bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
            matches = bf.knnMatch(descriptors, descriptors, k=2)
            
            # Find suspicious matches (same features in different locations)
            suspicious_matches = []
            for match_pair in matches:
                if len(match_pair) >= 2:
                    m, n = match_pair[0], match_pair[1]
                    # Skip self-matches
                    if m.queryIdx != m.trainIdx:
                        # Good match but different locations
                        if m.distance < 0.7 * n.distance:
                            kp1 = keypoints[m.queryIdx]
                            kp2 = keypoints[m.trainIdx]
                            
                            # Calculate distance between keypoints
                            dist = np.sqrt(
                                (kp1.pt[0] - kp2.pt[0])**2 + 
                                (kp1.pt[1] - kp2.pt[1])**2
                            )
                            
                            # If features are similar but spatially separated
                            if dist > 50:  # Minimum distance threshold
                                suspicious_matches.append((kp1.pt, kp2.pt, dist))
            
            if len(suspicious_matches) > 10:  # Threshold for detection
                result['cloning_detected'] = True
                result['confidence'] = min(100, len(suspicious_matches) * 2)
                result['regions'] = suspicious_matches[:10]  # Top 10
            
            logger.debug(f"Cloning detection completed: {len(suspicious_matches)} "
                        f"suspicious matches found")
            
        except Exception as e:
            logger.error(f"Cloning detection failed: {e}")
        
        return result
    
    def analyze_noise_pattern(self, image_path: str) -> Dict[str, any]:
        """
        Analyze noise patterns for inconsistencies.
        
        Tampered regions often have different noise characteristics.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary with noise analysis results
        """
        result = {
            'inconsistent_noise': False,
            'confidence': 0
        }
        
        try:
            img = cv2.imread(image_path)
            if img is None:
                return result
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Divide image into blocks
            h, w = gray.shape
            block_size = 64
            noise_levels = []
            
            for i in range(0, h - block_size, block_size):
                for j in range(0, w - block_size, block_size):
                    block = gray[i:i+block_size, j:j+block_size]
                    
                    # Calculate noise level using Laplacian variance
                    laplacian = cv2.Laplacian(block, cv2.CV_64F)
                    noise_level = laplacian.var()
                    noise_levels.append(noise_level)
            
            if noise_levels:
                # Calculate statistics
                mean_noise = np.mean(noise_levels)
                std_noise = np.std(noise_levels)
                
                # High standard deviation indicates inconsistent noise
                if std_noise > mean_noise * 0.5:
                    result['inconsistent_noise'] = True
                    result['confidence'] = min(100, int(std_noise / mean_noise * 100))
            
            logger.debug(f"Noise analysis completed")
            
        except Exception as e:
            logger.error(f"Noise analysis failed: {e}")
        
        return result
    
    def detect_tampering(self, image_path: str) -> Dict[str, any]:
        """
        Comprehensive tamper detection analysis.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary with complete analysis results
        """
        logger.info(f"Starting tamper detection for: {image_path}")
        
        result = {
            'tampered': False,
            'confidence': 0,
            'ela_result': None,
            'metadata_analysis': {},
            'cloning_detection': {},
            'noise_analysis': {},
            'details': []
        }
        
        try:
            # Perform ELA
            ela_result = self.error_level_analysis(image_path)
            if ela_result is not None:
                result['ela_result'] = ela_result
                # High ELA variance suggests tampering
                ela_variance = np.var(ela_result)
                if ela_variance > 1000:
                    result['details'].append("High ELA variance detected")
                    result['confidence'] += 20
            
            # Analyze metadata
            metadata = self.analyze_metadata(image_path)
            result['metadata_analysis'] = metadata
            if metadata['suspicious']:
                result['details'].append(f"Editing software detected: "
                                       f"{metadata['editing_software']}")
                result['confidence'] += 30
            
            # Detect cloning
            cloning = self.detect_cloning(image_path)
            result['cloning_detection'] = cloning
            if cloning['cloning_detected']:
                result['details'].append("Clone stamping detected")
                result['confidence'] += cloning['confidence'] * 0.3
            
            # Analyze noise
            noise = self.analyze_noise_pattern(image_path)
            result['noise_analysis'] = noise
            if noise['inconsistent_noise']:
                result['details'].append("Inconsistent noise pattern detected")
                result['confidence'] += noise['confidence'] * 0.2
            
            # Final determination
            result['confidence'] = min(100, int(result['confidence']))
            result['tampered'] = result['confidence'] >= self.min_confidence
            
            logger.info(f"Tamper detection complete: tampered={result['tampered']}, "
                       f"confidence={result['confidence']}%")
            
        except Exception as e:
            logger.error(f"Tamper detection failed: {e}")
        
        return result
