"""
Feature 2 — Playlist Labels (LB-1302) — Unit Tests

Tests for the label database operations.
"""

import unittest
from unittest.mock import MagicMock, patch
from listenbrainz.features.playlist_labels import db as label_db


class TestPlaylistLabelsDB(unittest.TestCase):
    """Tests for playlist label DB functions."""

    def setUp(self):
        self.ts_conn = MagicMock()
        self.db_conn = MagicMock()

    def test_add_label(self):
        """Test that add_label executes the correct SQL and commits."""
        label_db.add_label(self.ts_conn, "test-mbid-1234", 1, "favorites")
        self.ts_conn.execute.assert_called_once()
        self.ts_conn.commit.assert_called_once()

        call_args = self.ts_conn.execute.call_args
        params = call_args[0][1]
        self.assertEqual(params["mbid"], "test-mbid-1234")
        self.assertEqual(params["user_id"], 1)
        self.assertEqual(params["label_name"], "favorites")

    def test_remove_label(self):
        """Test that remove_label executes the correct SQL and commits."""
        label_db.remove_label(self.ts_conn, "test-mbid-1234", 1, "favorites")
        self.ts_conn.execute.assert_called_once()
        self.ts_conn.commit.assert_called_once()

        call_args = self.ts_conn.execute.call_args
        params = call_args[0][1]
        self.assertEqual(params["mbid"], "test-mbid-1234")
        self.assertEqual(params["user_id"], 1)
        self.assertEqual(params["label_name"], "favorites")

    def test_get_labels_for_user(self):
        """Test that get_labels_for_user returns a list of label strings."""
        mock_result = MagicMock()
        mock_result.fetchall.return_value = [("rock",), ("jazz",), ("chill",)]
        self.ts_conn.execute.return_value = mock_result

        labels = label_db.get_labels_for_user(self.ts_conn, 1)

        self.assertEqual(labels, ["rock", "jazz", "chill"])
        self.ts_conn.execute.assert_called_once()

    def test_get_playlists_by_label(self):
        """Test that get_playlists_by_label queries the correct tables."""
        with patch("listenbrainz.db.playlist._playlist_resultset_to_model") as mock_fn:
            mock_fn.return_value = ["playlist1", "playlist2"]
            result = label_db.get_playlists_by_label(self.db_conn, self.ts_conn, 1, "rock")

            self.ts_conn.execute.assert_called_once()
            mock_fn.assert_called_once()


if __name__ == "__main__":
    unittest.main()
