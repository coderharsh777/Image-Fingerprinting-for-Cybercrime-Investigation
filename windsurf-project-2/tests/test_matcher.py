"""
Unit tests for ImageMatcher module.
"""

import unittest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.matcher import ImageMatcher


class TestImageMatcher(unittest.TestCase):
    """Test cases for ImageMatcher class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.matcher = ImageMatcher(threshold=10)
        
        # Sample hashes for testing
        self.hash1 = {
            'phash': 'ffffffffffffffff',
            'dhash': '0000000000000000',
            'whash': 'aaaaaaaaaaaaaaaa'
        }
        
        self.hash2 = {
            'phash': 'ffffffffffffffff',  # Identical
            'dhash': '0000000000000000',
            'whash': 'aaaaaaaaaaaaaaaa'
        }
        
        self.hash3 = {
            'phash': 'ffffffffffffff00',  # 8 bits different
            'dhash': '0000000000000001',  # 1 bit different
            'whash': 'aaaaaaaaaaaaaaab'   # 1 bit different
        }
        
        self.hash4 = {
            'phash': '0000000000000000',  # Very different
            'dhash': 'ffffffffffffffff',
            'whash': '5555555555555555'
        }
    
    def test_hamming_distance(self):
        """Test Hamming distance calculation."""
        # Identical hashes should have distance 0
        distance = self.matcher.hamming_distance(
            self.hash1['phash'],
            self.hash2['phash']
        )
        self.assertEqual(distance, 0)
        
        # Different hashes should have distance > 0
        distance = self.matcher.hamming_distance(
            self.hash1['phash'],
            self.hash3['phash']
        )
        self.assertGreater(distance, 0)
    
    def test_calculate_similarity_score(self):
        """Test similarity score calculation."""
        # Identical hashes should have score 0
        score = self.matcher.calculate_similarity_score(self.hash1, self.hash2)
        self.assertEqual(score, 0.0)
        
        # Similar hashes should have low score
        score = self.matcher.calculate_similarity_score(self.hash1, self.hash3)
        self.assertGreater(score, 0)
        self.assertLess(score, 20)
        
        # Different hashes should have high score
        score = self.matcher.calculate_similarity_score(self.hash1, self.hash4)
        self.assertGreater(score, 20)
    
    def test_is_match(self):
        """Test match determination."""
        # Identical hashes should match
        self.assertTrue(self.matcher.is_match(self.hash1, self.hash2))
        
        # Similar hashes should match (within threshold)
        self.assertTrue(self.matcher.is_match(self.hash1, self.hash3))
        
        # Very different hashes should not match
        self.assertFalse(self.matcher.is_match(self.hash1, self.hash4))
    
    def test_find_matches(self):
        """Test finding matches in database."""
        database_entries = [
            {'id': 1, **self.hash2, 'filename': 'image1.jpg'},
            {'id': 2, **self.hash3, 'filename': 'image2.jpg'},
            {'id': 3, **self.hash4, 'filename': 'image3.jpg'}
        ]
        
        matches = self.matcher.find_matches(self.hash1, database_entries)
        
        # Should find at least 2 matches (hash2 and hash3)
        self.assertGreaterEqual(len(matches), 2)
        
        # First match should be best (lowest score)
        self.assertEqual(matches[0][1], 0.0)  # hash2, score 0
        
        # Results should be sorted by score
        scores = [match[1] for match in matches]
        self.assertEqual(scores, sorted(scores))
    
    def test_find_best_match(self):
        """Test finding best match."""
        database_entries = [
            {'id': 1, **self.hash2, 'filename': 'image1.jpg'},
            {'id': 2, **self.hash3, 'filename': 'image2.jpg'},
            {'id': 3, **self.hash4, 'filename': 'image3.jpg'}
        ]
        
        best_match = self.matcher.find_best_match(self.hash1, database_entries)
        
        self.assertIsNotNone(best_match)
        self.assertEqual(best_match[0], 1)  # ID of hash2
        self.assertEqual(best_match[1], 0.0)  # Perfect match
    
    def test_calculate_similarity_percentage(self):
        """Test similarity percentage calculation."""
        # Score 0 should be 100% similar
        percentage = self.matcher.calculate_similarity_percentage(0)
        self.assertEqual(percentage, 100.0)
        
        # Score 32 should be 50% similar
        percentage = self.matcher.calculate_similarity_percentage(32)
        self.assertEqual(percentage, 50.0)
        
        # Score 64 should be 0% similar
        percentage = self.matcher.calculate_similarity_percentage(64)
        self.assertEqual(percentage, 0.0)
    
    def test_get_match_quality(self):
        """Test match quality description."""
        self.assertEqual(self.matcher.get_match_quality(2), "Excellent")
        self.assertEqual(self.matcher.get_match_quality(5), "Very Good")
        self.assertEqual(self.matcher.get_match_quality(8), "Good")
        self.assertEqual(self.matcher.get_match_quality(12), "Fair")
        self.assertEqual(self.matcher.get_match_quality(18), "Poor")
        self.assertEqual(self.matcher.get_match_quality(25), "No Match")
    
    def test_threshold_adjustment(self):
        """Test threshold adjustment."""
        # With strict threshold, should find fewer matches
        strict_matcher = ImageMatcher(threshold=5)
        
        database_entries = [
            {'id': 1, **self.hash2, 'filename': 'image1.jpg'},
            {'id': 2, **self.hash3, 'filename': 'image2.jpg'},
            {'id': 3, **self.hash4, 'filename': 'image3.jpg'}
        ]
        
        strict_matches = strict_matcher.find_matches(self.hash1, database_entries)
        lenient_matches = self.matcher.find_matches(self.hash1, database_entries)
        
        # Strict should find fewer or equal matches
        self.assertLessEqual(len(strict_matches), len(lenient_matches))


if __name__ == '__main__':
    unittest.main()
