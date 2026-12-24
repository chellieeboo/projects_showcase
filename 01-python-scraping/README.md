# Python Web Scraping Portfolio

This folder contains my Python web scraping projects that demonstrate my ability to extract data from websites.

## Projects

### 1. Book Scraper (`scraper.py`)

- **Website:** books.toscrape.com
- **Data extracted:** Book titles and prices
- **Output:** `books_output.csv`

### 2. Product Scraper (`scraper_products.py`)

- **Website:** books.toscrape.com (e-commerce demo)
- **Data extracted:** Product titles, prices (raw + numeric), ratings (word + numeric), and availability
- **Coverage:** Scrapes **all pages** of the catalog (~1000 books), not just the homepage
- **Output:** `products_output_sample.csv`

### 3. Quotes Scraper (`quotes_scraper.py`)

- **Website:** quotes.toscrape.com
- **Data extracted:** Quote text, author, tags, and author profile link
- **Output:** `quotes_output_sample.csv` and `quotes_output_sample.json` (bonus JSON export)
- **Pagination:** `scrape_quotes(max_pages=1)` scrapes 1 page by default; pass `max_pages=N` to follow the "Next" link and collect up to N pages. `parse_next_link()` is a pure function (no network) so the pagination logic is testable offline.
- **Note:** This project originally targeted BBC News, but I switched to a scraping-practice site to keep the project fully compliant with target-site Terms of Service. It still demonstrates the same "news feed" style scraping (list of items, each with a title, author/source, and metadata).

## Sample Output

**`products_output_sample.csv`**

| Title                | Price  | Rating | Availability |
| -------------------- | ------ | ------ | ------------ |
| A Light in the Attic | £51.77 | Three  | In stock     |
| Tipping the Velvet   | £53.74 | One    | In stock     |
| Sharp Objects        | £47.82 | Four   | In stock     |

**`quotes_output_sample.csv`**

| Title                                                             | Author          | Tags                                   |
| ----------------------------------------------------------------- | --------------- | -------------------------------------- |
| "The world as we have created it is a process of our thinking..." | Albert Einstein | change, deep-thoughts, thinking, world |
| "It is our choices, Harry, that show what we truly are..."        | J.K. Rowling    | abilities, choices                     |

Full sample files are included in this folder as `products_output_sample.csv`, `quotes_output_sample.csv`, and `quotes_output_sample.json`, so anyone browsing the repo can preview the results without running the code.

## Tests

The quotes scraper has a `unittest` suite covering `parse_quotes`, `parse_next_link`, and the pagination loop (with the network mocked out):

```bash
python -m unittest discover tests
```

17 tests, all pure or mock-based — they run offline and don't touch the live site.

## Design decisions

- **Pagination is opt-in.** `scrape_quotes(max_pages=1)` defaults to 1 page so the default output stays identical to the pre-pagination version (the committed `quotes_output_sample.csv` still matches byte-for-byte). Multi-page runs require an explicit `max_pages=N`.
- **Pure functions for testability.** `fetch_html()` does the network I/O and raises on error; `parse_quotes()` and `parse_next_link()` take HTML and return data with no network calls, so they can be unit-tested against saved fixtures.
- **BOM for Excel.** The CSV is written with `encoding='utf-8-sig'` so Excel opens it correctly (the `£` symbols and accented characters render properly).
- **Partial results on mid-loop error.** If a later page fails to fetch, the scraper prints a warning and returns the quotes collected so far rather than throwing everything away.
- **BOM for Excel.** The CSV is written with `encoding='utf-8-sig'` so Excel opens it correctly (the `£` symbols and accented characters render properly).
- **Partial results on mid-loop error.** If a later page fails to fetch, the scraper prints a warning and returns the quotes collected so far rather than throwing everything away.

## What I'd improve next

- Run a real (non-mock) multi-page scrape against the live site to confirm the loop end-to-end.
- Have tests write to a temp file so running the suite doesn't overwrite `quotes_output.csv`.
- Add rate limiting (`time.sleep` between requests) so the scraper is polite to the target site — that's the next step.

## What I Learned

- How to use `requests` to fetch web pages
- How to parse HTML with `BeautifulSoup`
- How to extract multiple data points (title, price, rating, availability, author, tags)
- How to handle pagination (looping through multiple pages until the last one)
- How to handle errors gracefully (timeouts, failed requests, missing data)
- How to save data to CSV and JSON files
- How to structure code for readability with comments
- How to check whether a website is safe/legal to scrape before targeting it

## How to Run

1. Install required packages:

   ```bash
   pip install requests beautifulsoup4
   ```

2. Run the scraper:

   ```bash
   python quotes_scraper.py
   ```

3. Outputs are written to `quotes_output.csv` and `quotes_output.json` in this folder. Both are gitignored; committed reference outputs are `quotes_output_sample.csv` and `quotes_output_sample.json`.
