"""
Quotes scraper — scrapes quotes.toscrape.com with optional pagination.

Step 5 refactor: split into fetch_html (network) + parse_quotes (pure).
Step 6: add parse_next_link (pure) + max_pages opt-in loop in scrape_quotes.
Default max_pages=1 preserves the original single-page behavior.
"""

import csv
import json
from datetime import datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://quotes.toscrape.com/"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; StudentScraper/1.0)"}


def fetch_html(url=BASE_URL, headers=HEADERS, timeout=10):
    """Fetch a URL and return its HTML text. Raises on network/HTTP errors."""
    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response.text


def parse_quotes(html):
    """Parse quote blocks from HTML. PURE — no network."""
    soup = BeautifulSoup(html, "html.parser")
    quotes_data = []

    for quote_div in soup.find_all("div", class_="quote"):
        title = quote_div.find("span", class_="text").text
        author = quote_div.find("small", class_="author").text
        tags = ", ".join(tag.text for tag in quote_div.find_all("a", class_="tag"))

        link_tag = quote_div.find("a")
        if link_tag and link_tag.get("href"):
            link = link_tag["href"]
            if link.startswith("/"):
                link = "https://quotes.toscrape.com" + link
        else:
            link = ""

        quotes_data.append({
            "Title": title,
            "Author": author,
            "Tags": tags,
            "Link": link,
            "Source": "quotes.toscrape.com",
            "Date": datetime.now().strftime("%Y-%m-%d"),
        })

    return quotes_data


def parse_next_link(html):
    """Return absolute URL of the 'Next' link, or None if absent/unparseable. PURE."""
    try:
        soup = BeautifulSoup(html, "html.parser")
        next_a = soup.select_one("li.next a")
        if not next_a or not next_a.get("href"):
            return None
        return urljoin(BASE_URL, next_a["href"])
    except Exception:
        return None


def scrape_quotes(max_pages=1):
    """
    Scrape quotes, following the 'Next' link up to max_pages pages.

    Default max_pages=1 preserves original single-page behavior.
    On a network error mid-loop, prints a warning and returns quotes collected so far.
    """
    url = BASE_URL
    all_quotes = []
    pages_fetched = 0

    while url and pages_fetched < max_pages:
        try:
            html = fetch_html(url)
        except requests.exceptions.Timeout:
            print(f"Request timed out on page {pages_fetched + 1}. Stopping.")
            break
        except requests.exceptions.RequestException as e:
            print(f"Request error on page {pages_fetched + 1}: {e}. Stopping.")
            break
        except Exception as e:
            print(f"Unexpected error on page {pages_fetched + 1}: {e}. Stopping.")
            break

        all_quotes.extend(parse_quotes(html))
        pages_fetched += 1
        url = parse_next_link(html)

    if not all_quotes:
        print("No quotes collected. Nothing written.")
        return []

    with open("quotes_output.csv", "w", newline="", encoding="utf-8-sig") as f:
        fieldnames = ["Title", "Author", "Tags", "Link", "Source", "Date"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_quotes)

    print(f"Saved {len(all_quotes)} quotes from {pages_fetched} page(s) to quotes_output.csv")

    for q in all_quotes[:3]:
        print(f"- {q['Title'][:60]}... — {q['Author']}")

    return all_quotes


def save_quotes_to_json(quotes_data):
    """Write quotes list to quotes_output.json (pretty, UTF-8, no ASCII escaping)."""
    with open("quotes_output.json", "w", encoding="utf-8") as f:
        json.dump(quotes_data, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    print("=" * 60)
    print("Quotes Scraper")
    print("=" * 60)

    data = scrape_quotes()

    if data:
        save_quotes_to_json(data)
        print(f"Done. {len(data)} quotes saved to JSON.")
    else:
        print("No data to save.")

    print("=" * 60)