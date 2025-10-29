#!/usr/bin/env python3
"""
Tests for Personalization Engine
"""

import sys
import unittest
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from personalization_engine import PersonalizationEngine


class TestPersonalizationEngine(unittest.TestCase):
    """Test the personalization engine"""
    
    def setUp(self):
        """Set up for each test"""
        self.engine = PersonalizationEngine()
    
    def test_engine_initialization(self):
        """Test engine initializes correctly"""
        self.assertIsNotNone(self.engine)
    
    def test_industry_value_props_defined(self):
        """Test industry value propositions are defined"""
        self.assertGreater(len(self.engine.INDUSTRY_VALUE_PROPS), 0)
        
        # Check key industries
        key_industries = ['technology', 'finance', 'healthcare', 'default']
        for industry in key_industries:
            self.assertIn(industry, self.engine.INDUSTRY_VALUE_PROPS)
            self.assertIsInstance(self.engine.INDUSTRY_VALUE_PROPS[industry], list)
            self.assertGreater(len(self.engine.INDUSTRY_VALUE_PROPS[industry]), 0)
    
    def test_pain_points_defined(self):
        """Test pain points are defined"""
        self.assertGreater(len(self.engine.PAIN_POINTS), 0)
        self.assertIn('default', self.engine.PAIN_POINTS)
    
    def test_extract_company_name(self):
        """Test company name extraction"""
        entities = {
            'organizations': ['TechCorp', 'AWS', 'Google'],
            'people': ['John Doe']
        }
        
        company_name = self.engine._extract_company_name(entities)
        self.assertEqual(company_name, 'TechCorp')
    
    def test_extract_company_name_no_orgs(self):
        """Test company name extraction with no organizations"""
        entities = {'organizations': [], 'people': ['John Doe']}
        
        company_name = self.engine._extract_company_name(entities)
        self.assertEqual(company_name, 'your organization')
    
    def test_generate_subject(self):
        """Test subject line generation"""
        factors = {
            'company_name': 'TechCorp',
            'industry': 'technology',
            'location': 'San Francisco',
            'focus_area': 'software development',
            'has_mission': True
        }
        
        subject = self.engine._generate_subject(factors)
        
        # Should be non-empty string
        self.assertIsInstance(subject, str)
        self.assertGreater(len(subject), 0)
        
        # Should contain company name or focus area
        self.assertTrue(
            'TechCorp' in subject or 'software development' in subject,
            f"Subject doesn't contain company or focus: {subject}"
        )
    
    def test_generate_opening(self):
        """Test opening paragraph generation"""
        factors = {
            'company_name': 'TechCorp',
            'industry': 'technology',
            'location': 'San Francisco',
            'focus_area': 'AI solutions'
        }
        
        opening = self.engine._generate_opening(factors, None)
        
        # Should be non-empty
        self.assertIsInstance(opening, str)
        self.assertGreater(len(opening), 0)
        
        # Should contain company name
        self.assertIn('TechCorp', opening)
    
    def test_generate_social_proof(self):
        """Test social proof generation"""
        social_proof = self.engine._generate_social_proof('technology', 'Boston')
        
        self.assertIsInstance(social_proof, str)
        self.assertGreater(len(social_proof), 0)
    
    def test_generate_ps(self):
        """Test P.S. generation"""
        factors = {
            'company_name': 'TechCorp',
            'focus_area': 'cloud solutions'
        }
        
        ps = self.engine._generate_ps(factors)
        
        self.assertIsInstance(ps, str)
        self.assertGreater(len(ps), 0)
    
    def test_calculate_personalization_score(self):
        """Test personalization score calculation"""
        # High personalization
        high_factors = {
            'company_name': 'TechCorp',
            'industry': 'technology',
            'location': 'San Francisco',
            'focus_area': 'AI',
            'has_mission': True,
            'entities_found': 10
        }
        
        high_score = self.engine._calculate_personalization_score(high_factors)
        self.assertGreaterEqual(high_score, 8)
        self.assertLessEqual(high_score, 10)
        
        # Low personalization
        low_factors = {
            'company_name': 'your organization',
            'industry': 'default',
            'location': 'your region',
            'focus_area': 'innovation',
            'has_mission': False,
            'entities_found': 2
        }
        
        low_score = self.engine._calculate_personalization_score(low_factors)
        self.assertLessEqual(low_score, 6)
    
    def test_generate_personalized_email(self):
        """Test complete email generation"""
        analysis = {
            'url': 'https://techcorp.com',
            'entities': {
                'organizations': ['TechCorp', 'AWS'],
                'people': ['Jane Smith'],
                'locations': ['San Francisco', 'California'],
                'products': ['CloudPlatform'],
                'technologies': [],
                'dates': [],
                'money': []
            },
            'keywords': [
                ('cloud computing', 0.8),
                ('software development', 0.7),
                ('artificial intelligence', 0.6)
            ],
            'industries': ['technology'],
            'mission': 'We empower businesses through innovative technology.',
            'vision': None,
            'summary': 'Tech company in SF'
        }
        
        result = self.engine.generate_personalized_email(
            analysis,
            sender_name='John Doe',
            sender_company='Solutions Inc',
            product_name='our AI platform'
        )
        
        # Check structure
        self.assertIn('subject', result)
        self.assertIn('body', result)
        self.assertIn('personalization_factors', result)
        
        # Check subject
        self.assertIsInstance(result['subject'], str)
        self.assertGreater(len(result['subject']), 0)
        
        # Check body
        self.assertIsInstance(result['body'], str)
        self.assertGreater(len(result['body']), 100)
        
        # Body should contain key elements
        body = result['body']
        self.assertIn('John Doe', body)  # Sender name
        self.assertIn('Solutions Inc', body)  # Sender company
        
        # Should reference company
        self.assertTrue('TechCorp' in body or 'your organization' in body)
    
    def test_generate_personalization_rules(self):
        """Test personalization rules generation"""
        rules = self.engine.generate_personalization_rules()
        
        # Check structure
        self.assertIn('overview', rules)
        self.assertIn('rules', rules)
        self.assertIn('best_practices', rules)
        
        # Check rules is a list
        self.assertIsInstance(rules['rules'], list)
        self.assertGreater(len(rules['rules']), 0)
        
        # Check each rule has required fields
        for rule in rules['rules']:
            self.assertIn('rule_id', rule)
            self.assertIn('name', rule)
            self.assertIn('description', rule)
            self.assertIn('impact', rule)


class TestPersonalizationIntegration(unittest.TestCase):
    """Integration tests for personalization"""
    
    def test_multiple_industries(self):
        """Test email generation for different industries"""
        engine = PersonalizationEngine()
        
        industries = ['technology', 'finance', 'healthcare', 'education']
        
        for industry in industries:
            analysis = {
                'entities': {'organizations': [f'{industry.title()}Corp'], 'people': [], 'locations': []},
                'keywords': [(industry, 0.9)],
                'industries': [industry],
                'mission': None
            }
            
            result = engine.generate_personalized_email(analysis)
            
            # Should generate successfully
            self.assertIsInstance(result['body'], str)
            self.assertGreater(len(result['body']), 0)


if __name__ == '__main__':
    unittest.main()

