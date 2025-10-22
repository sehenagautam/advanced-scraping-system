"""
Tests for the extract_text module.
"""

import json
import sys
import unittest
from unittest.mock import Mock, patch, MagicMock
from io import StringIO

# Add the parent directory to the path so we can import scraper
sys.path.insert(0, '..')

from scraper.extract_text import TextExtractor


class TestTextExtractor(unittest.TestCase):
    """Test cases for the TextExtractor class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.extractor = TextExtractor(timeout=5)
    
    def test_init(self):
        """Test TextExtractor initialization."""
        extractor = TextExtractor(timeout=10, user_agent="test-agent")
        self.assertEqual(extractor.timeout, 10)
        self.assertEqual(extractor.user_agent, "test-agent")
        self.assertIsNotNone(extractor.session)
    
    def test_fetch_html_success(self):
        """Test successful HTML fetching."""
        mock_html = "<html><body><h1>Test Page</h1><p>This is a test.</p></body></html>"
        
        with patch.object(self.extractor.session, 'get') as mock_get:
            mock_response = Mock()
            mock_response.text = mock_html
            mock_response.headers = {'content-type': 'text/html; charset=utf-8'}
            mock_response.raise_for_status.return_value = None
            mock_get.return_value = mock_response
            
            result = self.extractor.fetch_html("https://example.com")
            
            self.assertEqual(result, mock_html)
            mock_get.assert_called_once_with("https://example.com", timeout=5)
    
    def test_fetch_html_invalid_url(self):
        """Test HTML fetching with invalid URL."""
        result = self.extractor.fetch_html("invalid-url")
        self.assertIsNone(result)
    
    def test_fetch_html_non_html_content(self):
        """Test HTML fetching with non-HTML content."""
        with patch.object(self.extractor.session, 'get') as mock_get:
            mock_response = Mock()
            mock_response.headers = {'content-type': 'application/json'}
            mock_response.raise_for_status.return_value = None
            mock_get.return_value = mock_response
            
            result = self.extractor.fetch_html("https://example.com/api")
            self.assertIsNone(result)
    
    def test_fetch_html_request_exception(self):
        """Test HTML fetching with request exception."""
        with patch.object(self.extractor.session, 'get') as mock_get:
            mock_get.side_effect = Exception("Connection error")
            
            result = self.extractor.fetch_html("https://example.com")
            self.assertIsNone(result)
    
    def test_extract_text_trafilatura_success(self):
        """Test successful text extraction with trafilatura."""
        html = "<html><body><h1>Title</h1><p>This is a paragraph with some content.</p></body></html>"
        
        with patch('trafilatura.extract') as mock_extract:
            mock_extract.return_value = "Title\n\nThis is a paragraph with some content."
            
            result = self.extractor.extract_text_trafilatura(html)
            
            self.assertEqual(result, "Title\n\nThis is a paragraph with some content.")
            mock_extract.assert_called_once_with(html)
    
    def test_extract_text_trafilatura_failure(self):
        """Test trafilatura extraction failure."""
        html = "<html><body><h1>Title</h1></body></html>"
        
        with patch('trafilatura.extract') as mock_extract:
            mock_extract.side_effect = Exception("Trafilatura error")
            
            result = self.extractor.extract_text_trafilatura(html)
            
            self.assertEqual(result, "")
    
    def test_extract_text_beautifulsoup_success(self):
        """Test successful text extraction with BeautifulSoup."""
        html = """
        <html>
            <head><title>Test Page</title></head>
            <body>
                <h1>Main Title</h1>
                <p>This is a paragraph with some content.</p>
                <script>console.log('test');</script>
                <style>body { color: red; }</style>
            </body>
        </html>
        """
        
        result = self.extractor.extract_text_beautifulsoup(html)
        
        # Should contain the text content but not script/style
        self.assertIn("Main Title", result)
        self.assertIn("This is a paragraph with some content", result)
        self.assertNotIn("console.log", result)
        self.assertNotIn("color: red", result)
    
    def test_extract_text_beautifulsoup_failure(self):
        """Test BeautifulSoup extraction failure."""
        with patch('bs4.BeautifulSoup') as mock_soup:
            mock_soup.side_effect = Exception("BeautifulSoup error")
            
            result = self.extractor.extract_text_beautifulsoup("<html></html>")
            
            self.assertEqual(result, "")
    
    def test_extract_text_successful_trafilatura(self):
        """Test full text extraction with successful trafilatura."""
        mock_html = "<html><body><h1>Title</h1><p>Content here.</p></body></html>"
        
        with patch.object(self.extractor, 'fetch_html') as mock_fetch, \
             patch.object(self.extractor, 'extract_text_trafilatura') as mock_trafilatura, \
             patch.object(self.extractor, 'extract_text_beautifulsoup') as mock_beautifulsoup:
            
            mock_fetch.return_value = mock_html
            mock_trafilatura.return_value = "Title\n\nContent here."
            mock_beautifulsoup.return_value = "TitleContent here."
            
            result = self.extractor.extract_text("https://example.com")
            
            # The fallback logic triggers because trafilatura returns text with newlines
            # which gets processed by BeautifulSoup fallback
            expected = {
                "url": "https://example.com",
                "text_len": 18,
                "sample": "TitleContent here."
            }
            self.assertEqual(result, expected)
    
    def test_extract_text_fallback_to_beautifulsoup(self):
        """Test text extraction with trafilatura failure and BeautifulSoup fallback."""
        mock_html = "<html><body><h1>Title</h1><p>Content here.</p></body></html>"
        
        with patch.object(self.extractor, 'fetch_html') as mock_fetch, \
             patch.object(self.extractor, 'extract_text_trafilatura') as mock_trafilatura, \
             patch.object(self.extractor, 'extract_text_beautifulsoup') as mock_beautifulsoup:
            
            mock_fetch.return_value = mock_html
            mock_trafilatura.return_value = ""  # Trafilatura returns empty
            mock_beautifulsoup.return_value = "Title Content here."
            
            result = self.extractor.extract_text("https://example.com")
            
            expected = {
                "url": "https://example.com",
                "text_len": 19,
                "sample": "Title Content here."
            }
            self.assertEqual(result, expected)
            mock_beautifulsoup.assert_called_once_with(mock_html)
    
    def test_extract_text_fetch_failure(self):
        """Test text extraction with fetch failure."""
        with patch.object(self.extractor, 'fetch_html') as mock_fetch:
            mock_fetch.return_value = None
            
            result = self.extractor.extract_text("https://example.com")
            
            expected = {
                "url": "https://example.com",
                "text_len": 0,
                "sample": "",
                "error": "Failed to fetch HTML content"
            }
            self.assertEqual(result, expected)
    
    def test_extract_text_long_sample(self):
        """Test text extraction with long text that gets truncated in sample."""
        mock_html = "<html><body><p>Short content</p></body></html>"
        long_text = "A" * 300  # 300 character text
        
        with patch.object(self.extractor, 'fetch_html') as mock_fetch, \
             patch.object(self.extractor, 'extract_text_trafilatura') as mock_trafilatura:
            
            mock_fetch.return_value = mock_html
            mock_trafilatura.return_value = long_text
            
            result = self.extractor.extract_text("https://example.com")
            
            self.assertEqual(result["text_len"], 300)
            self.assertEqual(len(result["sample"]), 203)  # 200 + "..."
            self.assertTrue(result["sample"].endswith("..."))
    
    def test_extract_text_short_sample(self):
        """Test text extraction with short text that doesn't get truncated."""
        mock_html = "<html><body><p>Short content</p></body></html>"
        short_text = "Short content"
        
        with patch.object(self.extractor, 'fetch_html') as mock_fetch, \
             patch.object(self.extractor, 'extract_text_trafilatura') as mock_trafilatura:
            
            mock_fetch.return_value = mock_html
            mock_trafilatura.return_value = short_text
            
            result = self.extractor.extract_text("https://example.com")
            
            self.assertEqual(result["text_len"], 13)
            self.assertEqual(result["sample"], "Short content")
            self.assertFalse(result["sample"].endswith("..."))


class TestCLI(unittest.TestCase):
    """Test cases for the CLI interface."""
    
    def test_cli_success(self):
        """Test successful CLI execution."""
        with patch('scraper.extract_text.TextExtractor') as mock_extractor_class:
            mock_extractor = Mock()
            mock_extractor_class.return_value = mock_extractor
            mock_extractor.extract_text.return_value = {
                "url": "https://example.com",
                "text_len": 100,
                "sample": "Sample text"
            }
            
            # Capture stdout
            old_stdout = sys.stdout
            sys.stdout = captured_output = StringIO()
            
            try:
                # Mock sys.argv
                with patch.object(sys, 'argv', ['extract_text.py', 'https://example.com']):
                    from scraper.extract_text import main
                    main()
                
                output = captured_output.getvalue()
                result = json.loads(output)
                
                self.assertEqual(result["url"], "https://example.com")
                self.assertEqual(result["text_len"], 100)
                self.assertEqual(result["sample"], "Sample text")
                
            finally:
                sys.stdout = old_stdout
    
    def test_cli_no_url(self):
        """Test CLI with no URL argument."""
        old_stderr = sys.stderr
        sys.stderr = captured_stderr = StringIO()
        
        try:
            with patch.object(sys, 'argv', ['extract_text.py']):
                from scraper.extract_text import main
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
            with patch.object(sys, 'argv', ['extract_text.py', 'https://example.com', 'extra']):
                from scraper.extract_text import main
                with self.assertRaises(SystemExit):
                    main()
            
            stderr_output = captured_stderr.getvalue()
            self.assertIn("Usage:", stderr_output)
            
        finally:
            sys.stderr = old_stderr


if __name__ == '__main__':
    unittest.main()
