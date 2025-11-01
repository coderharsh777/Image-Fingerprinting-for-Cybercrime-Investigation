"""
Unit tests for Database module.
"""

import unittest
import os
import sys
import tempfile

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.database import Database


class TestDatabase(unittest.TestCase):
    """Test cases for Database class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary database
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.db = Database(self.temp_db.name)
    
    def tearDown(self):
        """Clean up test fixtures."""
        os.unlink(self.temp_db.name)
    
    def test_add_fingerprint(self):
        """Test adding a fingerprint."""
        fp_id = self.db.add_fingerprint(
            filename='test.jpg',
            filepath='/path/to/test.jpg',
            phash='aaaa',
            dhash='bbbb',
            whash='cccc',
            ahash='dddd'
        )
        
        self.assertIsNotNone(fp_id)
        self.assertIsInstance(fp_id, int)
        self.assertGreater(fp_id, 0)
    
    def test_get_fingerprint(self):
        """Test retrieving a fingerprint."""
        # Add fingerprint
        fp_id = self.db.add_fingerprint(
            filename='test.jpg',
            filepath='/path/to/test.jpg',
            phash='aaaa',
            dhash='bbbb',
            whash='cccc'
        )
        
        # Retrieve fingerprint
        fp = self.db.get_fingerprint(fp_id)
        
        self.assertIsNotNone(fp)
        self.assertEqual(fp['id'], fp_id)
        self.assertEqual(fp['filename'], 'test.jpg')
        self.assertEqual(fp['phash'], 'aaaa')
    
    def test_get_all_fingerprints(self):
        """Test retrieving all fingerprints."""
        # Add multiple fingerprints
        self.db.add_fingerprint('test1.jpg', '/path/1.jpg', 'a1', 'b1', 'c1')
        self.db.add_fingerprint('test2.jpg', '/path/2.jpg', 'a2', 'b2', 'c2')
        self.db.add_fingerprint('test3.jpg', '/path/3.jpg', 'a3', 'b3', 'c3')
        
        # Retrieve all
        fingerprints = self.db.get_all_fingerprints()
        
        self.assertEqual(len(fingerprints), 3)
        self.assertIsInstance(fingerprints, list)
    
    def test_search_by_filename(self):
        """Test searching by filename."""
        # Add fingerprints
        self.db.add_fingerprint('apple.jpg', '/path/apple.jpg', 'a1', 'b1', 'c1')
        self.db.add_fingerprint('banana.jpg', '/path/banana.jpg', 'a2', 'b2', 'c2')
        self.db.add_fingerprint('apricot.jpg', '/path/apricot.jpg', 'a3', 'b3', 'c3')
        
        # Search for 'ap'
        results = self.db.search_by_filename('ap')
        
        self.assertEqual(len(results), 2)  # apple and apricot
        filenames = [r['filename'] for r in results]
        self.assertIn('apple.jpg', filenames)
        self.assertIn('apricot.jpg', filenames)
    
    def test_delete_fingerprint(self):
        """Test deleting a fingerprint."""
        # Add fingerprint
        fp_id = self.db.add_fingerprint('test.jpg', '/path/test.jpg', 'a', 'b', 'c')
        
        # Delete fingerprint
        success = self.db.delete_fingerprint(fp_id)
        self.assertTrue(success)
        
        # Verify deletion
        fp = self.db.get_fingerprint(fp_id)
        self.assertIsNone(fp)
    
    def test_update_fingerprint(self):
        """Test updating a fingerprint."""
        # Add fingerprint
        fp_id = self.db.add_fingerprint('test.jpg', '/path/test.jpg', 'a', 'b', 'c')
        
        # Update fingerprint
        success = self.db.update_fingerprint(fp_id, notes='Updated notes')
        self.assertTrue(success)
        
        # Verify update
        fp = self.db.get_fingerprint(fp_id)
        self.assertEqual(fp['notes'], 'Updated notes')
    
    def test_get_statistics(self):
        """Test getting database statistics."""
        # Add some fingerprints
        self.db.add_fingerprint('test1.jpg', '/path/1.jpg', 'a1', 'b1', 'c1',
                               metadata={'file_size': 1024})
        self.db.add_fingerprint('test2.jpg', '/path/2.jpg', 'a2', 'b2', 'c2',
                               metadata={'file_size': 2048})
        
        # Get statistics
        stats = self.db.get_statistics()
        
        self.assertIn('total_fingerprints', stats)
        self.assertEqual(stats['total_fingerprints'], 2)
        self.assertIn('total_image_size_bytes', stats)
        self.assertEqual(stats['total_image_size_bytes'], 3072)
    
    def test_log_action(self):
        """Test logging an action."""
        # Log action
        self.db.log_action(
            action='TEST',
            target_type='FINGERPRINT',
            target_id=1,
            user='test_user',
            details='Test action'
        )
        
        # Retrieve logs
        logs = self.db.get_audit_logs(limit=10)
        
        self.assertGreater(len(logs), 0)
        self.assertEqual(logs[0]['action'], 'TEST')
        self.assertEqual(logs[0]['user'], 'test_user')
    
    def test_duplicate_filepath(self):
        """Test adding duplicate filepath."""
        # Add fingerprint
        fp_id1 = self.db.add_fingerprint('test.jpg', '/path/test.jpg', 'a', 'b', 'c')
        
        # Try to add same filepath again
        fp_id2 = self.db.add_fingerprint('test.jpg', '/path/test.jpg', 'a', 'b', 'c')
        
        # Should return existing ID
        self.assertEqual(fp_id1, fp_id2)


if __name__ == '__main__':
    unittest.main()
