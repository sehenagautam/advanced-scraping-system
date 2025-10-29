# Test Suite

Comprehensive test suite for the email campaign pipeline.

## Test Files

- `test_advanced_scraper.py` - Tests for web scraping functionality
- `test_entity_extractor.py` - Tests for NLP entity and keyword extraction
- `test_personalization.py` - Tests for email personalization engine
- `test_pipeline.py` - Integration tests for complete pipeline
- `run_all_tests.py` - Run all tests and generate report

## Running Tests

### Run all tests:
```bash
cd ~/Documents/brevo
python3 tests/run_all_tests.py
```

### Run specific test file:
```bash
python3 -m pytest tests/test_advanced_scraper.py -v
# or
python3 tests/test_advanced_scraper.py
```

### Run specific test class:
```bash
python3 -m unittest tests.test_personalization.TestPersonalizationEngine
```

### Run specific test method:
```bash
python3 -m unittest tests.test_personalization.TestPersonalizationEngine.test_generate_subject
```

## Test Coverage

### Advanced Scraper Tests (test_advanced_scraper.py)
- Scraper initialization
- Header generation
- Full text extraction with trafilatura
- Link finding by keywords
- Contact info extraction
- Spam email filtering
- Comprehensive scrape structure

### Entity Extractor Tests (test_entity_extractor.py)
- NLP model initialization
- Entity extraction (organizations, people, locations, products)
- Keyword extraction with KeyBERT
- Industry detection
- Mission/vision statement extraction
- Business analysis integration

### Personalization Tests (test_personalization.py)
- Engine initialization
- Company name extraction
- Subject line generation
- Opening paragraph generation
- Social proof generation
- P.S. generation
- Personalization scoring
- Complete email generation
- Personalization rules

### Pipeline Tests (test_pipeline.py)
- Pipeline initialization
- Component integration
- Single URL processing
- Multiple URL processing
- Output directory creation
- Result structure validation

## Requirements

All test dependencies are in the main requirements.txt:
```
spacy
keybert
sentence-transformers
trafilatura
beautifulsoup4
fake-useragent
requests
lxml
```

Also need SpaCy English model:
```bash
python3 -m spacy download en_core_web_sm
```

## Notes

- Some tests make real HTTP requests to example.com (reliable test site)
- Entity extraction tests require SpaCy models (downloaded on first run)
- Keyword extraction uses sentence-transformers (downloads models on first use)
- Tests use temporary directories for outputs (cleaned up automatically)

