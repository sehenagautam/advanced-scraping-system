# Page Text Extractor

A Python module for extracting readable text from web pages using trafilatura with BeautifulSoup as fallback.

## Features

- **Robust text extraction**: Uses trafilatura as primary method with BeautifulSoup fallback
- **Timeout handling**: Configurable timeout for HTTP requests
- **User agent support**: Customizable user agent strings
- **Error handling**: Graceful handling of network errors and invalid URLs
- **CLI interface**: Command-line interface for easy usage
- **JSON output**: Structured output with URL, text length, and sample

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### CLI Usage

```bash
python -m scraper.extract_text <url>
```

Example:
```bash
python -m scraper.extract_text https://example.com
```

Output:
```json
{
  "url": "https://example.com",
  "text_len": 112,
  "sample": "This domain is for use in documentation examples..."
}
```

### Programmatic Usage

```python
from scraper.extract_text import TextExtractor

# Initialize extractor
extractor = TextExtractor(timeout=30, user_agent="MyBot/1.0")

# Extract text from URL
result = extractor.extract_text("https://example.com")
print(f"Text length: {result['text_len']}")
print(f"Sample: {result['sample']}")
```

## API Reference

### TextExtractor Class

#### `__init__(timeout=30, user_agent=None)`
Initialize the text extractor.

- `timeout` (int): Request timeout in seconds (default: 30)
- `user_agent` (str): User agent string (default: standard browser user agent)

#### `extract_text(url)`
Extract text from a URL.

- `url` (str): The URL to extract text from
- Returns: Dictionary with `url`, `text_len`, `sample`, and optionally `error`

## Testing

Run the test suite:

```bash
python -m unittest tests.test_extract_text -v
```

## Dependencies

- `requests`: HTTP library for fetching web pages
- `trafilatura`: Primary text extraction library
- `beautifulsoup4`: Fallback text extraction library
- `lxml`: XML/HTML parser (dependency of trafilatura)

## Error Handling

The module handles various error conditions:

- Invalid URLs
- Network timeouts
- Non-HTML content
- Extraction failures

When errors occur, the result includes an `error` field with details.
