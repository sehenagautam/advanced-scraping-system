#!/usr/bin/env python3
"""
Tests for Advanced Scraper
"""

import sys
import unittest
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from advanced_scraper import AdvancedWebScraper


class TestAdvancedScraper(unittest.TestCase):
    """Test the advanced web scraper"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures"""
        cls.scraper = AdvancedWebScraper(delay=1.0)
    
    def test_scraper_initialization(self):
        """Test scraper initializes correctly"""
        self.assertIsNotNone(self.scraper)
        self.assertEqual(self.scraper.delay, 1.0)
        self.assertIsNotNone(self.scraper.session)
    
    def test_headers_generation(self):
        """Test headers are generated with User-Agent"""
        headers = self.scraper._get_headers()
        self.assertIn('User-Agent', headers)
        self.assertIn('Accept', headers)
    
    def test_extract_full_text(self):
        """Test full text extraction"""
        # Use a reliable test URL
        url = "https://example.com"
        text = self.scraper.extract_full_text(url)
        
        # Should extract some text
        self.assertIsNotNone(text)
        if text:
            self.assertGreater(len(text), 0)
            self.assertIsInstance(text, str)
    
    def test_find_links_by_keywords(self):
        """Test link finding by keywords"""
        url = "https://example.com"
        keywords = ['about', 'contact', 'info']
        
        # This might return empty list if no links found, which is OK
        links = self.scraper.find_links_by_keywords(url, keywords, max_links=3)
        self.assertIsInstance(links, list)
    
    def test_extract_contact_info(self):
        """Test contact information extraction"""
        test_text = """
        Contact us at: support@example.com
        Phone: +977-1-4567890 or call 123-456-7890
        Another email: info@company.com
        """
        
        result = self.scraper.extract_contact_info(test_text)
        
        # Check structure
        self.assertIn('emails', result)
        self.assertIn('phones', result)
        
        # Check emails
        self.assertIn('support@example.com', result['emails'])
        self.assertIn('info@company.com', result['emails'])
        
        # Check phones
        self.assertGreater(len(result['phones']), 0)
    
    def test_extract_contact_info_filters_spam(self):
        """Test that spam emails are filtered out"""
        test_text = """
        Email: test@example.com
        Email: noreply@company.com
        Real: contact@business.com
        """
        
        result = self.scraper.extract_contact_info(test_text)
        
        # Should filter out test@ and noreply@
        self.assertNotIn('test@example.com', result['emails'])
        self.assertNotIn('noreply@company.com', result['emails'])
        self.assertIn('contact@business.com', result['emails'])
    
    def test_contact_keywords_defined(self):
        """Test contact keywords are defined"""
        self.assertIsNotNone(AdvancedWebScraper.CONTACT_KEYWORDS)
        self.assertGreater(len(AdvancedWebScraper.CONTACT_KEYWORDS), 0)
        self.assertIn('contact', AdvancedWebScraper.CONTACT_KEYWORDS)
    
    def test_mission_keywords_defined(self):
        """Test mission keywords are defined"""
        self.assertIsNotNone(AdvancedWebScraper.MISSION_KEYWORDS)
        self.assertGreater(len(AdvancedWebScraper.MISSION_KEYWORDS), 0)
        self.assertIn('mission', AdvancedWebScraper.MISSION_KEYWORDS)


class TestScraperIntegration(unittest.TestCase):
    """Integration tests for scraper"""
    
    def setUp(self):
        """Set up for each test"""
        self.scraper = AdvancedWebScraper(delay=1.0)
    
    def test_comprehensive_scrape_structure(self):
        """Test comprehensive scrape returns correct structure"""
        # Use example.com as it's always available
        result = self.scraper.scrape_website_comprehensive(
            "https://example.com",
            scrape_contact_page=False,  # Skip to save time
            scrape_mission_page=False
        )
        
        # Check structure
        self.assertIn('url', result)
        self.assertIn('homepage_text', result)
        self.assertIn('all_text', result)
        self.assertIn('contact_info', result)
        self.assertIn('pages_scraped', result)
        
        # Check contact_info structure
        self.assertIn('emails', result['contact_info'])
        self.assertIn('phones', result['contact_info'])


if __name__ == '__main__':
    unittest.main()

