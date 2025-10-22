#!/usr/bin/env python3
"""
Auto Contact Scraper

A comprehensive tool for finding companies and extracting their contact information.
Searches for companies using SerpAPI or Bing Search API, then crawls their websites
to extract emails, phone numbers, and social media links.
"""

import asyncio
import json
import re
import sys
import time
from typing import Dict, List, Optional, Set
from urllib.parse import urljoin, urlparse
import os

import aiohttp
import requests
from bs4 import BeautifulSoup
import trafilatura
from tqdm import tqdm


class ContactExtractor:
    """Extracts contact information from text and HTML."""
    
    # Regex patterns for contact information
    EMAIL_PATTERN = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
    PHONE_PATTERN = re.compile(r'(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})|(?:\+?[0-9]{1,4}[-.\s]?)?[0-9]{7,15}')
    SOCIAL_PATTERNS = {
        'facebook': re.compile(r'(?:https?://)?(?:www\.)?facebook\.com/[A-Za-z0-9._-]+', re.IGNORECASE),
        'twitter': re.compile(r'(?:https?://)?(?:www\.)?twitter\.com/[A-Za-z0-9._-]+', re.IGNORECASE),
        'instagram': re.compile(r'(?:https?://)?(?:www\.)?instagram\.com/[A-Za-z0-9._-]+', re.IGNORECASE),
        'linkedin': re.compile(r'(?:https?://)?(?:www\.)?linkedin\.com/(?:company/|in/)[A-Za-z0-9._-]+', re.IGNORECASE),
        'youtube': re.compile(r'(?:https?://)?(?:www\.)?youtube\.com/(?:c/|channel/|user/)[A-Za-z0-9._-]+', re.IGNORECASE)
    }
    
    def __init__(self):
        """Initialize the contact extractor."""
        self.session = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        import ssl
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        connector = aiohttp.TCPConnector(ssl=ssl_context)
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=aiohttp.ClientTimeout(total=30),
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    def extract_emails(self, text: str) -> Set[str]:
        """Extract email addresses from text."""
        emails = set()
        for match in self.EMAIL_PATTERN.findall(text):
            emails.add(match.lower())
        return emails
    
    def extract_phones(self, text: str) -> Set[str]:
        """Extract phone numbers from text."""
        phones = set()
        for match in self.PHONE_PATTERN.findall(text):
            if isinstance(match, tuple):
                # Format as (xxx) xxx-xxxx
                phone = f"({match[0]}) {match[1]}-{match[2]}"
            else:
                phone = match
            phones.add(phone)
        return phones
    
    def extract_social_links(self, text: str) -> Set[str]:
        """Extract social media links from text."""
        social_links = set()
        for platform, pattern in self.SOCIAL_PATTERNS.items():
            for match in pattern.findall(text):
                # Normalize the link
                if not match.startswith('http'):
                    match = f'https://{match}'
                social_links.add(match.lower())
        return social_links
    
    async def fetch_page(self, url: str) -> Optional[str]:
        """Fetch a web page asynchronously."""
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    content_type = response.headers.get('content-type', '').lower()
                    if 'text/html' in content_type:
                        return await response.text()
        except Exception as e:
            print(f"Error fetching {url}: {e}", file=sys.stderr)
        return None
    
    async def extract_contact_info(self, url: str) -> Dict[str, any]:
        """Extract contact information from a URL."""
        html = await self.fetch_page(url)
        if not html:
            return {
                'url': url,
                'emails': [],
                'phones': [],
                'socials': [],
                'error': 'Failed to fetch page'
            }
        
        # Extract text using trafilatura
        try:
            text = trafilatura.extract(html)
            if not text:
                # Fallback to BeautifulSoup
                soup = BeautifulSoup(html, 'html.parser')
                for script in soup(["script", "style"]):
                    script.decompose()
                text = soup.get_text()
        except Exception:
            # Fallback to BeautifulSoup
            soup = BeautifulSoup(html, 'html.parser')
            for script in soup(["script", "style"]):
                script.decompose()
            text = soup.get_text()
        
        # Extract contact information
        emails = self.extract_emails(text)
        phones = self.extract_phones(text)
        socials = self.extract_social_links(text)
        
        return {
            'url': url,
            'emails': list(emails),
            'phones': list(phones),
            'socials': list(socials)
        }


class SearchAPI:
    """Handles search API integration."""
    
    def __init__(self, serpapi_key: Optional[str] = None, bing_key: Optional[str] = None):
        """
        Initialize search API.
        
        Args:
            serpapi_key: SerpAPI key (optional)
            bing_key: Bing Search API key (optional)
        """
        self.serpapi_key = serpapi_key
        self.bing_key = bing_key
    
    def search_companies(self, query: str, max_results: int = 20) -> List[Dict[str, str]]:
        """
        Search for companies using available APIs.
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            List of company information dictionaries
        """
        # Try SerpAPI first
        if self.serpapi_key:
            try:
                return self._search_serpapi(query, max_results)
            except Exception as e:
                print(f"SerpAPI search failed: {e}", file=sys.stderr)
        
        # Try Bing Search API
        if self.bing_key:
            try:
                return self._search_bing(query, max_results)
            except Exception as e:
                print(f"Bing search failed: {e}", file=sys.stderr)
        
        # Fallback to DuckDuckGo HTML scraping
        try:
            return self._search_duckduckgo(query, max_results)
        except Exception as e:
            print(f"DuckDuckGo search failed: {e}", file=sys.stderr)
            return []
    
    def _search_serpapi(self, query: str, max_results: int) -> List[Dict[str, str]]:
        """Search using SerpAPI."""
        url = "https://serpapi.com/search"
        params = {
            'api_key': self.serpapi_key,
            'q': query,
            'engine': 'google',
            'num': min(max_results, 100)
        }
        
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        companies = []
        for result in data.get('organic_results', [])[:max_results]:
            companies.append({
                'company': result.get('title', ''),
                'url': result.get('link', ''),
                'snippet': result.get('snippet', '')
            })
        
        return companies
    
    def _search_bing(self, query: str, max_results: int) -> List[Dict[str, str]]:
        """Search using Bing Search API."""
        url = "https://api.bing.microsoft.com/v7.0/search"
        headers = {'Ocp-Apim-Subscription-Key': self.bing_key}
        params = {'q': query, 'count': min(max_results, 50)}
        
        response = requests.get(url, headers=headers, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        companies = []
        for result in data.get('webPages', {}).get('value', [])[:max_results]:
            companies.append({
                'company': result.get('name', ''),
                'url': result.get('url', ''),
                'snippet': result.get('snippet', '')
            })
        
        return companies
    
    def _search_duckduckgo(self, query: str, max_results: int) -> List[Dict[str, str]]:
        """Search using DuckDuckGo HTML scraping."""
        url = "https://html.duckduckgo.com/html/"
        params = {'q': query}
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        companies = []
        
        for result in soup.find_all('a', class_='result__a')[:max_results]:
            title = result.get_text(strip=True)
            href = result.get('href', '')
            
            # Extract URL from DuckDuckGo redirect
            if href.startswith('/l/?uddg='):
                import urllib.parse
                href = urllib.parse.unquote(href.split('uddg=')[1].split('&')[0])
            
            companies.append({
                'company': title,
                'url': href,
                'snippet': ''
            })
        
        return companies


class AutoContactScraper:
    """Main scraper class that orchestrates the entire process."""
    
    def __init__(self, serpapi_key: Optional[str] = None, bing_key: Optional[str] = None):
        """
        Initialize the auto contact scraper.
        
        Args:
            serpapi_key: SerpAPI key (optional)
            bing_key: Bing Search API key (optional)
        """
        self.search_api = SearchAPI(serpapi_key, bing_key)
        self.contact_extractor = None
    
    async def scrape_contacts(self, query: str, max_companies: int = 20) -> List[Dict[str, any]]:
        """
        Scrape contact information for companies matching the query.
        
        Args:
            query: Search query for companies
            max_companies: Maximum number of companies to process
            
        Returns:
            List of company contact information
        """
        print(f"Searching for companies: {query}")
        
        # Search for companies
        companies = self.search_api.search_companies(query, max_companies)
        if not companies:
            print("No companies found", file=sys.stderr)
            return []
        
        print(f"Found {len(companies)} companies")
        
        # Extract contact information
        results = []
        async with ContactExtractor() as extractor:
            self.contact_extractor = extractor
            
            # Process companies with progress bar
            for company in tqdm(companies, desc="Processing companies"):
                url = company['url']
                if not url or not url.startswith(('http://', 'https://')):
                    continue
                
                try:
                    contact_info = await extractor.extract_contact_info(url)
                    contact_info['company'] = company['company']
                    results.append(contact_info)
                    
                    # Small delay to be respectful
                    await asyncio.sleep(0.5)
                    
                except Exception as e:
                    print(f"Error processing {url}: {e}", file=sys.stderr)
                    results.append({
                        'company': company['company'],
                        'url': url,
                        'emails': [],
                        'phones': [],
                        'socials': [],
                        'error': str(e)
                    })
        
        return results
    
    def save_results(self, results: List[Dict[str, any]], filename: str = 'contacts.json'):
        """Save results to JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"Results saved to {filename}")


async def main():
    """Main entry point."""
    if len(sys.argv) != 2:
        print("Usage: python auto_contact_scraper.py \"search query\"", file=sys.stderr)
        sys.exit(1)
    
    query = sys.argv[1]
    
    # Get API keys from environment variables
    serpapi_key = os.getenv('SERPAPI_KEY')
    bing_key = os.getenv('BING_SEARCH_KEY')
    
    # Initialize scraper
    scraper = AutoContactScraper(serpapi_key, bing_key)
    
    # Scrape contacts
    results = await scraper.scrape_contacts(query)
    
    if results:
        # Save results
        scraper.save_results(results)
        
        # Print summary
        total_emails = sum(len(r.get('emails', [])) for r in results)
        total_phones = sum(len(r.get('phones', [])) for r in results)
        total_socials = sum(len(r.get('socials', [])) for r in results)
        
        print(f"\nSummary:")
        print(f"Companies processed: {len(results)}")
        print(f"Total emails found: {total_emails}")
        print(f"Total phone numbers found: {total_phones}")
        print(f"Total social links found: {total_socials}")
    else:
        print("No results found", file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main())
