"""
Feature 3 — Track Ordering (LB-1374) — Unit Tests

Tests for sort column resolution.
"""

import unittest
from listenbrainz.features.track_ordering.sorting import (
    get_sort_clause,
    SORT_COLUMN_MAP,
    VALID_SORT_OPTIONS,
)


class TestSorting(unittest.TestCase):
    """Tests for the sorting helper."""

    def test_valid_sort_options(self):
        """All expected sort options are present."""
        expected = {"position", "title", "artist", "date_added", "random"}
        self.assertEqual(set(VALID_SORT_OPTIONS), expected)

    def test_get_sort_clause_valid_options(self):
        """get_sort_clause returns the correct SQL for each valid option."""
        self.assertEqual(get_sort_clause("position"), "pr.position")
        self.assertEqual(get_sort_clause("date_added"), "pr.created")
        self.assertEqual(get_sort_clause("random"), "RANDOM()")

    def test_get_sort_clause_invalid_fallback(self):
        """get_sort_clause falls back to pr.position for invalid input."""
        self.assertEqual(get_sort_clause("invalid_option"), "pr.position")
        self.assertEqual(get_sort_clause(""), "pr.position")
        self.assertEqual(get_sort_clause("DROP TABLE"), "pr.position")

    def test_sort_column_map_is_not_empty(self):
        """SORT_COLUMN_MAP has entries for all valid sort options."""
        for option in VALID_SORT_OPTIONS:
            self.assertIn(option, SORT_COLUMN_MAP)
            self.assertTrue(len(SORT_COLUMN_MAP[option]) > 0)


if __name__ == "__main__":
    unittest.main()
