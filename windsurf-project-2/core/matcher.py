"""
Image Matcher Module

Implements similarity matching using Hamming distance.
Provides efficient search and ranking of similar images.
"""

import logging
from typing import List, Dict, Tuple, Optional
import imagehash

logger = logging.getLogger(__name__)


class ImageMatcher:
    """
    Matches images based on perceptual hash similarity.
    
    Uses Hamming distance to compare hashes and find similar images.
    """
    
    def __init__(self, threshold: int = 10, 
                 algorithm_weights: Optional[Dict[str, float]] = None):
        """
        Initialize the matcher.
        
        Args:
            threshold: Maximum Hamming distance for a match (0-64)
            algorithm_weights: Weights for different hash algorithms
                              (e.g., {'phash': 0.5, 'dhash': 0.3, 'whash': 0.2})
        """
        self.threshold = threshold
        self.algorithm_weights = algorithm_weights or {
            'phash': 0.5,
            'dhash': 0.3,
            'whash': 0.2
        }
        
        # Normalize weights
        total_weight = sum(self.algorithm_weights.values())
        self.algorithm_weights = {
            k: v / total_weight 
            for k, v in self.algorithm_weights.items()
        }
        
        logger.info(f"ImageMatcher initialized: threshold={threshold}, "
                   f"weights={self.algorithm_weights}")
    
    def hamming_distance(self, hash1: str, hash2: str) -> int:
        """
        Calculate Hamming distance between two hashes.
        
        Args:
            hash1: First hash string
            hash2: Second hash string
            
        Returns:
            Hamming distance (number of differing bits)
        """
        try:
            h1 = imagehash.hex_to_hash(hash1)
            h2 = imagehash.hex_to_hash(hash2)
            return h1 - h2
        except Exception as e:
            logger.error(f"Failed to calculate Hamming distance: {e}")
            return 999
    
    def calculate_similarity_score(self, query_hashes: Dict[str, str],
                                   target_hashes: Dict[str, str]) -> float:
        """
        Calculate weighted similarity score using multiple hash algorithms.
        
        Args:
            query_hashes: Dictionary of query image hashes
            target_hashes: Dictionary of target image hashes
            
        Returns:
            Weighted similarity score (lower is more similar)
        """
        total_score = 0.0
        
        for algo, weight in self.algorithm_weights.items():
            if algo in query_hashes and algo in target_hashes:
                distance = self.hamming_distance(
                    query_hashes[algo],
                    target_hashes[algo]
                )
                total_score += distance * weight
        
        return total_score
    
    def is_match(self, query_hashes: Dict[str, str],
                 target_hashes: Dict[str, str]) -> bool:
        """
        Determine if two images match based on threshold.
        
        Args:
            query_hashes: Dictionary of query image hashes
            target_hashes: Dictionary of target image hashes
            
        Returns:
            True if images match, False otherwise
        """
        score = self.calculate_similarity_score(query_hashes, target_hashes)
        return score <= self.threshold
    
    def find_matches(self, query_hashes: Dict[str, str],
                    database_entries: List[Dict],
                    return_all: bool = False) -> List[Tuple[int, float, Dict]]:
        """
        Find matching images in database.
        
        Args:
            query_hashes: Dictionary of query image hashes
            database_entries: List of database entries with hashes
            return_all: If True, return all results; if False, only matches
            
        Returns:
            List of tuples (entry_id, similarity_score, entry_data)
            sorted by similarity score (lower is more similar)
        """
        results = []
        
        logger.info(f"Searching {len(database_entries)} database entries")
        
        for entry in database_entries:
            try:
                entry_id = entry.get('id')
                entry_hashes = {
                    'phash': entry.get('phash', ''),
                    'dhash': entry.get('dhash', ''),
                    'whash': entry.get('whash', ''),
                    'ahash': entry.get('ahash', '')
                }
                
                # Calculate similarity score
                score = self.calculate_similarity_score(query_hashes, entry_hashes)
                
                # Add to results if it's a match or return_all is True
                if return_all or score <= self.threshold:
                    results.append((entry_id, score, entry))
                    
            except Exception as e:
                logger.error(f"Error processing entry {entry.get('id')}: {e}")
                continue
        
        # Sort by similarity score (ascending)
        results.sort(key=lambda x: x[1])
        
        match_count = sum(1 for _, score, _ in results if score <= self.threshold)
        logger.info(f"Found {match_count} matches out of {len(results)} results")
        
        return results
    
    def find_best_match(self, query_hashes: Dict[str, str],
                       database_entries: List[Dict]) -> Optional[Tuple[int, float, Dict]]:
        """
        Find the best matching image in database.
        
        Args:
            query_hashes: Dictionary of query image hashes
            database_entries: List of database entries with hashes
            
        Returns:
            Tuple (entry_id, similarity_score, entry_data) or None if no match
        """
        matches = self.find_matches(query_hashes, database_entries, return_all=False)
        
        if matches:
            best_match = matches[0]
            logger.info(f"Best match: ID={best_match[0]}, score={best_match[1]:.2f}")
            return best_match
        
        logger.info("No matches found")
        return None
    
    def find_duplicates(self, database_entries: List[Dict],
                       strict: bool = True) -> List[List[Dict]]:
        """
        Find duplicate images in database.
        
        Args:
            database_entries: List of database entries with hashes
            strict: If True, use strict threshold (5); if False, use normal threshold
            
        Returns:
            List of duplicate groups (each group is a list of entries)
        """
        logger.info(f"Finding duplicates in {len(database_entries)} entries")
        
        threshold = 5 if strict else self.threshold
        duplicate_groups = []
        processed_ids = set()
        
        for i, entry1 in enumerate(database_entries):
            if entry1['id'] in processed_ids:
                continue
            
            group = [entry1]
            processed_ids.add(entry1['id'])
            
            entry1_hashes = {
                'phash': entry1.get('phash', ''),
                'dhash': entry1.get('dhash', ''),
                'whash': entry1.get('whash', ''),
                'ahash': entry1.get('ahash', '')
            }
            
            for entry2 in database_entries[i+1:]:
                if entry2['id'] in processed_ids:
                    continue
                
                entry2_hashes = {
                    'phash': entry2.get('phash', ''),
                    'dhash': entry2.get('dhash', ''),
                    'whash': entry2.get('whash', ''),
                    'ahash': entry2.get('ahash', '')
                }
                
                score = self.calculate_similarity_score(entry1_hashes, entry2_hashes)
                
                if score <= threshold:
                    group.append(entry2)
                    processed_ids.add(entry2['id'])
            
            if len(group) > 1:
                duplicate_groups.append(group)
        
        logger.info(f"Found {len(duplicate_groups)} duplicate groups")
        return duplicate_groups
    
    def calculate_similarity_percentage(self, score: float, 
                                       max_distance: int = 64) -> float:
        """
        Convert similarity score to percentage.
        
        Args:
            score: Similarity score (Hamming distance)
            max_distance: Maximum possible Hamming distance
            
        Returns:
            Similarity percentage (0-100, higher is more similar)
        """
        percentage = max(0, 100 * (1 - score / max_distance))
        return round(percentage, 2)
    
    def get_match_quality(self, score: float) -> str:
        """
        Get qualitative description of match quality.
        
        Args:
            score: Similarity score
            
        Returns:
            String describing match quality
        """
        if score <= 3:
            return "Excellent"
        elif score <= 7:
            return "Very Good"
        elif score <= 10:
            return "Good"
        elif score <= 15:
            return "Fair"
        elif score <= 20:
            return "Poor"
        else:
            return "No Match"
