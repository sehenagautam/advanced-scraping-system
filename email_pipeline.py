#!/usr/bin/env python3
"""
Complete Email Pipeline - Integrates all components

Full workflow:
1. Scrape website (homepage + contact + mission pages)
2. Extract entities and keywords
3. Generate personalized email
4. Export results
"""

import json
import csv
import argparse
import logging
from datetime import datetime
from typing import Dict, List
from pathlib import Path

from advanced_scraper import AdvancedWebScraper
from entity_keyword_extractor import EntityKeywordExtractor
from personalization_engine import PersonalizationEngine

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)


class EmailCampaignPipeline:
    """Complete pipeline from scraping to personalized email generation"""
    
    def __init__(
        self,
        sender_name: str = "Your Name",
        sender_company: str = "Your Company",
        product_name: str = "our solution",
        output_dir: str = "output"
    ):
        """
        Initialize the pipeline
        
        Args:
            sender_name: Name of email sender
            sender_company: Company of sender
            product_name: Product/service being promoted
            output_dir: Directory for output files
        """
        logger.info("🚀 Initializing Email Campaign Pipeline...\n")
        
        self.scraper = AdvancedWebScraper(delay=2.0)
        self.extractor = EntityKeywordExtractor()
        self.personalizer = PersonalizationEngine()
        
        self.sender_name = sender_name
        self.sender_company = sender_company
        self.product_name = product_name
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        logger.info("✅ Pipeline initialized!\n")
    
    def process_single_url(self, url: str) -> Dict:
        """
        Process a single URL through the complete pipeline
        
        Args:
            url: URL to process
            
        Returns:
            Dict with all results
        """
        logger.info(f"\n{'#'*80}")
        logger.info(f"# Processing: {url}")
        logger.info(f"{'#'*80}\n")
        
        result = {
            'url': url,
            'timestamp': datetime.now().isoformat(),
            'success': False,
            'scraped_data': None,
            'analysis': None,
            'email': None,
            'error': None
        }
        
        try:
            # Step 1: Scrape
            logger.info("STEP 1: Web Scraping")
            logger.info("-" * 80)
            scraped = self.scraper.scrape_website_comprehensive(
                url,
                scrape_contact_page=True,
                scrape_mission_page=True
            )
            result['scraped_data'] = scraped
            
            # Step 2: Extract intelligence
            logger.info("\nSTEP 2: Intelligence Extraction")
            logger.info("-" * 80)
            analysis = self.extractor.analyze_business(scraped)
            result['analysis'] = analysis
            
            # Step 3: Generate email
            logger.info("\nSTEP 3: Email Personalization")
            logger.info("-" * 80)
            email = self.personalizer.generate_personalized_email(
                analysis,
                sender_name=self.sender_name,
                sender_company=self.sender_company,
                product_name=self.product_name
            )
            result['email'] = email
            
            result['success'] = True
            
            logger.info(f"\n{'='*80}")
            logger.info("✅ SUCCESS - Pipeline completed for this URL")
            logger.info(f"{'='*80}\n")
            
        except Exception as e:
            result['error'] = str(e)
            logger.error(f"\n❌ ERROR: {e}\n")
        
        return result
    
    def process_multiple_urls(self, urls: List[str]) -> List[Dict]:
        """
        Process multiple URLs
        
        Args:
            urls: List of URLs to process
            
        Returns:
            List of results
        """
        logger.info(f"\n{'='*80}")
        logger.info(f"📊 Processing {len(urls)} URLs")
        logger.info(f"{'='*80}\n")
        
        results = []
        for idx, url in enumerate(urls, 1):
            logger.info(f"\n[{idx}/{len(urls)}]")
            result = self.process_single_url(url)
            results.append(result)
        
        return results
    
    def export_results(self, results: List[Dict], prefix: str = "campaign"):
        """
        Export results to multiple formats
        
        Args:
            results: List of pipeline results
            prefix: Prefix for output filenames
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 1. Export full JSON
        json_file = self.output_dir / f"{prefix}_full_{timestamp}.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        logger.info(f"💾 Saved full results: {json_file}")
        
        # 2. Export emails CSV with categorization columns
        csv_file = self.output_dir / f"{prefix}_emails_{timestamp}.csv"
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Company Name', 'Industry', 'Primary Location', 'Company Size',
                'Key Focus Areas', 'Has Mission Statement', 
                'Email', 'Phone', 'Website URL', 
                'Subject Line', 'Personalization Score'
            ])
            
            for result in results:
                if result['success'] and result['email']:
                    analysis = result['analysis']
                    email_data = result['email']
                    factors = email_data['personalization_factors']
                    contact = analysis['contact_info']
                    
                    # Extract categorization data
                    company_name = factors.get('company_name', 'Unknown')
                    industry = factors.get('industry', 'Unclassified')
                    location = factors.get('location', 'Unknown')
                    
                    # Infer company size from entity count
                    entity_count = factors.get('entities_found', 0)
                    if entity_count > 15:
                        company_size = 'Large'
                    elif entity_count > 8:
                        company_size = 'Medium'
                    elif entity_count > 3:
                        company_size = 'Small'
                    else:
                        company_size = 'Unknown'
                    
                    # Get top 3 focus areas
                    keywords = factors.get('keywords', [])
                    key_focus = ', '.join(keywords[:3]) if keywords else 'N/A'
                    
                    # Has mission statement
                    has_mission = 'Yes' if factors.get('has_mission') else 'No'
                    
                    writer.writerow([
                        company_name,
                        industry.title(),
                        location,
                        company_size,
                        key_focus,
                        has_mission,
                        ', '.join(contact.get('emails', [])),
                        ', '.join(contact.get('phones', [])),
                        result['url'],
                        email_data['subject'],
                        self.personalizer._calculate_personalization_score(factors)
                    ])
        logger.info(f"📧 Saved emails CSV: {csv_file}")
        
        # 3. Export individual email files
        emails_dir = self.output_dir / f"{prefix}_emails_{timestamp}"
        emails_dir.mkdir(exist_ok=True)
        
        for idx, result in enumerate(results, 1):
            if result['success'] and result['email']:
                email_file = emails_dir / f"email_{idx}.txt"
                with open(email_file, 'w', encoding='utf-8') as f:
                    email_data = result['email']
                    f.write(f"To: {result['url']}\n")
                    f.write(f"Subject: {email_data['subject']}\n")
                    f.write("\n")
                    f.write(email_data['body'])
                    f.write("\n\n---\n")
                    f.write(f"Personalization Factors:\n")
                    for k, v in email_data['personalization_factors'].items():
                        f.write(f"  {k}: {v}\n")
        logger.info(f"📁 Saved individual emails: {emails_dir}/")
        
        # 4. Generate summary report
        self._generate_summary_report(results, prefix, timestamp)
    
    def _generate_summary_report(
        self,
        results: List[Dict],
        prefix: str,
        timestamp: str
    ):
        """Generate a summary report"""
        
        report_file = self.output_dir / f"{prefix}_summary_{timestamp}.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("="*80 + "\n")
            f.write("EMAIL CAMPAIGN PIPELINE - SUMMARY REPORT\n")
            f.write("="*80 + "\n\n")
            
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total URLs processed: {len(results)}\n")
            
            successful = sum(1 for r in results if r['success'])
            f.write(f"Successful: {successful}\n")
            f.write(f"Failed: {len(results) - successful}\n\n")
            
            # Statistics
            f.write("-"*80 + "\n")
            f.write("STATISTICS\n")
            f.write("-"*80 + "\n\n")
            
            total_emails = 0
            total_phones = 0
            industries = {}
            locations = {}
            
            for result in results:
                if result['success']:
                    analysis = result['analysis']
                    
                    # Count contacts
                    total_emails += len(analysis['contact_info'].get('emails', []))
                    total_phones += len(analysis['contact_info'].get('phones', []))
                    
                    # Count industries
                    for industry in analysis.get('industries', []):
                        industries[industry] = industries.get(industry, 0) + 1
                    
                    # Count locations
                    for loc in analysis['entities'].get('locations', [])[:1]:
                        locations[loc] = locations.get(loc, 0) + 1
            
            f.write(f"Total emails extracted: {total_emails}\n")
            f.write(f"Total phones extracted: {total_phones}\n\n")
            
            f.write("Industries detected:\n")
            for industry, count in sorted(industries.items(), key=lambda x: x[1], reverse=True):
                f.write(f"  - {industry}: {count}\n")
            
            f.write("\nTop locations:\n")
            for location, count in sorted(locations.items(), key=lambda x: x[1], reverse=True)[:5]:
                f.write(f"  - {location}: {count}\n")
            
            # Sample emails
            f.write("\n" + "-"*80 + "\n")
            f.write("SAMPLE GENERATED EMAILS\n")
            f.write("-"*80 + "\n\n")
            
            for idx, result in enumerate(results[:3], 1):  # Show first 3
                if result['success'] and result['email']:
                    f.write(f"\nExample {idx}:\n")
                    f.write(f"URL: {result['url']}\n")
                    f.write(f"Subject: {result['email']['subject']}\n\n")
                    f.write(result['email']['body'][:500] + "...\n")
                    f.write("\n" + "-"*40 + "\n")
        
        logger.info(f"📊 Saved summary report: {report_file}")


def main():
    """Main CLI interface"""
    
    parser = argparse.ArgumentParser(
        description='Complete Email Campaign Pipeline',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process a single URL
  python3 email_pipeline.py --url https://example.com
  
  # Process multiple URLs from file
  python3 email_pipeline.py --urls-file urls.txt
  
  # Customize sender info
  python3 email_pipeline.py --url https://example.com \\
    --sender-name "John Doe" \\
    --sender-company "Acme Corp" \\
    --product "our AI platform"
        """
    )
    
    parser.add_argument('--url', help='Single URL to process')
    parser.add_argument('--urls-file', help='File with URLs (one per line)')
    parser.add_argument('--sender-name', default='John Doe', help='Sender name')
    parser.add_argument('--sender-company', default='TechSolutions', help='Sender company')
    parser.add_argument('--product', default='our platform', help='Product/service name')
    parser.add_argument('--output-dir', default='output', help='Output directory')
    
    args = parser.parse_args()
    
    if not args.url and not args.urls_file:
        parser.print_help()
        return 1
    
    # Initialize pipeline
    pipeline = EmailCampaignPipeline(
        sender_name=args.sender_name,
        sender_company=args.sender_company,
        product_name=args.product,
        output_dir=args.output_dir
    )
    
    # Process URLs
    if args.url:
        urls = [args.url]
    else:
        with open(args.urls_file, 'r') as f:
            urls = [line.strip() for line in f if line.strip() and line.strip().startswith('http')]
    
    results = pipeline.process_multiple_urls(urls)
    
    # Export results
    pipeline.export_results(results, prefix="campaign")
    
    # Print summary
    print("\n" + "="*80)
    print("✅ PIPELINE COMPLETE!")
    print("="*80)
    print(f"\nProcessed: {len(results)} URLs")
    print(f"Successful: {sum(1 for r in results if r['success'])}")
    print(f"Failed: {sum(1 for r in results if not r['success'])}")
    print(f"\n📁 Check {args.output_dir}/ for all results")
    
    return 0


if __name__ == '__main__':
    exit(main())

