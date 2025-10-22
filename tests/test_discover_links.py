"""
Tests for the discover_links module.
"""

import json
import sys
import unittest
from unittest.mock import Mock, patch, MagicMock
from io import StringIO

# Add the parent directory to the path so we can import scraper
sys.path.insert(0, '..')

from scraper.discover_links import LinkDiscoverer


class TestLinkDiscoverer(unittest.TestCase):
    """Test cases for the LinkDiscoverer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.discoverer = LinkDiscoverer(timeout=5)
    
    def test_init(self):
        """Test LinkDiscoverer initialization."""
        discoverer = LinkDiscoverer(timeout=10, user_agent="test-agent")
        self.assertEqual(discoverer.timeout, 10)
        self.assertEqual(discoverer.user_agent, "test-agent")
        self.assertIsNotNone(discoverer.session)
        self.assertIsNotNone(discoverer.text_extractor)
        self.assertEqual(len(discoverer.visited_urls), 0)
    
    def test_fetch_html_success(self):
        """Test successful HTML fetching."""
        mock_html = "<html><body><h1>Test Page</h1><p>This is a test.</p></body></html>"
        
        with patch.object(self.discoverer.session, 'get') as mock_get:
            mock_response = Mock()
            mock_response.text = mock_html
            mock_response.headers = {'content-type': 'text/html; charset=utf-8'}
            mock_response.raise_for_status.return_value = None
            mock_get.return_value = mock_response
            
            result = self.discoverer.fetch_html("https://example.com")
            
            self.assertEqual(result, mock_html)
            mock_get.assert_called_once_with("https://example.com", timeout=5)
    
    def test_fetch_html_invalid_url(self):
        """Test HTML fetching with invalid URL."""
        result = self.discoverer.fetch_html("invalid-url")
        self.assertIsNone(result)
    
    def test_fetch_html_request_exception(self):
        """Test HTML fetching with request exception."""
        with patch.object(self.discoverer.session, 'get') as mock_get:
            mock_get.side_effect = Exception("Connection error")
            
            result = self.discoverer.fetch_html("https://example.com")
            self.assertIsNone(result)
    
    def test_extract_links_success(self):
        """Test successful link extraction."""
        html = """
        <html>
            <body>
                <a href="/contact">Contact Us</a>
                <a href="https://example.com/about" title="About Page">About</a>
                <a href="#section">Section Link</a>
                <a href="mailto:test@example.com">Email</a>
            </body>
        </html>
        """
        
        result = self.discoverer.extract_links(html, "https://example.com")
        
        # Should find 4 links (including fragment and mailto)
        self.assertEqual(len(result), 4)
        
        # Check first link
        self.assertEqual(result[0]['url'], 'https://example.com/contact')
        self.assertEqual(result[0]['text'], 'Contact Us')
        self.assertEqual(result[0]['title'], '')
        
        # Check second link
        self.assertEqual(result[1]['url'], 'https://example.com/about')
        self.assertEqual(result[1]['text'], 'About')
        self.assertEqual(result[1]['title'], 'About Page')
    
    def test_extract_links_empty_html(self):
        """Test link extraction with empty HTML."""
        result = self.discoverer.extract_links("", "https://example.com")
        self.assertEqual(result, [])
    
    def test_extract_links_malformed_html(self):
        """Test link extraction with malformed HTML."""
        html = "<html><body><a href='broken'>Link</a></body></html>"
        
        # Test that normal HTML works
        result = self.discoverer.extract_links(html, "https://example.com")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['url'], 'https://example.com/broken')
        self.assertEqual(result[0]['text'], 'Link')
    
    def test_is_relevant_link_contact(self):
        """Test relevant link detection for contact pages."""
        # Test URL matching
        result = self.discoverer.is_relevant_link("/contact", "Contact Us", "")
        self.assertEqual(result, "contact")
        
        # Test text matching
        result = self.discoverer.is_relevant_link("/reach", "Get in Touch", "")
        self.assertEqual(result, "contact")
        
        # Test title matching
        result = self.discoverer.is_relevant_link("/page", "Some Link", "Connect with us")
        self.assertEqual(result, "contact")
    
    def test_is_relevant_link_about(self):
        """Test relevant link detection for about pages."""
        result = self.discoverer.is_relevant_link("/about", "About Us", "")
        self.assertEqual(result, "about")
        
        result = self.discoverer.is_relevant_link("/company", "Our Company", "")
        self.assertEqual(result, "about")
    
    def test_is_relevant_link_mission(self):
        """Test relevant link detection for mission pages."""
        result = self.discoverer.is_relevant_link("/mission", "Our Mission", "")
        self.assertEqual(result, "mission")
        
        result = self.discoverer.is_relevant_link("/purpose", "Purpose", "")
        self.assertEqual(result, "mission")
    
    def test_is_relevant_link_vision(self):
        """Test relevant link detection for vision pages."""
        result = self.discoverer.is_relevant_link("/vision", "Our Vision", "")
        self.assertEqual(result, "vision")
        
        result = self.discoverer.is_relevant_link("/future", "Future Goals", "")
        self.assertEqual(result, "vision")
    
    def test_is_relevant_link_team(self):
        """Test relevant link detection for team pages."""
        result = self.discoverer.is_relevant_link("/team", "Our Team", "")
        self.assertEqual(result, "team")
        
        result = self.discoverer.is_relevant_link("/staff", "Staff", "")
        self.assertEqual(result, "team")
        
        result = self.discoverer.is_relevant_link("/leadership", "Leadership", "")
        self.assertEqual(result, "team")
    
    def test_is_relevant_link_not_relevant(self):
        """Test that irrelevant links return None."""
        result = self.discoverer.is_relevant_link("/products", "Products", "")
        self.assertIsNone(result)
        
        result = self.discoverer.is_relevant_link("/news", "News", "")
        self.assertIsNone(result)
    
    def test_discover_relevant_links_success(self):
        """Test successful link discovery."""
        mock_html = """
        <html>
            <body>
                <a href="/contact">Contact Us</a>
                <a href="/about">About</a>
                <a href="/products">Products</a>
                <a href="/team">Our Team</a>
            </body>
        </html>
        """
        
        with patch.object(self.discoverer, 'fetch_html') as mock_fetch, \
             patch.object(self.discoverer.text_extractor, 'extract_text') as mock_extract:
            
            mock_fetch.return_value = mock_html
            mock_extract.return_value = {
                "url": "https://example.com/contact",
                "text_len": 100,
                "sample": "Contact information..."
            }
            
            result = self.discoverer.discover_relevant_links("https://example.com")
            
            self.assertEqual(result["url"], "https://example.com")
            self.assertEqual(len(result["discovered_links"]), 3)  # contact, about, team
            self.assertIn("page_texts", result)
            
            # Check that contact link was found
            contact_links = [link for link in result["discovered_links"] if link["category"] == "contact"]
            self.assertEqual(len(contact_links), 1)
            self.assertEqual(contact_links[0]["url"], "https://example.com/contact")
    
    def test_discover_relevant_links_fetch_failure(self):
        """Test link discovery with fetch failure."""
        with patch.object(self.discoverer, 'fetch_html') as mock_fetch:
            mock_fetch.return_value = None
            
            result = self.discoverer.discover_relevant_links("https://example.com")
            
            expected = {
                "url": "https://example.com",
                "discovered_links": [],
                "page_texts": {},
                "error": "Failed to fetch homepage"
            }
            self.assertEqual(result, expected)
    
    def test_discover_relevant_links_text_extraction_failure(self):
        """Test link discovery with text extraction failure."""
        mock_html = """
        <html>
            <body>
                <a href="/contact">Contact Us</a>
            </body>
        </html>
        """
        
        with patch.object(self.discoverer, 'fetch_html') as mock_fetch, \
             patch.object(self.discoverer.text_extractor, 'extract_text') as mock_extract:
            
            mock_fetch.return_value = mock_html
            mock_extract.return_value = {
                "url": "https://example.com/contact",
                "text_len": 0,
                "sample": "",
                "error": "Failed to extract text"
            }
            
            result = self.discoverer.discover_relevant_links("https://example.com")
            
            self.assertEqual(len(result["discovered_links"]), 1)
            self.assertIn("https://example.com/contact", result["page_texts"])
            self.assertIn("error", result["page_texts"]["https://example.com/contact"])
    
    def test_discover_relevant_links_duplicate_urls(self):
        """Test that duplicate URLs are handled correctly."""
        mock_html = """
        <html>
            <body>
                <a href="/contact">Contact Us</a>
                <a href="/contact">Contact</a>
            </body>
        </html>
        """
        
        with patch.object(self.discoverer, 'fetch_html') as mock_fetch, \
             patch.object(self.discoverer.text_extractor, 'extract_text') as mock_extract:
            
            mock_fetch.return_value = mock_html
            mock_extract.return_value = {
                "url": "https://example.com/contact",
                "text_len": 100,
                "sample": "Contact information..."
            }
            
            result = self.discoverer.discover_relevant_links("https://example.com")
            
            # Should only extract text once despite duplicate links
            self.assertEqual(mock_extract.call_count, 1)
            self.assertEqual(len(result["discovered_links"]), 2)  # Two links found
            self.assertEqual(len(result["page_texts"]), 1)  # But only one page text extracted


class TestCLI(unittest.TestCase):
    """Test cases for the CLI interface."""
    
    def test_cli_success(self):
        """Test successful CLI execution."""
        with patch('scraper.discover_links.LinkDiscoverer') as mock_discoverer_class:
            mock_discoverer = Mock()
            mock_discoverer_class.return_value = mock_discoverer
            mock_discoverer.discover_relevant_links.return_value = {
                "url": "https://example.com",
                "discovered_links": [
                    {"url": "https://example.com/contact", "text": "Contact", "category": "contact"}
                ],
                "page_texts": {
                    "https://example.com/contact": {"text_len": 100, "sample": "Contact info"}
                }
            }
            
            # Capture stdout
            old_stdout = sys.stdout
            sys.stdout = captured_output = StringIO()
            
            try:
                # Mock sys.argv
                with patch.object(sys, 'argv', ['discover_links.py', 'https://example.com']):
                    from scraper.discover_links import main
                    main()
                
                output = captured_output.getvalue()
                result = json.loads(output)
                
                self.assertEqual(result["url"], "https://example.com")
                self.assertEqual(len(result["discovered_links"]), 1)
                self.assertIn("page_texts", result)
                
            finally:
                sys.stdout = old_stdout
    
    def test_cli_no_url(self):
        """Test CLI with no URL argument."""
        old_stderr = sys.stderr
        sys.stderr = captured_stderr = StringIO()
        
        try:
            with patch.object(sys, 'argv', ['discover_links.py']):
                from scraper.discover_links import main
                with self.assertRaises(SystemExit):
                    main()
            
            stderr_output = captured_stderr.getvalue()
            self.assertIn("Usage:", stderr_output)
            
        finally:
            sys.stderr = old_stderr
    
    def test_cli_multiple_args(self):
        """Test CLI with multiple arguments."""
        old_stderr = sys.stderr
        sys.stderr = captured_stderr = StringIO()
        
        try:
            with patch.object(sys, 'argv', ['discover_links.py', 'https://example.com', 'extra']):
                from scraper.discover_links import main
                with self.assertRaises(SystemExit):
                    main()
            
            stderr_output = captured_stderr.getvalue()
            self.assertIn("Usage:", stderr_output)
            
        finally:
            sys.stderr = old_stderr


if __name__ == '__main__':
    unittest.main()
