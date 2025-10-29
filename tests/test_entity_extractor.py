#!/usr/bin/env python3
"""
Tests for Entity and Keyword Extractor
"""

import sys
import unittest
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from entity_keyword_extractor import EntityKeywordExtractor


class TestEntityExtractor(unittest.TestCase):
    """Test the entity extraction"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures"""
        print("\nLoading NLP models (this may take a moment)...")
        cls.extractor = EntityKeywordExtractor()
    
    def test_extractor_initialization(self):
        """Test extractor initializes correctly"""
        self.assertIsNotNone(self.extractor.nlp)
        self.assertIsNotNone(self.extractor.kw_model)
    
    def test_extract_entities(self):
        """Test entity extraction"""
        test_text = """
        Apple Inc. is a company founded by Steve Jobs in Cupertino, California.
        They released the iPhone in 2007 for $499.
        """
        
        entities = self.extractor.extract_entities(test_text)
        
        # Check structure
        self.assertIn('organizations', entities)
        self.assertIn('people', entities)
        self.assertIn('locations', entities)
        self.assertIn('products', entities)
        
        # Check specific entities (may vary by model)
        # At least should recognize some entities
        total_entities = sum(len(v) for v in entities.values())
        self.assertGreater(total_entities, 0)
    
    def test_extract_keywords(self):
        """Test keyword extraction"""
        test_text = """
        Software development is the process of creating software applications.
        It involves programming, testing, and deployment of software solutions.
        Modern software development uses agile methodologies and cloud computing.
        """
        
        keywords = self.extractor.extract_keywords(test_text, top_n=5)
        
        # Should return list of tuples
        self.assertIsInstance(keywords, list)
        if keywords:
            self.assertIsInstance(keywords[0], tuple)
            self.assertEqual(len(keywords[0]), 2)  # (keyword, score)
            
            # Scores should be between 0 and 1
            for kw, score in keywords:
                self.assertGreaterEqual(score, 0.0)
                self.assertLessEqual(score, 1.0)
    
    def test_extract_keywords_empty_text(self):
        """Test keyword extraction with empty text"""
        keywords = self.extractor.extract_keywords("", top_n=5)
        self.assertEqual(keywords, [])
    
    def test_detect_industry(self):
        """Test industry detection"""
        test_cases = [
            ("We are a software development company specializing in IT solutions", ['technology']),
            ("Our hospital provides medical care and healthcare services", ['healthcare']),
            ("We offer banking and financial services", ['finance']),
            ("Our hotel provides hospitality and tourism services", ['hospitality'])
        ]
        
        for text, expected_industries in test_cases:
            industries = self.extractor.detect_industry(text)
            # Should detect at least one expected industry
            self.assertTrue(
                any(ind in industries for ind in expected_industries),
                f"Expected one of {expected_industries} in {industries}"
            )
    
    def test_extract_mission_vision(self):
        """Test mission/vision extraction"""
        test_text = """
        About Us
        
        Our Mission: We strive to provide excellent service to all our customers
        and create value through innovation.
        
        Our Vision: To become the leading provider of technology solutions in the region
        by 2025.
        
        We believe in excellence and integrity.
        """
        
        result = self.extractor.extract_mission_vision(test_text)
        
        # Check structure
        self.assertIn('mission', result)
        self.assertIn('vision', result)
        
        # Should find mission
        self.assertIsNotNone(result['mission'])
        self.assertIn('mission', result['mission'].lower())
        
        # Should find vision
        self.assertIsNotNone(result['vision'])
        self.assertIn('vision', result['vision'].lower())
    
    def test_extract_mission_vision_none_present(self):
        """Test mission/vision extraction when not present"""
        test_text = "We are a company that sells products."
        
        result = self.extractor.extract_mission_vision(test_text)
        
        self.assertIsNone(result['mission'])
        self.assertIsNone(result['vision'])
    
    def test_analyze_business(self):
        """Test comprehensive business analysis"""
        scraped_data = {
            'url': 'https://example.com',
            'all_text': """
                TechVision Solutions is a software company in San Francisco.
                Founded by John Smith, we provide cloud computing solutions.
                Our mission: Empower businesses through technology.
                We work with Python, AWS, and modern development practices.
            """,
            'contact_info': {
                'emails': ['info@techvision.com'],
                'phones': ['+1-555-0123']
            }
        }
        
        analysis = self.extractor.analyze_business(scraped_data)
        
        # Check structure
        self.assertIn('url', analysis)
        self.assertIn('entities', analysis)
        self.assertIn('keywords', analysis)
        self.assertIn('industries', analysis)
        self.assertIn('mission', analysis)
        self.assertIn('summary', analysis)
        
        # Should detect technology industry
        self.assertIn('technology', analysis['industries'])


class TestEntityExtractorData(unittest.TestCase):
    """Test data structures and constants"""
    
    def test_industry_keywords_defined(self):
        """Test industry keywords are properly defined"""
        self.assertIsNotNone(EntityKeywordExtractor.INDUSTRY_KEYWORDS)
        self.assertGreater(len(EntityKeywordExtractor.INDUSTRY_KEYWORDS), 0)
        
        # Check some key industries exist
        key_industries = ['technology', 'finance', 'healthcare', 'education']
        for industry in key_industries:
            self.assertIn(industry, EntityKeywordExtractor.INDUSTRY_KEYWORDS)
            self.assertIsInstance(EntityKeywordExtractor.INDUSTRY_KEYWORDS[industry], list)
            self.assertGreater(len(EntityKeywordExtractor.INDUSTRY_KEYWORDS[industry]), 0)


if __name__ == '__main__':
    unittest.main()

