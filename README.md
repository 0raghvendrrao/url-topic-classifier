# URL Topic Classifier

Extract relevant topics from web pages.

## Usage

```bash
python3 main.py <url> [options]
```

### Options

- `--num-topics N`: Number of topics to extract (default: 10)
- `--max-size N`: Maximum content size in bytes (default: 5000000)
- `--verbose, -v`: Enable verbose logging

### Examples

```bash
python3 main.py https://example.com/article
python3 main.py https://example.com/article --num-topics 15
python3 main.py https://example.com/article --verbose
```

## Code Flow

1. **HTTPClient**: Fetches HTML content from the URL
2. **ContentExtractor**: Parses HTML and extracts main content (removes scripts, styles, etc.)
3. **MetadataExtractor**: Extracts keywords from title, meta tags, and headings
4. **TopicExtractor**: Extracts topics from URL path and query parameters
5. **TextCleaner**: Cleans and normalizes text
6. **TopicIdentifier**: Identifies and scores topics from all sources

## Score Logic

Topics are scored using frequency, position, and boosts:

### Phrases (multi-word topics)
```
score = frequency × position_score × length_score
```

- **frequency**: Count of how many times the phrase appears
- **position_score**: 
  - 5 if phrase appears in first 20% of text
  - 3 if phrase appears in first 50% of text
  - 1 otherwise
- **length_score**: `5 - length` (shorter phrases score higher)

### Single Words
```
score = frequency × position_score × metadata_boost × url_boost
```

- **frequency**: Count of how many times the word appears
- **position_score**: 
  - 5 if word appears in first 20% of text
  - 3 if word appears in first 50% of text
  - 1 otherwise
- **metadata_boost**: 3.0 if word appears in metadata (title/headings), else 1.0
- **url_boost**: 5.0 if word appears in URL, else 1.0

Topics are sorted by score and the top N are returned.
