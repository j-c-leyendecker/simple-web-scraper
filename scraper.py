#!/usr/bin/env python3
"""Simple web scraper using only the Python standard library.

Fetches a URL, extracts quote/author/tag blocks from the HTML, and saves
the results as JSON or CSV.

Expected HTML structure (example):
    <div class="quote">
        <span class="text">"The quote text"</span>
        <small class="author">Author Name</small>
        <div class="tags">
            <a class="tag">tag1</a>
            <a class="tag">tag2</a>
        </div>
    </div>
"""

import argparse
import csv
import html.parser
import json
import sys
import urllib.error
import urllib.request


class QuoteParser(html.parser.HTMLParser):
    """HTML parser that extracts quote blocks from a page."""

    def __init__(self):
        super().__init__()
        self.quotes = []
        self.current_quote = None
        self.current_field = None  # 'text', 'author', or 'tag'
        self.in_quote = False
        self.in_tags = False
        self._buffer = ""

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        classes = attributes.get("class", "").split()

        # Start of a new quote block
        if tag == "div" and "quote" in classes:
            self.in_quote = True
            self.current_quote = {"text": "", "author": "", "tags": []}
            self.in_tags = False
            return

        if not self.in_quote or self.current_quote is None:
            return

        # Inside a quote block, look for the fields we care about
        if tag == "span" and "text" in classes:
            self.current_field = "text"
            self._buffer = ""
        elif tag == "small" and "author" in classes:
            self.current_field = "author"
            self._buffer = ""
        elif tag == "div" and "tags" in classes:
            self.in_tags = True
        elif tag == "a" and "tag" in classes and self.in_tags:
            self.current_field = "tag"
            self._buffer = ""

    def handle_data(self, data):
        if self.current_field:
            self._buffer += data

    def handle_endtag(self, tag):
        if tag == "div":
            if self.in_tags:
                # Closing the inner <div class="tags">
                self.in_tags = False
            elif self.in_quote:
                # Closing the outer <div class="quote">
                if self.current_quote:
                    self.quotes.append(self.current_quote)
                    self.current_quote = None
                self.in_quote = False
            return

        if not self.in_quote or self.current_quote is None:
            return

        if self.current_field == "text" and tag == "span":
            self.current_quote["text"] = self._buffer.strip()
            self.current_field = None
            self._buffer = ""
        elif self.current_field == "author" and tag == "small":
            self.current_quote["author"] = self._buffer.strip()
            self.current_field = None
            self._buffer = ""
        elif self.current_field == "tag" and tag == "a":
            if self._buffer.strip():
                self.current_quote["tags"].append(self._buffer.strip())
            self.current_field = None
            self._buffer = ""


def fetch_html(url):
    """Fetch the HTML content of a URL using urllib.request."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; SimpleScraper/1.0)"}
        request = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(request, timeout=15) as response:
            if response.status != 200:
                print(f"Error: server returned status code {response.status}", file=sys.stderr)
                return None

            content_type = response.headers.get("Content-Type", "")
            charset = "utf-8"
            if "charset=" in content_type:
                charset = content_type.split("charset=")[-1].strip()

            html = response.read().decode(charset, errors="replace")
            return html
    except urllib.error.URLError as error:
        print(f"Error fetching URL: {error.reason}", file=sys.stderr)
        return None
    except Exception as error:  # noqa: BLE001 - show a friendly message for any failure
        print(f"Error: {error}", file=sys.stderr)
        return None


def save_json(quotes, filename):
    """Save quotes to a JSON file."""
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(quotes, file, indent=2, ensure_ascii=False)


def save_csv(quotes, filename):
    """Save quotes to a CSV file."""
    with open(filename, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["text", "author", "tags"])
        writer.writeheader()
        for quote in quotes:
            row = quote.copy()
            row["tags"] = ", ".join(quote.get("tags", []))
            writer.writerow(row)


def main():
    argument_parser = argparse.ArgumentParser(
        description="Scrape quotes from a webpage and save them as JSON or CSV."
    )
    argument_parser.add_argument("url", help="The URL of the page to scrape")
    argument_parser.add_argument(
        "-o", "--output", default="quotes.json", help="Output filename (default: quotes.json)"
    )
    argument_parser.add_argument(
        "-f",
        "--format",
        choices=["json", "csv"],
        default="json",
        help="Output format (default: json)",
    )

    args = argument_parser.parse_args()

    html = fetch_html(args.url)
    if html is None:
        sys.exit(1)

    parser = QuoteParser()
    parser.feed(html)

    if not parser.quotes:
        print("No quotes were found on the page.", file=sys.stderr)
        sys.exit(1)

    if args.format == "json":
        save_json(parser.quotes, args.output)
    else:
        save_csv(parser.quotes, args.output)

    print(f"Saved {len(parser.quotes)} quote(s) to {args.output}")


if __name__ == "__main__":
    main()
