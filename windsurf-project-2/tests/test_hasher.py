"""
Unit tests for ImageHasher module.
"""

import unittest
import os
import sys
from PIL import Image
import tempfile

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.hasher import ImageHasher
from core.preprocessor import ImagePreprocessor


class TestImageHasher(unittest.TestCase):
    """Test cases for ImageHasher class."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        cls.hasher = ImageHasher()
        cls.temp_dir = tempfile.mkdtemp()
        
        # Create test images
        cls.test_image1 = os.path.join(cls.temp_dir, 'test1.jpg')
        cls.test_image2 = os.path.join(cls.temp_dir, 'test2.jpg')
        cls.test_image3 = os.path.join(cls.temp_dir, 'test3.jpg')
        
        # Create identical images
        img1 = Image.new('RGB', (100, 100), color='red')
        img1.save(cls.test_image1)
        img1.save(cls.test_image2)
        
        # Create different image
        img2 = Image.new('RGB', (100, 100), color='blue')
        img2.save(cls.test_image3)
    
    def test_compute_phash(self):
        """Test pHash computation."""
        img = Image.open(self.test_image1)
        phash = self.hasher.compute_phash(img)
        
        self.assertIsNotNone(phash)
        self.assertIsInstance(phash, str)
        self.assertGreater(len(phash), 0)
    
    def test_compute_dhash(self):
        """Test dHash computation."""
        img = Image.open(self.test_image1)
        dhash = self.hasher.compute_dhash(img)
        
        self.assertIsNotNone(dhash)
        self.assertIsInstance(dhash, str)
        self.assertGreater(len(dhash), 0)
    
    def test_compute_whash(self):
        """Test wHash computation."""
        img = Image.open(self.test_image1)
        whash = self.hasher.compute_whash(img)
        
        self.assertIsNotNone(whash)
        self.assertIsInstance(whash, str)
        self.assertGreater(len(whash), 0)
    
    def test_compute_all_hashes(self):
        """Test computing all hash types."""
        img = Image.open(self.test_image1)
        hashes = self.hasher.compute_all_hashes(img)
        
        self.assertIn('phash', hashes)
        self.assertIn('dhash', hashes)
        self.assertIn('whash', hashes)
        self.assertIn('ahash', hashes)
        
        for hash_value in hashes.values():
            self.assertIsNotNone(hash_value)
            self.assertGreater(len(hash_value), 0)
    
    def test_compute_hashes_from_file(self):
        """Test computing hashes from file path."""
        hashes = self.hasher.compute_hashes(self.test_image1)
        
        self.assertIsNotNone(hashes)
        self.assertIn('phash', hashes)
        self.assertIn('dhash', hashes)
        self.assertIn('whash', hashes)
    
    def test_identical_images_same_hash(self):
        """Test that identical images produce same hashes."""
        hashes1 = self.hasher.compute_hashes(self.test_image1)
        hashes2 = self.hasher.compute_hashes(self.test_image2)
        
        self.assertEqual(hashes1['phash'], hashes2['phash'])
        self.assertEqual(hashes1['dhash'], hashes2['dhash'])
        self.assertEqual(hashes1['whash'], hashes2['whash'])
    
    def test_different_images_different_hash(self):
        """Test that different images produce different hashes."""
        hashes1 = self.hasher.compute_hashes(self.test_image1)
        hashes3 = self.hasher.compute_hashes(self.test_image3)
        
        self.assertNotEqual(hashes1['phash'], hashes3['phash'])
        self.assertNotEqual(hashes1['dhash'], hashes3['dhash'])
    
    def test_hamming_distance(self):
        """Test Hamming distance calculation."""
        hashes1 = self.hasher.compute_hashes(self.test_image1)
        hashes2 = self.hasher.compute_hashes(self.test_image2)
        hashes3 = self.hasher.compute_hashes(self.test_image3)
        
        # Identical images should have distance 0
        distance_identical = ImageHasher.hamming_distance(
            hashes1['phash'], hashes2['phash']
        )
        self.assertEqual(distance_identical, 0)
        
        # Different images should have distance > 0
        distance_different = ImageHasher.hamming_distance(
            hashes1['phash'], hashes3['phash']
        )
        self.assertGreater(distance_different, 0)
    
    def test_compute_hashes_with_metadata(self):
        """Test computing hashes with metadata."""
        result = self.hasher.compute_hashes_with_metadata(self.test_image1)
        
        self.assertIsNotNone(result)
        self.assertIn('hashes', result)
        self.assertIn('metadata', result)
        
        self.assertIn('phash', result['hashes'])
        self.assertIn('filename', result['metadata'])
        self.assertIn('file_size', result['metadata'])
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(cls.temp_dir)


if __name__ == '__main__':
    unittest.main()
