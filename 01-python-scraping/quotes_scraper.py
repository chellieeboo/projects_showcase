# ==========================================================
# Quotes Scraper - quotes.toscrape.com
#
# Targets a practice site with a feed-style layout
# (list of items: text, author, tags). Chosen over real
# news sites to stay compliant with Terms of Service.
#
# Skills demonstrated: requests, BeautifulSoup, error
# handling, CSV/JSON export.
# ==========================================================

import requests
from bs4 import BeautifulSoup
import csv
import json
from datetime import datetime


BASE_URL = "https://quotes.toscrape.com/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; StudentScraper/1.0)"
}


def fetch_html(url=BASE_URL, headers=HEADERS, timeout=10):
    """Fetch raw HTML for the given URL. Raises on network/HTTP errors."""
    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response.text


def parse_quotes(html):
    """Parse quote items from raw HTML. Pure function: no network calls."""
    soup = BeautifulSoup(html, "html.parser")
    quotes_data = []

    quotes = soup.find_all("div", class_="quote")

    for quote in quotes:
        title_elem = quote.find("span", class_="text")
        title = title_elem.text.strip() if title_elem else "No text found"

        author_elem = quote.find("small", class_="author")
        author = author_elem.text.strip() if author_elem else "Unknown"

        link_elem = quote.find("a")
        link = link_elem.get("href") if link_elem else "#"

        if link and not link.startswith("http"):
            link = "https://quotes.toscrape.com" + link

        tag_elements = quote.find_all("a", class_="tag")
        tags = ", ".join(tag.text.strip() for tag in tag_elements)

        quotes_data.append({
            "Title": title,
            "Author": author,
            "Tags": tags,
            "Link": link,
            "Source": "quotes.toscrape.com",
            "Date": datetime.now().strftime("%Y-%m-%d")
        })

    return quotes_data


def scrape_quotes():
    """Fetch + parse quotes, save to CSV, return the list."""
    try:
        print("Fetching data from quotes.toscrape.com...")
        html = fetch_html()
        quotes_data = parse_quotes(html)

        filename = "quotes_output.csv"
        with open(filename, "w", newline="", encoding="utf-8-sig") as file:
            fieldnames = ["Title", "Author", "Tags", "Link", "Source", "Date"]
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(quotes_data)

        print(f"Successfully scraped {len(quotes_data)} items!")
        print(f"Data saved to {filename}")

        if quotes_data:
            print("\n Top Items:")
            for i, article in enumerate(quotes_data[:3], 1):
                print(f"{i}. \"{article['Title']}\" — {article['Author']}")

        return quotes_data

    except requests.exceptions.Timeout:
        print("Connection timed out. The website might be slow.")
        return []
    except requests.exceptions.RequestException as e:
        print(f"Error fetching website: {e}")
        return []
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return []


def save_quotes_to_json(quotes_data):
    """Bonus: Save scraped data to a JSON file too"""
    if not quotes_data:
        print("No data to save to JSON")
        return

    filename = "quotes_output.json"
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(quotes_data, file, indent=2, ensure_ascii=False)

    print(f"Also saved to {filename} (JSON format)")


if __name__ == "__main__":
    print("Quotes Scraper (quotes.toscrape.com)")
    print("=" * 40)

    quotes_data = scrape_quotes()

    if quotes_data:
        save_quotes_to_json(quotes_data)

    print("\nScraping complete!")
    print("Check the CSV and JSON files for the data.")