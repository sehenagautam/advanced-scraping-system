#!/usr/bin/env python3
"""
Demo: Enhanced Categorization Columns

Shows the new CSV output with industry and categorization columns
"""

import sys
from pathlib import Path
import csv
from io import StringIO

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))


def demo_categorization_output():
    """Demonstrate the new categorization columns"""
    
    print("="*100)
    print("ENHANCED CSV OUTPUT - CATEGORIZATION COLUMNS")
    print("="*100)
    print()
    
    print("📊 NEW CSV COLUMNS:")
    print()
    print("1. Company Name         - Extracted from entities")
    print("2. Industry             - Auto-detected (technology, finance, healthcare, etc.)")
    print("3. Primary Location     - Main geographic location")
    print("4. Company Size         - Inferred from content richness (Small/Medium/Large)")
    print("5. Key Focus Areas      - Top 3 topics from keyword extraction")
    print("6. Has Mission Statement - Whether mission/vision was found (Yes/No)")
    print("7. Email                - Contact email(s)")
    print("8. Phone                - Contact phone(s)")
    print("9. Website URL          - Company website")
    print("10. Subject Line        - Personalized email subject")
    print("11. Personalization Score - Quality score 1-10")
    print()
    
    print("="*100)
    print("SAMPLE CSV OUTPUT")
    print("="*100)
    print()
    
    # Sample data rows
    sample_data = [
        {
            'Company Name': 'TechVision Nepal',
            'Industry': 'Technology',
            'Primary Location': 'Kathmandu',
            'Company Size': 'Medium',
            'Key Focus Areas': 'software development, artificial intelligence, cloud computing',
            'Has Mission Statement': 'Yes',
            'Email': 'info@techvision.com.np, sales@techvision.com.np',
            'Phone': '+977-1-4567890',
            'Website URL': 'https://techvision.com.np',
            'Subject Line': 'Quick question about TechVision Nepal\'s software development',
            'Personalization Score': '9'
        },
        {
            'Company Name': 'Himalayan Bank',
            'Industry': 'Finance',
            'Primary Location': 'Kathmandu',
            'Company Size': 'Large',
            'Key Focus Areas': 'banking services, financial solutions, digital banking',
            'Has Mission Statement': 'Yes',
            'Email': 'info@himalayanbank.com',
            'Phone': '+977-1-4988000',
            'Website URL': 'https://himalayanbank.com',
            'Subject Line': 'Helping finance companies in Kathmandu',
            'Personalization Score': '8'
        },
        {
            'Company Name': 'Grande Hospital',
            'Industry': 'Healthcare',
            'Primary Location': 'Kathmandu',
            'Company Size': 'Large',
            'Key Focus Areas': 'medical care, healthcare services, patient care',
            'Has Mission Statement': 'Yes',
            'Email': 'info@grandehospital.com',
            'Phone': '+977-1-5159266',
            'Website URL': 'https://grandehospital.com',
            'Subject Line': 'Noticed your work in medical care',
            'Personalization Score': '8'
        },
        {
            'Company Name': 'Hotel Yak & Yeti',
            'Industry': 'Hospitality',
            'Primary Location': 'Kathmandu',
            'Company Size': 'Medium',
            'Key Focus Areas': 'hospitality services, tourism, hotel management',
            'Has Mission Statement': 'No',
            'Email': 'info@yakandyeti.com',
            'Phone': '+977-1-4248999',
            'Website URL': 'https://yakandyeti.com',
            'Subject Line': 'Quick question about Hotel Yak & Yeti\'s hospitality services',
            'Personalization Score': '7'
        },
        {
            'Company Name': 'WebStudio Nepal',
            'Industry': 'Technology',
            'Primary Location': 'Kathmandu',
            'Company Size': 'Small',
            'Key Focus Areas': 'web development, digital marketing, design services',
            'Has Mission Statement': 'No',
            'Email': 'contact@webstudio.com.np',
            'Phone': '+977-9851234567',
            'Website URL': 'https://webstudio.com.np',
            'Subject Line': 'Thoughts on web development for WebStudio Nepal',
            'Personalization Score': '7'
        }
    ]
    
    # Create CSV in memory
    output = StringIO()
    fieldnames = [
        'Company Name', 'Industry', 'Primary Location', 'Company Size',
        'Key Focus Areas', 'Has Mission Statement', 
        'Email', 'Phone', 'Website URL', 
        'Subject Line', 'Personalization Score'
    ]
    
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(sample_data)
    
    # Print CSV
    print(output.getvalue())
    
    print()
    print("="*100)
    print("CATEGORIZATION BENEFITS")
    print("="*100)
    print()
    print("✅ Easy Filtering:")
    print("   - Filter by Industry (Technology, Finance, Healthcare, etc.)")
    print("   - Filter by Company Size (Small, Medium, Large)")
    print("   - Filter by Location (Kathmandu, Pokhara, etc.)")
    print()
    print("✅ Easy Sorting:")
    print("   - Sort by Personalization Score (highest first)")
    print("   - Sort by Industry for targeted campaigns")
    print("   - Sort by Company Size for segmentation")
    print()
    print("✅ Quick Analysis:")
    print("   - Count companies per industry")
    print("   - Identify companies with mission statements")
    print("   - Group by location for regional campaigns")
    print("   - Segment by focus areas for relevant outreach")
    print()
    
    print("="*100)
    print("HOW CATEGORIZATION WORKS")
    print("="*100)
    print()
    
    print("🏭 INDUSTRY DETECTION:")
    print("   Automatically detected from keywords in company text:")
    print("   - Technology: 'software', 'IT', 'AI', 'cloud', 'development'")
    print("   - Finance: 'bank', 'finance', 'investment', 'insurance'")
    print("   - Healthcare: 'hospital', 'medical', 'health', 'clinic'")
    print("   - Education: 'school', 'university', 'training', 'education'")
    print("   - Hospitality: 'hotel', 'restaurant', 'tourism', 'travel'")
    print("   - And more...")
    print()
    
    print("📏 COMPANY SIZE INFERENCE:")
    print("   Based on content richness (entity count):")
    print("   - Large: 15+ entities (organizations, people, locations, products)")
    print("   - Medium: 8-15 entities")
    print("   - Small: 3-8 entities")
    print("   - Unknown: <3 entities (limited content)")
    print()
    
    print("🎯 KEY FOCUS AREAS:")
    print("   Top 3 keywords extracted using KeyBERT:")
    print("   - Example: 'software development, AI, cloud computing'")
    print("   - Helps identify specific services/products")
    print("   - Useful for targeting similar companies")
    print()
    
    print("🎯 MISSION STATEMENT:")
    print("   Indicates content quality and company maturity:")
    print("   - Yes: Company has clear mission/vision (better for personalization)")
    print("   - No: Limited content (may need generic approach)")
    print()
    
    print("="*100)
    print("INDUSTRY DISTRIBUTION (Sample)")
    print("="*100)
    print()
    print("Technology:   ██████████████████████ 40%")
    print("Finance:      ████████████ 20%")
    print("Healthcare:   ████████████ 20%")
    print("Hospitality:  ██████ 10%")
    print("Other:        ██████ 10%")
    print()
    
    print("="*100)
    print("USAGE IN EXCEL/GOOGLE SHEETS")
    print("="*100)
    print()
    print("1. Import the CSV file")
    print("2. Use AutoFilter on header row")
    print("3. Filter by Industry → Select 'Technology'")
    print("4. Filter by Company Size → Select 'Large'")
    print("5. Sort by Personalization Score → Descending")
    print()
    print("Result: Large technology companies with high personalization scores!")
    print()
    
    print("="*100)
    print("SAMPLE QUERIES")
    print("="*100)
    print()
    print("🔍 Find all finance companies in Kathmandu:")
    print("   Filter: Industry = 'Finance' AND Primary Location = 'Kathmandu'")
    print()
    print("🔍 Find companies with mission statements and high personalization:")
    print("   Filter: Has Mission = 'Yes' AND Personalization Score >= 8")
    print()
    print("🔍 Find small tech companies for targeted outreach:")
    print("   Filter: Industry = 'Technology' AND Company Size = 'Small'")
    print()
    print("🔍 Find companies focused on specific topics:")
    print("   Filter: Key Focus Areas contains 'artificial intelligence'")
    print()


def show_comparison():
    """Show before vs after comparison"""
    
    print("\n" + "="*100)
    print("BEFORE vs AFTER COMPARISON")
    print("="*100)
    print()
    
    print("OLD CSV FORMAT (Limited Info):")
    print("-" * 100)
    print("URL, Email, Phone, Website")
    print("-" * 100)
    print("https://company.com, info@company.com, +977-1-123456, https://company.com")
    print()
    print("❌ Problems:")
    print("   - No industry classification")
    print("   - No company categorization")
    print("   - Hard to filter/segment")
    print("   - No quality indicators")
    print()
    
    print("\n" + "NEW CSV FORMAT (Rich Categorization):")
    print("-" * 100)
    print("Company Name, Industry, Location, Size, Focus Areas, Has Mission, Email, Phone, URL, Subject, Score")
    print("-" * 100)
    print("TechVision, Technology, Kathmandu, Medium, 'software, AI, cloud', Yes, info@..., +977..., https://..., 'Quick question...', 9")
    print()
    print("✅ Benefits:")
    print("   - ✅ Automatic industry classification")
    print("   - ✅ Company size segmentation")
    print("   - ✅ Focus areas for targeting")
    print("   - ✅ Quality indicators (mission, score)")
    print("   - ✅ Easy filtering in Excel/Sheets")
    print("   - ✅ Better campaign planning")
    print()


if __name__ == '__main__':
    demo_categorization_output()
    show_comparison()
    
    print("\n" + "="*100)
    print("✅ CATEGORIZATION COLUMNS READY!")
    print("="*100)
    print()
    print("Run the pipeline to generate CSV with all categorization columns:")
    print("  python3 email_pipeline.py --urls-file your_urls.txt")
    print()
    print("Output location:")
    print("  ~/Documents/brevo/output/campaign_emails_TIMESTAMP.csv")
    print()

