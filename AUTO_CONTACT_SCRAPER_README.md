# Auto Contact Scraper

A comprehensive Python tool for automatically finding companies and extracting their contact information. The scraper searches for companies using multiple search APIs, then crawls their websites to extract emails, phone numbers, and social media links.

## Features

- **Multi-API Search**: Supports SerpAPI, Bing Search API, and DuckDuckGo fallback
- **Concurrent Crawling**: Uses aiohttp for fast, asynchronous web scraping
- **Smart Contact Extraction**: Regex patterns for emails, phones, and social links
- **Progress Tracking**: Real-time progress bar with tqdm
- **Error Handling**: Graceful handling of timeouts and network errors
- **JSON Output**: Structured results saved to contacts.json
- **SSL Support**: Handles SSL certificate issues automatically

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python auto_contact_scraper.py "furniture companies in Nepal"
```

### With API Keys (Recommended)

Set environment variables for better search results:

```bash
export SERPAPI_KEY="your_serpapi_key"
export BING_SEARCH_KEY="your_bing_key"
python auto_contact_scraper.py "restaurants in New York"
```

## API Keys

### SerpAPI (Recommended)
1. Sign up at [SerpAPI](https://serpapi.com/)
2. Get your API key
3. Set environment variable: `export SERPAPI_KEY="your_key"`

### Bing Search API
1. Get API key from [Azure Cognitive Services](https://azure.microsoft.com/en-us/services/cognitive-services/bing-web-search-api/)
2. Set environment variable: `export BING_SEARCH_KEY="your_key"`

### DuckDuckGo (Fallback)
No API key required - works automatically as fallback.

## Output Format

The scraper generates a `contacts.json` file with the following structure:

```json
[
  {
    "company": "Furniture Nepal",
    "url": "https://www.furniturenepal.com",
    "emails": ["info@furniturenepal.com", "sales@furniturenepal.com"],
    "phones": ["+977 1 4456789", "(555) 123-4567"],
    "socials": ["https://facebook.com/furniturenepal", "https://linkedin.com/company/furniturenepal"]
  }
]
```

## Contact Extraction

The scraper extracts the following types of contact information:

### Email Addresses
- Standard email format: `user@domain.com`
- Case-insensitive matching
- Deduplication of results

### Phone Numbers
- US format: `(555) 123-4567`
- International format: `+1-800-555-0199`
- Various separators: spaces, dashes, dots

### Social Media Links
- Facebook: `facebook.com/username`
- Twitter: `twitter.com/username`
- Instagram: `instagram.com/username`
- LinkedIn: `linkedin.com/company/companyname`
- YouTube: `youtube.com/channel/channelname`

## Architecture

### ContactExtractor Class
- Handles async web scraping with aiohttp
- Extracts contact information using regex patterns
- Manages SSL certificate handling
- Provides context manager for resource cleanup

### SearchAPI Class
- Integrates with multiple search providers
- Falls back gracefully between APIs
- Handles API rate limits and errors
- Returns structured company data

### AutoContactScraper Class
- Orchestrates the entire scraping process
- Manages progress tracking
- Handles result aggregation and saving
- Provides CLI interface

## Error Handling

The scraper handles various error conditions:

- **Network Timeouts**: 30-second timeout per request
- **SSL Certificate Issues**: Automatic SSL context configuration
- **API Rate Limits**: Graceful fallback between search providers
- **Invalid URLs**: Skips malformed or unreachable URLs
- **Extraction Failures**: Continues processing other companies

## Performance

- **Concurrent Processing**: Uses aiohttp for async operations
- **Respectful Crawling**: 0.5-second delay between requests
- **Progress Tracking**: Real-time progress bar
- **Memory Efficient**: Processes companies one at a time

## Examples

### Search for Local Businesses
```bash
python auto_contact_scraper.py "coffee shops in Seattle"
```

### Search for Industry-Specific Companies
```bash
python auto_contact_scraper.py "software companies in San Francisco"
```

### Search for International Companies
```bash
python auto_contact_scraper.py "manufacturing companies in Germany"
```

## Dependencies

- `aiohttp`: Async HTTP client for concurrent requests
- `requests`: Synchronous HTTP client for search APIs
- `beautifulsoup4`: HTML parsing and text extraction
- `trafilatura`: Advanced text extraction from web pages
- `tqdm`: Progress bar for user feedback

## Limitations

- **Search API Limits**: Free tiers have usage limits
- **Website Structure**: Some websites may not have easily extractable contact info
- **Rate Limiting**: Respectful crawling means slower processing
- **SSL Issues**: Some websites may have certificate problems

## Troubleshooting

### No Results Found
- Check your internet connection
- Try different search terms
- Verify API keys are set correctly
- Check if search APIs are working

### SSL Certificate Errors
- The scraper handles SSL issues automatically
- Some websites may still be unreachable

### Rate Limiting
- The scraper includes delays to be respectful
- Reduce the number of companies processed if needed

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the MIT License.
