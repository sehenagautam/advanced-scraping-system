#!/usr/bin/env python3
"""
Entity and Keyword Extraction Module

Uses state-of-the-art NLP libraries to extract:
- Named entities (companies, people, locations, products)
- Key topics and keywords
- Industry/sector information
- Business focus areas
"""

import re
from typing import Dict, List, Set
import logging

# Import NLP libraries
import spacy
from keybert import KeyBERT
from sentence_transformers import SentenceTransformer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EntityKeywordExtractor:
    """Extract entities and keywords from business text"""
    
    # Industry keywords mapping
    INDUSTRY_KEYWORDS = {
        'technology': ['software', 'it', 'technology', 'tech', 'digital', 'ai', 'ml', 'data', 'cloud', 'saas'],
        'finance': ['bank', 'finance', 'fintech', 'investment', 'insurance', 'loan', 'credit'],
        'healthcare': ['hospital', 'health', 'medical', 'clinic', 'pharma', 'medicine', 'doctor'],
        'education': ['school', 'university', 'college', 'education', 'training', 'course', 'learning'],
        'hospitality': ['hotel', 'restaurant', 'tourism', 'travel', 'hospitality', 'resort'],
        'manufacturing': ['manufacturing', 'factory', 'production', 'industrial', 'machinery'],
        'retail': ['retail', 'store', 'shop', 'ecommerce', 'marketplace', 'selling'],
        'real_estate': ['real estate', 'property', 'construction', 'building', 'developer'],
        'consulting': ['consulting', 'advisory', 'strategy', 'management', 'consulting']
    }
    
    def __init__(self, spacy_model: str = 'en_core_web_sm'):
        """
        Initialize the extractor
        
        Args:
            spacy_model: SpaCy model to use (en_core_web_sm, en_core_web_md, etc.)
        """
        logger.info("Loading NLP models...")
        
        try:
            # Load SpaCy for entity extraction
            self.nlp = spacy.load(spacy_model)
            logger.info(f"✅ Loaded SpaCy model: {spacy_model}")
        except OSError:
            logger.warning(f"SpaCy model {spacy_model} not found. Downloading...")
            import subprocess
            subprocess.run(['python', '-m', 'spacy', 'download', spacy_model])
            self.nlp = spacy.load(spacy_model)
        
        # Load KeyBERT for keyword extraction
        self.kw_model = KeyBERT()
        logger.info("✅ Loaded KeyBERT model")
        
        logger.info("✅ All models loaded successfully!\n")
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract named entities using SpaCy
        
        Args:
            text: Text to extract entities from
            
        Returns:
            Dict with entity types as keys and lists of entities as values
        """
        if not text:
            return {}
        
        logger.info("Extracting entities with SpaCy...")
        
        # Process text with SpaCy
        doc = self.nlp(text[:1000000])  # Limit to 1M chars for performance
        
        # Extract entities by type
        entities = {
            'organizations': [],
            'people': [],
            'locations': [],
            'products': [],
            'technologies': [],
            'dates': [],
            'money': []
        }
        
        for ent in doc.ents:
            entity_text = ent.text.strip()
            
            if ent.label_ == 'ORG':
                entities['organizations'].append(entity_text)
            elif ent.label_ == 'PERSON':
                entities['people'].append(entity_text)
            elif ent.label_ in ['GPE', 'LOC']:
                entities['locations'].append(entity_text)
            elif ent.label_ == 'PRODUCT':
                entities['products'].append(entity_text)
            elif ent.label_ in ['DATE', 'TIME']:
                entities['dates'].append(entity_text)
            elif ent.label_ == 'MONEY':
                entities['money'].append(entity_text)
        
        # Deduplicate and sort
        for key in entities:
            entities[key] = sorted(list(set(entities[key])))
        
        logger.info(f"  Found {sum(len(v) for v in entities.values())} entities")
        return entities
    
    def extract_keywords(self, text: str, top_n: int = 10) -> List[tuple]:
        """
        Extract key topics using KeyBERT
        
        Args:
            text: Text to extract keywords from
            top_n: Number of keywords to extract
            
        Returns:
            List of (keyword, score) tuples
        """
        if not text or len(text.strip()) < 10:
            return []
        
        logger.info("Extracting keywords with KeyBERT...")
        
        try:
            # Extract keywords with scores
            keywords = self.kw_model.extract_keywords(
                text,
                keyphrase_ngram_range=(1, 3),  # Unigrams to trigrams
                stop_words='english',
                top_n=top_n,
                diversity=0.7  # Diverse keywords
            )
            
            logger.info(f"  Found {len(keywords)} keywords")
            return keywords
            
        except Exception as e:
            logger.error(f"Error extracting keywords: {e}")
            return []
    
    def detect_industry(self, text: str) -> List[str]:
        """
        Detect industry/sector from text
        
        Args:
            text: Text to analyze
            
        Returns:
            List of detected industries
        """
        if not text:
            return []
        
        logger.info("Detecting industry...")
        
        text_lower = text.lower()
        detected_industries = []
        
        for industry, keywords in self.INDUSTRY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    if industry not in detected_industries:
                        detected_industries.append(industry)
                    break
        
        logger.info(f"  Detected industries: {detected_industries}")
        return detected_industries
    
    def extract_mission_vision(self, text: str) -> Dict[str, str]:
        """
        Extract mission and vision statements
        
        Args:
            text: Text to extract from
            
        Returns:
            Dict with 'mission' and 'vision' keys
        """
        logger.info("Extracting mission/vision statements...")
        
        result = {
            'mission': None,
            'vision': None
        }
        
        if not text:
            return result
        
        # Split into sentences
        sentences = re.split(r'[.!?]\s+', text)
        
        # Look for mission statement
        for i, sentence in enumerate(sentences):
            sentence_lower = sentence.lower()
            if 'mission' in sentence_lower:
                # Get this sentence and next 2
                mission = ' '.join(sentences[i:min(i+3, len(sentences))])
                result['mission'] = mission[:500]  # Limit length
                break
        
        # Look for vision statement
        for i, sentence in enumerate(sentences):
            sentence_lower = sentence.lower()
            if 'vision' in sentence_lower:
                # Get this sentence and next 2
                vision = ' '.join(sentences[i:min(i+3, len(sentences))])
                result['vision'] = vision[:500]  # Limit length
                break
        
        if result['mission']:
            logger.info("  ✅ Found mission statement")
        if result['vision']:
            logger.info("  ✅ Found vision statement")
        
        return result
    
    def analyze_business(self, scraped_data: Dict) -> Dict:
        """
        Comprehensive analysis of scraped business data
        
        Args:
            scraped_data: Output from AdvancedWebScraper
            
        Returns:
            Dict with all extracted intelligence
        """
        logger.info(f"\n{'='*80}")
        logger.info("🧠 Starting business intelligence extraction...")
        logger.info(f"{'='*80}\n")
        
        all_text = scraped_data.get('all_text', '')
        
        # Extract everything
        entities = self.extract_entities(all_text)
        keywords = self.extract_keywords(all_text, top_n=15)
        industries = self.detect_industry(all_text)
        mission_vision = self.extract_mission_vision(all_text)
        
        # Compile results
        analysis = {
            'url': scraped_data.get('url'),
            'contact_info': scraped_data.get('contact_info', {}),
            'entities': entities,
            'keywords': keywords,
            'industries': industries,
            'mission': mission_vision.get('mission'),
            'vision': mission_vision.get('vision'),
            'summary': self._generate_summary(entities, keywords, industries)
        }
        
        logger.info(f"\n{'='*80}")
        logger.info("✅ Business intelligence extraction complete!")
        logger.info(f"{'='*80}\n")
        
        return analysis
    
    def _generate_summary(
        self,
        entities: Dict,
        keywords: List[tuple],
        industries: List[str]
    ) -> str:
        """Generate a brief summary of the business"""
        
        summary_parts = []
        
        # Industries
        if industries:
            summary_parts.append(f"Industries: {', '.join(industries)}")
        
        # Top keywords
        if keywords:
            top_keywords = [kw[0] for kw in keywords[:5]]
            summary_parts.append(f"Focus: {', '.join(top_keywords)}")
        
        # Locations
        if entities.get('locations'):
            locations = entities['locations'][:3]
            summary_parts.append(f"Locations: {', '.join(locations)}")
        
        return ' | '.join(summary_parts) if summary_parts else "No summary available"


def demo():
    """Demo the entity and keyword extractor"""
    
    # Sample business text
    sample_text = """
    TechVision Nepal is a leading software development company based in Kathmandu, Nepal.
    
    Our Mission: We empower businesses through innovative technology solutions, delivering 
    cutting-edge software that drives digital transformation across South Asia.
    
    Our Vision: To become the most trusted technology partner for enterprises seeking 
    excellence in software development, artificial intelligence, and cloud solutions.
    
    We specialize in:
    - Custom Software Development
    - Artificial Intelligence & Machine Learning
    - Cloud Computing Solutions
    - Mobile App Development
    - E-commerce Platforms
    
    Founded in 2018, we have successfully delivered over 100 projects for clients across
    Nepal, India, Singapore, and the United States. Our team of 50+ engineers works with
    cutting-edge technologies including Python, React, Node.js, AWS, and TensorFlow.
    
    Contact us: info@techvision.com.np | +977-1-4567890
    """
    
    # Initialize extractor
    extractor = EntityKeywordExtractor()
    
    # Extract entities
    print("\n" + "="*80)
    print("ENTITY EXTRACTION")
    print("="*80)
    entities = extractor.extract_entities(sample_text)
    for entity_type, values in entities.items():
        if values:
            print(f"\n{entity_type.upper()}:")
            for value in values:
                print(f"  - {value}")
    
    # Extract keywords
    print("\n" + "="*80)
    print("KEYWORD EXTRACTION")
    print("="*80)
    keywords = extractor.extract_keywords(sample_text, top_n=10)
    for keyword, score in keywords:
        print(f"  {keyword}: {score:.3f}")
    
    # Detect industry
    print("\n" + "="*80)
    print("INDUSTRY DETECTION")
    print("="*80)
    industries = extractor.detect_industry(sample_text)
    print(f"  Industries: {', '.join(industries)}")
    
    # Extract mission/vision
    print("\n" + "="*80)
    print("MISSION & VISION")
    print("="*80)
    mission_vision = extractor.extract_mission_vision(sample_text)
    if mission_vision['mission']:
        print(f"\nMission:\n  {mission_vision['mission']}")
    if mission_vision['vision']:
        print(f"\nVision:\n  {mission_vision['vision']}")


if __name__ == '__main__':
    demo()

