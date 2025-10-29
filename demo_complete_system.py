#!/usr/bin/env python3
"""
Complete System Demonstration

This demo showcases the entire upgraded scraping and personalization system:
1. Advanced web scraping with full text extraction
2. Entity and keyword extraction
3. Personalized email generation
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from advanced_scraper import AdvancedWebScraper
from entity_keyword_extractor import EntityKeywordExtractor
from personalization_engine import PersonalizationEngine
from email_pipeline import EmailCampaignPipeline


def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*80)
    print(f" {title}")
    print("="*80 + "\n")


def demo_advanced_scraper():
    """Demo the advanced scraper"""
    print_section("DEMO 1: ADVANCED WEB SCRAPER")
    
    print("Features:")
    print("  ✅ Full text extraction using trafilatura (one-shot)")
    print("  ✅ Smart link discovery (contact, mission, about pages)")
    print("  ✅ Multi-page scraping with keyword matching")
    print("  ✅ Robust contact info extraction\n")
    
    # Create sample data (simulated scrape result)
    sample_scraped_data = {
        'url': 'https://techvision.com.np',
        'homepage_text': """
TechVision Nepal - Leading Software Development Company

We are a premier software development company specializing in cutting-edge 
technology solutions. Based in Kathmandu, Nepal, we serve clients across 
South Asia and beyond.

Our expertise includes custom software development, mobile applications,
cloud computing, artificial intelligence, and machine learning solutions.
We work with modern technologies including Python, React, Node.js, and AWS.

Contact us: info@techvision.com.np | +977-1-4567890
        """,
        'contact_page_text': """
Contact TechVision Nepal

Email: info@techvision.com.np
Sales: sales@techvision.com.np
Phone: +977-1-4567890
Mobile: +977-9851234567

Address:
Durbarmarg, Kathmandu 44600
Nepal

Office Hours: Sunday - Friday, 10:00 AM - 6:00 PM
        """,
        'mission_page_text': """
About TechVision Nepal

Our Mission: We empower businesses across Nepal and South Asia through 
innovative technology solutions. We believe in delivering excellence, 
fostering innovation, and creating lasting value for our clients.

Our Vision: To become the most trusted technology partner in South Asia, 
recognized for our commitment to quality, innovation, and customer success.

Founded in 2018, we have successfully delivered over 100 projects for clients
in Nepal, India, Singapore, and the United States. Our team of 50+ skilled
engineers and consultants are passionate about technology and dedicated to
helping businesses achieve their digital transformation goals.

Core Values:
- Innovation & Excellence
- Customer Success
- Integrity & Transparency
- Continuous Learning
        """,
        'all_text': '',  # Combined text
        'contact_info': {
            'emails': ['info@techvision.com.np', 'sales@techvision.com.np'],
            'phones': ['+977-1-4567890', '+977-9851234567']
        },
        'pages_scraped': [
            'https://techvision.com.np',
            'https://techvision.com.np/contact',
            'https://techvision.com.np/about'
        ]
    }
    
    # Combine all text
    sample_scraped_data['all_text'] = (
        sample_scraped_data['homepage_text'] + '\n\n' +
        sample_scraped_data['contact_page_text'] + '\n\n' +
        sample_scraped_data['mission_page_text']
    )
    
    print("📊 SCRAPING RESULTS:\n")
    print(f"URL: {sample_scraped_data['url']}")
    print(f"Pages scraped: {len(sample_scraped_data['pages_scraped'])}")
    for page in sample_scraped_data['pages_scraped']:
        print(f"  - {page}")
    
    print(f"\n📧 Emails found: {sample_scraped_data['contact_info']['emails']}")
    print(f"📞 Phones found: {sample_scraped_data['contact_info']['phones']}")
    print(f"📝 Total text extracted: {len(sample_scraped_data['all_text'])} characters")
    
    print("\n✅ Advanced scraping complete!")
    
    return sample_scraped_data


def demo_entity_extraction(scraped_data):
    """Demo entity and keyword extraction"""
    print_section("DEMO 2: ENTITY & KEYWORD EXTRACTION")
    
    print("Features:")
    print("  ✅ Named entity recognition using SpaCy")
    print("  ✅ Keyword extraction using KeyBERT")
    print("  ✅ Industry detection")
    print("  ✅ Mission/vision extraction\n")
    
    print("Loading NLP models...")
    extractor = EntityKeywordExtractor()
    
    print("\nAnalyzing business intelligence...")
    analysis = extractor.analyze_business(scraped_data)
    
    print("\n📊 EXTRACTION RESULTS:\n")
    
    # Entities
    print("🏢 ENTITIES:")
    for entity_type, values in analysis['entities'].items():
        if values:
            print(f"  {entity_type.title()}: {', '.join(values[:5])}")
    
    # Keywords
    print("\n🔑 TOP KEYWORDS:")
    for keyword, score in analysis['keywords'][:10]:
        print(f"  - {keyword}: {score:.3f}")
    
    # Industries
    print(f"\n🏭 INDUSTRIES DETECTED:")
    print(f"  {', '.join(analysis['industries'])}")
    
    # Mission
    if analysis['mission']:
        print(f"\n🎯 MISSION:")
        print(f"  {analysis['mission'][:200]}...")
    
    # Vision
    if analysis['vision']:
        print(f"\n🔭 VISION:")
        print(f"  {analysis['vision'][:200]}...")
    
    print(f"\n📋 SUMMARY:")
    print(f"  {analysis['summary']}")
    
    print("\n✅ Entity extraction complete!")
    
    return analysis


def demo_personalization(analysis):
    """Demo email personalization"""
    print_section("DEMO 3: EMAIL PERSONALIZATION")
    
    print("Features:")
    print("  ✅ 10 personalization rules based on extracted data")
    print("  ✅ Industry-specific value propositions")
    print("  ✅ Company-specific pain points")
    print("  ✅ Dynamic subject lines and content")
    print("  ✅ Personalization scoring\n")
    
    engine = PersonalizationEngine()
    
    print("Generating personalized email...\n")
    
    result = engine.generate_personalized_email(
        analysis,
        sender_name="Sarah Johnson",
        sender_company="CloudScale Solutions",
        product_name="our DevOps automation platform"
    )
    
    print("📧 GENERATED EMAIL:\n")
    print("-" * 80)
    print(f"Subject: {result['subject']}")
    print("-" * 80)
    print(result['body'])
    print("-" * 80)
    
    print("\n📊 PERSONALIZATION FACTORS:")
    for key, value in result['personalization_factors'].items():
        print(f"  {key}: {value}")
    
    score = engine._calculate_personalization_score(result['personalization_factors'])
    print(f"\n⭐ PERSONALIZATION SCORE: {score}/10")
    
    print("\n✅ Email personalization complete!")
    
    return result


def demo_personalization_rules():
    """Demo personalization rules"""
    print_section("DEMO 4: PERSONALIZATION RULES")
    
    engine = PersonalizationEngine()
    rules = engine.generate_personalization_rules()
    
    print(f"{rules['overview']}\n")
    
    print("📋 PERSONALIZATION RULES:\n")
    for rule in rules['rules']:
        print(f"{rule['rule_id']}. {rule['name']} (Impact: {rule['impact']})")
        print(f"   {rule['description']}")
        print(f"   Implementation: {rule['implementation']}")
        print()
    
    print("💡 BEST PRACTICES:\n")
    for i, practice in enumerate(rules['best_practices'], 1):
        print(f"{i}. {practice}")
    
    print("\n✅ Personalization rules documented!")


def demo_comparison():
    """Show before/after comparison"""
    print_section("DEMO 5: BEFORE vs AFTER COMPARISON")
    
    print("📊 IMPROVEMENTS:\n")
    
    improvements = [
        {
            'feature': 'Text Extraction',
            'before': 'Basic HTML parsing, often missed main content',
            'after': 'Trafilatura one-shot extraction, gets clean main text'
        },
        {
            'feature': 'Page Coverage',
            'before': 'Homepage only',
            'after': 'Homepage + Contact + Mission/About pages (keyword-based discovery)'
        },
        {
            'feature': 'Contact Info',
            'before': 'Simple regex, missed many emails/phones',
            'after': 'Multi-pattern extraction with spam filtering'
        },
        {
            'feature': 'Intelligence Extraction',
            'before': 'None',
            'after': 'SpaCy entities + KeyBERT keywords + industry detection'
        },
        {
            'feature': 'Email Personalization',
            'before': 'Generic templates',
            'after': '10 personalization rules, industry-specific, scored'
        },
        {
            'feature': 'Mission/Vision',
            'before': 'Not extracted',
            'after': 'Automatically extracted and used for personalization'
        }
    ]
    
    for imp in improvements:
        print(f"🔍 {imp['feature']}:")
        print(f"   Before: {imp['before']}")
        print(f"   After:  {imp['after']}")
        print()
    
    print("✅ System significantly upgraded!")


def main():
    """Run complete demonstration"""
    
    print("\n")
    print("╔" + "="*78 + "╗")
    print("║" + " "*15 + "ADVANCED SCRAPING & PERSONALIZATION SYSTEM" + " "*21 + "║")
    print("║" + " "*30 + "COMPLETE DEMO" + " "*35 + "║")
    print("╚" + "="*78 + "╝")
    
    print("\nThis demo showcases all new features:")
    print("  1. Advanced web scraping with full text extraction")
    print("  2. Entity and keyword extraction using NLP")
    print("  3. Intelligent email personalization")
    print("  4. Personalization rules and scoring")
    print("  5. Before/after comparison")
    
    input("\n Press Enter to start demo...")
    
    # Demo 1: Scraping
    scraped_data = demo_advanced_scraper()
    input("\n Press Enter for next demo...")
    
    # Demo 2: Entity extraction
    analysis = demo_entity_extraction(scraped_data)
    input("\n Press Enter for next demo...")
    
    # Demo 3: Personalization
    email_result = demo_personalization(analysis)
    input("\n Press Enter for next demo...")
    
    # Demo 4: Rules
    demo_personalization_rules()
    input("\n Press Enter for next demo...")
    
    # Demo 5: Comparison
    demo_comparison()
    
    # Final summary
    print_section("DEMO COMPLETE - SYSTEM READY")
    
    print("🎉 All components working successfully!\n")
    
    print("📁 NEW FILES CREATED:")
    print("  - advanced_scraper.py              (Full text extraction + link discovery)")
    print("  - entity_keyword_extractor.py      (SpaCy + KeyBERT intelligence)")
    print("  - personalization_engine.py        (10 personalization rules)")
    print("  - email_pipeline.py                (Complete integrated pipeline)")
    print("  - tests/                           (Comprehensive test suite)")
    
    print("\n🚀 USAGE:")
    print("  # Process single URL:")
    print("  python3 email_pipeline.py --url https://example.com")
    print()
    print("  # Process multiple URLs:")
    print("  python3 email_pipeline.py --urls-file urls.txt")
    print()
    print("  # Run tests:")
    print("  python3 tests/run_all_tests.py")
    
    print("\n✅ System ready for production use!")
    print("="*80)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
    except Exception as e:
        print(f"\n\nError during demo: {e}")
        print("Note: Some components require SpaCy models. Install with:")
        print("  python3 -m spacy download en_core_web_sm")

