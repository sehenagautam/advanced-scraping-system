#!/usr/bin/env python3
"""
Tests for Email Pipeline
"""

import sys
import unittest
import tempfile
import shutil
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from email_pipeline import EmailCampaignPipeline


class TestEmailPipeline(unittest.TestCase):
    """Test the email campaign pipeline"""
    
    def setUp(self):
        """Set up for each test"""
        # Create temporary output directory
        self.temp_dir = tempfile.mkdtemp()
        
        self.pipeline = EmailCampaignPipeline(
            sender_name="Test Sender",
            sender_company="Test Company",
            product_name="test product",
            output_dir=self.temp_dir
        )
    
    def tearDown(self):
        """Clean up after each test"""
        # Remove temporary directory
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_pipeline_initialization(self):
        """Test pipeline initializes correctly"""
        self.assertIsNotNone(self.pipeline.scraper)
        self.assertIsNotNone(self.pipeline.extractor)
        self.assertIsNotNone(self.pipeline.personalizer)
        
        self.assertEqual(self.pipeline.sender_name, "Test Sender")
        self.assertEqual(self.pipeline.sender_company, "Test Company")
        self.assertEqual(self.pipeline.product_name, "test product")
    
    def test_process_single_url_structure(self):
        """Test processing returns correct structure"""
        # Use example.com which is always available
        result = self.pipeline.process_single_url("https://example.com")
        
        # Check structure
        self.assertIn('url', result)
        self.assertIn('timestamp', result)
        self.assertIn('success', result)
        self.assertIn('scraped_data', result)
        self.assertIn('analysis', result)
        self.assertIn('email', result)
        
        # URL should match
        self.assertEqual(result['url'], 'https://example.com')
    
    def test_output_directory_creation(self):
        """Test output directory is created"""
        self.assertTrue(Path(self.temp_dir).exists())
        self.assertTrue(Path(self.temp_dir).is_dir())


class TestPipelineComponents(unittest.TestCase):
    """Test pipeline component integration"""
    
    def test_pipeline_has_all_components(self):
        """Test pipeline has all required components"""
        temp_dir = tempfile.mkdtemp()
        
        try:
            pipeline = EmailCampaignPipeline(output_dir=temp_dir)
            
            # Check all components are present
            self.assertTrue(hasattr(pipeline, 'scraper'))
            self.assertTrue(hasattr(pipeline, 'extractor'))
            self.assertTrue(hasattr(pipeline, 'personalizer'))
            
            # Check methods exist
            self.assertTrue(hasattr(pipeline, 'process_single_url'))
            self.assertTrue(hasattr(pipeline, 'process_multiple_urls'))
            self.assertTrue(hasattr(pipeline, 'export_results'))
            
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()

