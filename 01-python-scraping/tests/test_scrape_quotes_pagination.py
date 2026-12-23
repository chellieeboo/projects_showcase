"""
Tests for scrape_quotes(max_pages=N) pagination loop — mock-based, no network.

We patch quotes_scraper.fetch_html to return fixture HTML, so the loop's
control flow (how many pages, when to stop) is tested offline.
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

# Option B: make quotes_scraper importable when running `python -m unittest discover tests`
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import quotes_scraper


FIXTURE_DIR = Path(__file__).parent / "fixtures"


class TestScrapeQuotesPagination(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.page1_html = (FIXTURE_DIR / "quotes_page1.html").read_text(encoding="utf-8")
        cls.page2_html = (FIXTURE_DIR / "quotes_page2.html").read_text(encoding="utf-8")

    def test_max_pages_2_fetches_twice_returns_20(self):
        """max_pages=2 → two fetches, page1 (10) + page2 (10) = 20 quotes."""
        with patch.object(
            quotes_scraper, "fetch_html",
            side_effect=[self.page1_html, self.page2_html],
        ) as mock_fetch:
            result = quotes_scraper.scrape_quotes(max_pages=2)

        self.assertEqual(mock_fetch.call_count, 2)
        self.assertEqual(len(result), 20)

    def test_max_pages_3_stops_when_no_next_link(self):
        """max_pages=3 but page2 has no next link → loop stops after 2 pages, 20 quotes."""
        with patch.object(
            quotes_scraper, "fetch_html",
            side_effect=[self.page1_html, self.page2_html],
        ) as mock_fetch:
            result = quotes_scraper.scrape_quotes(max_pages=3)

        self.assertEqual(mock_fetch.call_count, 2)
        self.assertEqual(len(result), 20)

    def test_default_max_pages_1_fetches_once_returns_10(self):
        """Default max_pages=1 → single fetch, 10 quotes (original behavior)."""
        with patch.object(
            quotes_scraper, "fetch_html",
            return_value=self.page1_html,
        ) as mock_fetch:
            result = quotes_scraper.scrape_quotes()

        self.assertEqual(mock_fetch.call_count, 1)
        self.assertEqual(len(result), 10)


if __name__ == "__main__":
    unittest.main()