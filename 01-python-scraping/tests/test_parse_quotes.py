"""
Unit tests for quotes_scraper.parse_quotes().

parse_quotes() is a PURE function: it takes HTML as a string and returns
a list of quote dicts. No network calls. That is why we can test it
against a saved fixture (tests/fixtures/quotes_page1.html) instead of
hitting quotes.toscrape.com on every test run.

Run from 01-python-scraping/:
    python -m unittest discover tests

Or directly:
    python tests/test_parse_quotes.py
"""

import os
import re
import sys
import unittest

# --- sys.path setup (Option B) -------------------------------------------
# When running `python -m unittest discover tests` from 01-python-scraping/,
# Python adds the tests/ folder to sys.path, NOT its parent. That means
# `from quotes_scraper import parse_quotes` would raise ModuleNotFoundError.
# We prepend the parent folder (01-python-scraping/) so the import works
# regardless of how this file is invoked.
_HERE = os.path.dirname(os.path.abspath(__file__))
_PARENT = os.path.dirname(_HERE)
if _PARENT not in sys.path:
    sys.path.insert(0, _PARENT)
# -------------------------------------------------------------------------

from quotes_scraper import parse_quotes  # noqa: E402


FIXTURE_PATH = os.path.join(_HERE, "fixtures", "quotes_page1.html")

EXPECTED_KEYS = {"Title", "Author", "Tags", "Link", "Source", "Date"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _load_fixture():
    """Read the saved page-1 HTML fixture and return it as a string."""
    with open(FIXTURE_PATH, "r", encoding="utf-8") as f:
        return f.read()


class TestParseQuotes(unittest.TestCase):
    """Tests for parse_quotes(). All tests use the saved fixture — no network."""

    @classmethod
    def setUpClass(cls):
        """Parse the fixture ONCE, reuse the result across all tests."""
        cls.html = _load_fixture()
        cls.quotes = parse_quotes(cls.html)

    # --- Test 1 ----------------------------------------------------------
    def test_returns_list_of_ten_dicts(self):
        """parse_quotes() on page 1 should return 10 quote dicts."""
        self.assertIsInstance(self.quotes, list)
        self.assertEqual(len(self.quotes), 10)
        for q in self.quotes:
            self.assertIsInstance(q, dict)

    # --- Test 2 ----------------------------------------------------------
    def test_each_dict_has_exactly_six_keys(self):
        """Every quote dict must have exactly the 6 expected keys."""
        for q in self.quotes:
            self.assertEqual(set(q.keys()), EXPECTED_KEYS)

    # --- Test 3 ----------------------------------------------------------
    def test_first_quote_author_is_einstein(self):
        """
        Page 1 of quotes.toscrape.com starts with Albert Einstein.
        If this fails, inspect the fixture — do NOT edit the scraper.
        """
        self.assertEqual(self.quotes[0]["Author"], "Albert Einstein")

       # --- Test 4 ----------------------------------------------------------
    def test_tags_is_comma_joined_string(self):
        """
        Tags must be a single string, comma-joined. The scraper joins with
        ', ' (comma + space), which is fine for a CSV field — so we assert:
          - Tags is a str (not a list)
          - splitting on ',' yields tokens whose only whitespace is a single
            leading space (from the ', ' separator)
          - no token is empty
        """
        for q in self.quotes:
            self.assertIsInstance(q["Tags"], str)
            self.assertNotEqual(q["Tags"], "")
            for tag in q["Tags"].split(","):
                # Allow at most one leading space (from ", " join); no trailing.
                self.assertEqual(tag, " " + tag.lstrip() if tag.startswith(" ") else tag)
                self.assertTrue(tag.strip(), f"Empty tag in: {q['Tags']!r}")
    # --- Test 5 ----------------------------------------------------------
    def test_link_starts_with_absolute_quotes_host(self):
        """Every Link must be absolute and point at quotes.toscrape.com."""
        for q in self.quotes:
            self.assertTrue(
                q["Link"].startswith("https://quotes.toscrape.com"),
                f"Link is not absolute: {q['Link']!r}",
            )

    # --- Test 6 ----------------------------------------------------------
    def test_source_is_quotes_toscrape_com(self):
        """Source must always be the literal 'quotes.toscrape.com'."""
        for q in self.quotes:
            self.assertEqual(q["Source"], "quotes.toscrape.com")

    # --- Test 7 ----------------------------------------------------------
    def test_date_matches_yyyy_mm_dd(self):
        """
        Date is generated at parse time via datetime.now().strftime('%Y-%m-%d'),
        so we assert the FORMAT (regex), not a hardcoded value.
        """
        for q in self.quotes:
            self.assertRegex(q["Date"], DATE_RE)

    # --- Test 8 ----------------------------------------------------------
    def test_empty_html_returns_empty_list(self):
        """Empty / garbage HTML has no div.quote — must return []."""
        self.assertEqual(parse_quotes(""), [])
        self.assertEqual(parse_quotes("<html><body></body></html>"), [])
        self.assertEqual(parse_quotes("<html><body><p>not a quote</p></body></html>"), [])


if __name__ == "__main__":
    unittest.main()