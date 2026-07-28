"""
tests/test_utils.py
===================
Unit tests for helper functions in :mod:`utils`.

Covers:
* :func:`validate_date` – valid, invalid, and edge-case dates
* :func:`validate_title` – empty, whitespace-only, and valid titles
* :func:`progress_bar` – boundary and normal values
* :func:`colorize` – output contains ANSI codes
* :func:`separator` – character and width
* :func:`_truncate` (via the utils module) – truncation logic
"""

from __future__ import annotations

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest

from constants import Color, Symbol
from utils import (
    _truncate,
    colorize,
    progress_bar,
    separator,
    validate_date,
    validate_title,
)


class TestValidateDate(unittest.TestCase):
    """Tests for :func:`validate_date`."""

    # --- Valid dates ---

    def test_valid_date(self):
        """A well-formed date string passes validation."""
        self.assertTrue(validate_date("2026-07-27"))

    def test_valid_date_far_future(self):
        """A far-future date is valid."""
        self.assertTrue(validate_date("2099-12-31"))

    def test_valid_date_leap_year(self):
        """29 February on a leap year is valid."""
        self.assertTrue(validate_date("2024-02-29"))

    # --- Invalid dates ---

    def test_invalid_format_slashes(self):
        """Slash-delimited dates are rejected."""
        self.assertFalse(validate_date("27/07/2026"))

    def test_invalid_format_no_separators(self):
        """Dates without separators are rejected."""
        self.assertFalse(validate_date("20260727"))

    def test_invalid_month(self):
        """Month 13 is rejected."""
        self.assertFalse(validate_date("2026-13-01"))

    def test_invalid_day(self):
        """Day 32 is rejected."""
        self.assertFalse(validate_date("2026-07-32"))

    def test_invalid_non_leap_feb_29(self):
        """29 February on a non-leap year is rejected."""
        self.assertFalse(validate_date("2023-02-29"))

    def test_empty_string(self):
        """An empty string is rejected."""
        self.assertFalse(validate_date(""))

    def test_random_string(self):
        """An arbitrary string is rejected."""
        self.assertFalse(validate_date("not-a-date"))

    def test_partial_date(self):
        """A partial date (missing day) is rejected."""
        self.assertFalse(validate_date("2026-07"))


class TestValidateTitle(unittest.TestCase):
    """Tests for :func:`validate_title`."""

    def test_valid_title(self):
        """A normal title string passes validation."""
        self.assertTrue(validate_title("My Important Task"))

    def test_single_character(self):
        """A single character title is valid."""
        self.assertTrue(validate_title("X"))

    def test_empty_string(self):
        """An empty string fails validation."""
        self.assertFalse(validate_title(""))

    def test_whitespace_only(self):
        """A whitespace-only string fails validation."""
        self.assertFalse(validate_title("   "))

    def test_title_with_leading_whitespace(self):
        """A title with leading/trailing whitespace is considered valid."""
        self.assertTrue(validate_title("  Valid Title  "))

    def test_unicode_title(self):
        """Unicode titles are supported."""
        self.assertTrue(validate_title("Aufgabe überarbeiten"))


class TestProgressBar(unittest.TestCase):
    """Tests for :func:`progress_bar`."""

    def _strip_ansi(self, text: str) -> str:
        """Remove ANSI escape codes for plain-text assertions."""
        import re
        return re.sub(r"\033\[[0-9;]*m", "", text)

    def test_zero_progress(self):
        """0 / 10 produces 0% output."""
        bar = self._strip_ansi(progress_bar(0, 10))
        self.assertIn("0.0%", bar)

    def test_full_progress(self):
        """10 / 10 produces 100% output."""
        bar = self._strip_ansi(progress_bar(10, 10))
        self.assertIn("100.0%", bar)

    def test_half_progress(self):
        """5 / 10 produces 50% output."""
        bar = self._strip_ansi(progress_bar(5, 10))
        self.assertIn("50.0%", bar)

    def test_zero_total(self):
        """Division by zero is handled: produces 0% output."""
        bar = self._strip_ansi(progress_bar(0, 0))
        self.assertIn("0.0%", bar)

    def test_over_total_capped(self):
        """Value exceeding total is capped at 100%."""
        bar = self._strip_ansi(progress_bar(15, 10))
        self.assertIn("100.0%", bar)

    def test_custom_width(self):
        """Custom width changes the bar body length."""
        bar = progress_bar(5, 10, width=20)
        self.assertIsInstance(bar, str)
        self.assertGreater(len(bar), 0)

    def test_bar_contains_brackets(self):
        """The bar string starts with '[' and contains ']'."""
        bar = self._strip_ansi(progress_bar(3, 10))
        self.assertTrue(bar.startswith("["))
        self.assertIn("]", bar)


class TestColorize(unittest.TestCase):
    """Tests for :func:`colorize`."""

    def test_contains_ansi_prefix(self):
        """Output contains at least one ANSI escape code."""
        result = colorize("hello", Color.BRIGHT_GREEN)
        self.assertIn("\033[", result)

    def test_contains_reset(self):
        """Output ends with the ANSI reset code."""
        result = colorize("hello", Color.BRIGHT_RED)
        self.assertTrue(result.endswith(Color.RESET))

    def test_contains_original_text(self):
        """Original text is preserved inside the coloured output."""
        result = colorize("TaskFlow", Color.BRIGHT_CYAN)
        self.assertIn("TaskFlow", result)

    def test_multiple_styles(self):
        """Multiple style codes are all present in the output."""
        result = colorize("bold text", Color.BOLD, Color.BRIGHT_WHITE)
        self.assertIn(Color.BOLD, result)
        self.assertIn(Color.BRIGHT_WHITE, result)


class TestSeparator(unittest.TestCase):
    """Tests for :func:`separator`."""

    def test_default_width(self):
        """Default separator has the configured display width."""
        from constants import Config
        sep = separator()
        self.assertEqual(len(sep), Config.DISPLAY_WIDTH)

    def test_custom_width(self):
        """Custom width is respected."""
        sep = separator(width=20)
        self.assertEqual(len(sep), 20)

    def test_custom_char(self):
        """Custom separator character is used."""
        sep = separator(char="=", width=10)
        self.assertEqual(sep, "=" * 10)


class TestTruncate(unittest.TestCase):
    """Tests for :func:`_truncate`."""

    def test_short_string_unchanged(self):
        """Strings within the limit are returned unchanged."""
        self.assertEqual(_truncate("Hello", 10), "Hello")

    def test_exactly_max_unchanged(self):
        """A string exactly at the limit is returned unchanged."""
        self.assertEqual(_truncate("Hello", 5), "Hello")

    def test_long_string_truncated(self):
        """Strings exceeding the limit are truncated with '…'."""
        result = _truncate("Hello World", 8)
        self.assertEqual(len(result), 8)
        self.assertTrue(result.endswith("…"))

    def test_custom_suffix(self):
        """Custom suffix is appended on truncation."""
        result = _truncate("Hello World", 8, suffix="...")
        self.assertTrue(result.endswith("..."))

    def test_empty_string(self):
        """Empty strings pass through unchanged."""
        self.assertEqual(_truncate("", 5), "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
