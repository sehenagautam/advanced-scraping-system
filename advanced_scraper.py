#!/usr/bin/env python3
"""
Advanced Web Scraper with Full Text Extraction and Intelligent Link Discovery

Features:
- Full page text extraction using trafilatura (one-shot extraction)
- Smart link discovery for contact, mission, vision, about pages
- Multi-page scraping with keyword-based navigation
- Robust error handling and rate limiting
"""

import re
import time
import requests
from typing import Dict, List, Optional, Set
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import trafilatura
from fake_useragent import UserAgent
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AdvancedWebScraper:
    """Advanced scraper with full text extraction and smart page discovery"""
    
    # Keywords for finding relevant pages
    CONTACT_KEYWORDS = ['contact', 'reach-us', 'get-in-touch', 'contactus', 'touch']
    MISSION_KEYWORDS = ['mission', 'vision', 'about', 'aboutus', 'about-us', 'who-we-are', 'our-story']
    
    def __init__(self, delay: float = 2.0):
        """
        Initialize the scraper
        
        Args:
            delay: Delay between requests in seconds (be respectful!)
        """
        self.session = requests.Session()
        self.ua = UserAgent()
        self.delay = delay
        self.visited_urls: Set[str] = set()
        
    def _get_headers(self) -> Dict[str, str]:
        """Generate realistic headers"""
        return {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def extract_full_text(self, url: str) -> Optional[str]:
        """
        Extract clean full text from page using trafilatura (one-shot extraction)
        
        Args:
            url: URL to extract text from
            
        Returns:
            Cleaned full text or None if extraction fails
        """
        try:
            logger.info(f"Extracting full text from: {url}")
            
            # Download page
            downloaded = trafilatura.fetch_url(url)
            if not downloaded:
                logger.warning(f"Failed to download: {url}")
                return None
            
            # Extract main content (trafilatura does this in one shot!)
            text = trafilatura.extract(
                downloaded,
                include_comments=False,
                include_tables=True,
                no_fallback=False,
                favor_precision=True
            )
            
            if text:
                logger.info(f"✅ Extracted {len(text)} characters from {url}")
                return text
            else:
                logger.warning(f"No text extracted from: {url}")
                return None
                
        except Exception as e:
            logger.error(f"Error extracting text from {url}: {e}")
            return None
    
    def find_links_by_keywords(
        self, 
        url: str, 
        keywords: List[str],
        max_links: int = 5
    ) -> List[str]:
        """
        Find links containing specific keywords
        
        Args:
            url: Base URL to search from
            keywords: List of keywords to match in links
            max_links: Maximum number of links to return
            
        Returns:
            List of matching URLs
        """
        try:
            logger.info(f"Searching for links with keywords: {keywords}")
            
            response = self.session.get(url, headers=self._get_headers(), timeout=15)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            found_links = []
            base_domain = urlparse(url).netloc
            
            # Find all links
            for link in soup.find_all('a', href=True):
                href = link.get('href', '').lower()
                link_text = link.get_text(strip=True).lower()
                
                # Check if any keyword matches
                for keyword in keywords:
                    if keyword in href or keyword in link_text:
                        # Build full URL
                        full_url = urljoin(url, link.get('href'))
                        
                        # Only include links from same domain
                        if urlparse(full_url).netloc == base_domain:
                            if full_url not in found_links and full_url != url:
                                found_links.append(full_url)
                                logger.info(f"  Found: {full_url} (keyword: {keyword})")
                                
                                if len(found_links) >= max_links:
                                    return found_links
            
            return found_links
            
        except Exception as e:
            logger.error(f"Error finding links: {e}")
            return []
    
    def extract_contact_info(self, text: str) -> Dict[str, List[str]]:
        """
        Extract contact information from text
        
        Args:
            text: Text to extract from
            
        Returns:
            Dict with emails, phones, and addresses
        """
        result = {
            'emails': [],
            'phones': [],
            'addresses': []
        }
        
        # Extract emails
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        for email in emails:
            email = email.lower()
            # Filter out common spam emails
            if not any(x in email for x in ['example', 'test', 'noreply', 'donotreply']):
                if email not in result['emails']:
                    result['emails'].append(email)
        
        # Extract phones (Nepal and international formats)
        phone_patterns = [
            r'\+977[-.\s]?\d{1,2}[-.\s]?\d{7,8}',  # Nepal format
            r'977[-.\s]?\d{1,2}[-.\s]?\d{7,8}',
            r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',  # Standard format
            r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}'  # (123) 456-7890
        ]
        for pattern in phone_patterns:
            phones = re.findall(pattern, text)
            for phone in phones:
                if phone not in result['phones']:
                    result['phones'].append(phone.strip())
        
        return result
    
    def scrape_website_comprehensive(
        self,
        url: str,
        scrape_contact_page: bool = True,
        scrape_mission_page: bool = True
    ) -> Dict:
        """
        Comprehensively scrape a website including multiple pages
        
        Args:
            url: Base URL to scrape
            scrape_contact_page: Whether to find and scrape contact pages
            scrape_mission_page: Whether to find and scrape mission/about pages
            
        Returns:
            Dict containing all extracted data
        """
        logger.info(f"\n{'='*80}")
        logger.info(f"🚀 Starting comprehensive scrape of: {url}")
        logger.info(f"{'='*80}")
        
        result = {
            'url': url,
            'homepage_text': None,
            'contact_page_text': None,
            'mission_page_text': None,
            'all_text': '',
            'contact_info': {
                'emails': [],
                'phones': [],
                'addresses': []
            },
            'pages_scraped': []
        }
        
        # 1. Scrape homepage
        logger.info("\n📄 Step 1: Scraping homepage...")
        homepage_text = self.extract_full_text(url)
        if homepage_text:
            result['homepage_text'] = homepage_text
            result['all_text'] += homepage_text + '\n\n'
            result['pages_scraped'].append(url)
            
            # Extract contact info from homepage
            contacts = self.extract_contact_info(homepage_text)
            result['contact_info']['emails'].extend(contacts['emails'])
            result['contact_info']['phones'].extend(contacts['phones'])
        
        time.sleep(self.delay)
        
        # 2. Find and scrape contact page
        if scrape_contact_page:
            logger.info("\n📞 Step 2: Finding contact page...")
            contact_links = self.find_links_by_keywords(url, self.CONTACT_KEYWORDS, max_links=2)
            
            for contact_url in contact_links:
                logger.info(f"  Scraping contact page: {contact_url}")
                contact_text = self.extract_full_text(contact_url)
                if contact_text:
                    result['contact_page_text'] = contact_text
                    result['all_text'] += contact_text + '\n\n'
                    result['pages_scraped'].append(contact_url)
                    
                    # Extract contact info
                    contacts = self.extract_contact_info(contact_text)
                    result['contact_info']['emails'].extend(contacts['emails'])
                    result['contact_info']['phones'].extend(contacts['phones'])
                    break  # Only scrape first contact page
                
                time.sleep(self.delay)
        
        # 3. Find and scrape mission/about page
        if scrape_mission_page:
            logger.info("\n🎯 Step 3: Finding mission/about page...")
            mission_links = self.find_links_by_keywords(url, self.MISSION_KEYWORDS, max_links=2)
            
            for mission_url in mission_links:
                logger.info(f"  Scraping mission page: {mission_url}")
                mission_text = self.extract_full_text(mission_url)
                if mission_text:
                    result['mission_page_text'] = mission_text
                    result['all_text'] += mission_text + '\n\n'
                    result['pages_scraped'].append(mission_url)
                    break  # Only scrape first mission page
                
                time.sleep(self.delay)
        
        # Deduplicate contact info
        result['contact_info']['emails'] = list(set(result['contact_info']['emails']))
        result['contact_info']['phones'] = list(set(result['contact_info']['phones']))
        
        # Summary
        logger.info(f"\n{'='*80}")
        logger.info("✅ Scraping complete!")
        logger.info(f"📊 Pages scraped: {len(result['pages_scraped'])}")
        logger.info(f"📧 Emails found: {len(result['contact_info']['emails'])}")
        logger.info(f"📞 Phones found: {len(result['contact_info']['phones'])}")
        logger.info(f"📝 Total text: {len(result['all_text'])} characters")
        logger.info(f"{'='*80}\n")
        
        return result


def demo():
    """Demo the advanced scraper"""
    scraper = AdvancedWebScraper(delay=2.0)
    
    # Example: Scrape a business website
    test_url = "https://www.ultrabyte.com.np"
    
    result = scraper.scrape_website_comprehensive(
        test_url,
        scrape_contact_page=True,
        scrape_mission_page=True
    )
    
    print("\n" + "="*80)
    print("SCRAPING RESULTS")
    print("="*80)
    print(f"\nURL: {result['url']}")
    print(f"\nPages scraped: {len(result['pages_scraped'])}")
    for page in result['pages_scraped']:
        print(f"  - {page}")
    
    print(f"\n📧 Emails: {result['contact_info']['emails']}")
    print(f"📞 Phones: {result['contact_info']['phones']}")
    
    print(f"\n📝 Homepage text (first 500 chars):")
    if result['homepage_text']:
        print(result['homepage_text'][:500] + "...")
    
    print(f"\n📝 All text length: {len(result['all_text'])} characters")


if __name__ == '__main__':
    demo()

