"""
Page Text Extractor Module

This module provides functionality to extract readable text from web pages.
It uses trafilatura as the primary text extraction method with BeautifulSoup as fallback.
"""

import json
import sys
import time
from typing import Dict, Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
import trafilatura


class TextExtractor:
    """Extracts readable text from web pages."""
    
    def __init__(self, timeout: int = 30, user_agent: str = None):
        """
        Initialize the text extractor.
        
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
    
    def extract_text_trafilatura(self, html: str) -> str:
        """
        Extract text using trafilatura.
        
        Args:
            html: HTML content
            
        Returns:
            Extracted text
        """
        try:
            text = trafilatura.extract(html)
            return text or ""
        except Exception as e:
            print(f"Trafilatura extraction failed: {e}", file=sys.stderr)
            return ""
    
    def extract_text_beautifulsoup(self, html: str) -> str:
        """
        Extract text using BeautifulSoup as fallback.
        
        Args:
            html: HTML content
            
        Returns:
            Extracted text
        """
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text and clean it up
            text = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text
            
        except Exception as e:
            print(f"BeautifulSoup extraction failed: {e}", file=sys.stderr)
            return ""
    
    def extract_text(self, url: str) -> Dict[str, any]:
        """
        Extract text from a URL.
        
        Args:
            url: The URL to extract text from
            
        Returns:
            Dictionary containing url, text_len, and sample
        """
        # Fetch HTML
        html = self.fetch_html(url)
        if not html:
            return {
                "url": url,
                "text_len": 0,
                "sample": "",
                "error": "Failed to fetch HTML content"
            }
        
        # Try trafilatura first
        text = self.extract_text_trafilatura(html)
        
        # Fallback to BeautifulSoup if trafilatura fails or returns empty
        if not text or len(text.strip()) < 50:
            print("Trafilatura extraction failed or returned minimal text, trying BeautifulSoup fallback", file=sys.stderr)
            text = self.extract_text_beautifulsoup(html)
        
        # Clean up the text
        text = text.strip()
        
        # Get sample (first 200 characters)
        sample = text[:200] + "..." if len(text) > 200 else text
        
        return {
            "url": url,
            "text_len": len(text),
            "sample": sample
        }


def main():
    """CLI entry point for the text extractor."""
    if len(sys.argv) != 2:
        print("Usage: python -m scraper.extract_text <url>", file=sys.stderr)
        sys.exit(1)
    
    url = sys.argv[1]
    extractor = TextExtractor()
    
    result = extractor.extract_text(url)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
