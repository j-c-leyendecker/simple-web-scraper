# Simple Web Scraper

A Python web scraper that uses only the standard library to extract quotes from a webpage and save them as JSON or CSV.

## How it works

1. `fetch_html()` downloads the page using `urllib.request` with a friendly User-Agent header.
2. `QuoteParser` (a subclass of `html.parser.HTMLParser`) reads the HTML and looks for `<div class="quote">` blocks. Inside each block it captures the quote text (`<span class="text">`), the author (`<small class="author">`), and any tags (`<a class="tag">`).
3. The collected quotes are written to a JSON or CSV file.

No third-party packages are required—just Python 3.

## Usage

Run the script directly with Python:

```bash
python3 scraper.py https://example.com/quotes
```

### Options

| Argument | Description |
|----------|-------------|
| `url` | The webpage to scrape (required) |
| `-o, --output` | Output filename (default: `quotes.json`) |
| `-f, --format` | Output format: `json` or `csv` (default: `json`) |

### Examples

Save as JSON:
```bash
python3 scraper.py https://example.com/quotes -o quotes.json -f json
```

Save as CSV:
```bash
python3 scraper.py https://example.com/quotes -o quotes.csv -f csv
```

## Expected HTML structure

The scraper looks for this pattern:

```html
<div class="quote">
    <span class="text">"The quote text"</span>
    <small class="author">Author Name</small>
    <div class="tags">
        <a class="tag">tag1</a>
        <a class="tag">tag2</a>
    </div>
</div>
```

If the page uses different markup, no quotes will be found.

## Requirements

- Python 3 (standard library only)
- No installation needed

## Notes

- The script sends a browser-like User-Agent header so sites are less likely to block the request.
- If the server returns an error or no quotes are found, the script prints a message and exits with code 1.
- Tags are joined with commas in CSV output.
