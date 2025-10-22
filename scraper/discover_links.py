"""
Relevant Link Discovery Module

This module crawls a homepage to discover relevant pages like contact, about, 
mission, vision, and team pages by keyword-matching URLs and anchor text.
"""

import json
import sys
import time
from typing import Dict, List, Set, Optional
from urllib.parse import urljoin, urlparse
import re

import requests
from bs4 import BeautifulSoup
from scraper.extract_text import TextExtractor


class LinkDiscoverer:
    """Discovers relevant links from a homepage."""
    
    # Keywords to look for in URLs and anchor text
    RELEVANT_KEYWORDS = {
        'contact': ['contact', 'reach', 'get-in-touch', 'connect'],
        'about': ['about', 'company', 'story', 'history'],
        'mission': ['mission', 'purpose', 'why'],
        'vision': ['vision', 'future', 'goals'],
        'team': ['team', 'staff', 'people', 'leadership', 'employees']
    }
    
    def __init__(self, timeout: int = 30, user_agent: str = None):
        """
        Initialize the link discoverer.
        
        Args:
            timeout: Request timeout in seconds (default: 30)
            user_agent: User agent string (default: standard browser user agent)
        """
        self.timeout = timeout
        self.user_agent = user_agent or (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        )
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": self.user_agent})
        self.text_extractor = TextExtractor(timeout=timeout, user_agent=user_agent)
        
        # Track visited URLs to avoid duplicates
        self.visited_urls: Set[str] = set()
    
    def fetch_html(self, url: str) -> Optional[str]:
        """
        Fetch HTML content from a URL.
        
        Args:
            url: The URL to fetch
            
        Returns:
            HTML content as string, or None if fetch failed
        """
        try:
            # Validate URL
            parsed = urlparse(url)
            if not parsed.scheme or not parsed.netloc:
                raise ValueError(f"Invalid URL: {url}")
            
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            # Check content type
            content_type = response.headers.get('content-type', '').lower()
            if 'text/html' not in content_type:
                raise ValueError(f"URL does not return HTML content: {content_type}")
            
            return response.text
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching URL {url}: {e}", file=sys.stderr)
            return None
        except Exception as e:
            print(f"Error processing URL {url}: {e}", file=sys.stderr)
            return None
    
    def extract_links(self, html: str, base_url: str) -> List[Dict[str, str]]:
        """
        Extract all links from HTML content.
        
        Args:
            html: HTML content
            base_url: Base URL for resolving relative links
            
        Returns:
            List of dictionaries with 'url', 'text', and 'title' keys
        """
        try:
            soup = BeautifulSoup(html, 'html.parser')
            links = []
            
            for link in soup.find_all('a', href=True):
                href = link.get('href')
                text = link.get_text(strip=True)
                title = link.get('title', '')
                
                # Skip empty links
                if not href or not text:
                    continue
                
                # Resolve relative URLs
                full_url = urljoin(base_url, href)
                
                # Clean up the URL
                parsed = urlparse(full_url)
                if parsed.fragment:  # Remove fragments
                    full_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
                    if parsed.query:
                        full_url += f"?{parsed.query}"
                
                links.append({
                    'url': full_url,
                    'text': text,
                    'title': title
                })
            
            return links
            
        except Exception as e:
            print(f"Error extracting links: {e}", file=sys.stderr)
            return []
    
    def is_relevant_link(self, url: str, text: str, title: str = '') -> Optional[str]:
        """
        Check if a link is relevant based on URL and anchor text.
        
        Args:
            url: The link URL
            text: The anchor text
            title: The link title attribute
            
        Returns:
            The category if relevant, None otherwise
        """
        # Combine all text for matching
        combined_text = f"{url} {text} {title}".lower()
        
        # Check each category
        for category, keywords in self.RELEVANT_KEYWORDS.items():
            for keyword in keywords:
                if keyword in combined_text:
                    return category
        
        return None
    
    def discover_relevant_links(self, homepage_url: str) -> Dict[str, any]:
        """
        Discover relevant links from a homepage.
        
        Args:
            homepage_url: The homepage URL to crawl
            
        Returns:
            Dictionary with discovered links and page texts
        """
        print(f"Discovering relevant links from: {homepage_url}", file=sys.stderr)
        
        # Fetch homepage HTML
        homepage_html = self.fetch_html(homepage_url)
        if not homepage_html:
            return {
                "url": homepage_url,
                "discovered_links": [],
                "page_texts": {},
                "error": "Failed to fetch homepage"
            }
        
        # Extract all links
        all_links = self.extract_links(homepage_html, homepage_url)
        print(f"Found {len(all_links)} total links", file=sys.stderr)
        
        # Find relevant links
        relevant_links = []
        for link in all_links:
            category = self.is_relevant_link(link['url'], link['text'], link['title'])
            if category:
                relevant_links.append({
                    'url': link['url'],
                    'text': link['text'],
                    'title': link['title'],
                    'category': category
                })
        
        print(f"Found {len(relevant_links)} relevant links", file=sys.stderr)
        
        # Extract text from relevant pages
        page_texts = {}
        for link in relevant_links:
            url = link['url']
            
            # Skip if already visited
            if url in self.visited_urls:
                continue
            
            self.visited_urls.add(url)
            
            print(f"Extracting text from: {url}", file=sys.stderr)
            
            # Extract text using the existing text extractor
            text_result = self.text_extractor.extract_text(url)
            
            if 'error' not in text_result:
                page_texts[url] = {
                    'text_len': text_result['text_len'],
                    'sample': text_result['sample']
                }
            else:
                print(f"Failed to extract text from {url}: {text_result.get('error', 'Unknown error')}", file=sys.stderr)
                page_texts[url] = {
                    'text_len': 0,
                    'sample': '',
                    'error': text_result.get('error', 'Unknown error')
                }
            
            # Add small delay to be respectful
            time.sleep(0.5)
        
        return {
            "url": homepage_url,
            "discovered_links": relevant_links,
            "page_texts": page_texts
        }


def main():
    """CLI entry point for the link discoverer."""
    if len(sys.argv) != 2:
        print("Usage: python -m scraper.discover_links <homepage_url>", file=sys.stderr)
        sys.exit(1)
    
    homepage_url = sys.argv[1]
    discoverer = LinkDiscoverer()
    
    result = discoverer.discover_relevant_links(homepage_url)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
