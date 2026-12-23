"""
Tests for parse_next_link() — pure function, no network.
"""

import sys
import unittest
from pathlib import Path

# Option B: make quotes_scraper importable when running `python -m unittest discover tests`
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from quotes_scraper import parse_next_link


FIXTURE_DIR = Path(__file__).parent / "fixtures"


class TestParseNextLink(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.page1_html = (FIXTURE_DIR / "quotes_page1.html").read_text(encoding="utf-8")

    def test_returns_page2_url(self):
        """Page1 fixture has a Next link pointing to /page/2/."""
        self.assertEqual(
            parse_next_link(self.page1_html),
            "https://quotes.toscrape.com/page/2/",
        )

    def test_returns_string_or_none(self):
        """Result on the fixture is a str, not None."""
        result = parse_next_link(self.page1_html)
        self.assertIsInstance(result, str)

    def test_garbage_html_returns_none(self):
        self.assertIsNone(parse_next_link("<html></html>"))

    def test_empty_string_returns_none(self):
        self.assertIsNone(parse_next_link(""))

    def test_no_next_li_returns_none(self):
        """HTML with quotes but no <li class='next'> → None."""
        html = (
            '<html><body><div class="quote">'
            '<span class="text">hi</span>'
            '<small class="author">me</small>'
            "</div></body></html>"
        )
        self.assertIsNone(parse_next_link(html))

    def test_absolute_href_preserved(self):
        """An already-absolute Next href should not be mangled by urljoin."""
        html = '<li class="next"><a href="https://example.com/x">Next</a></li>'
        self.assertEqual(parse_next_link(html), "https://example.com/x")


if __name__ == "__main__":
    unittest.main()