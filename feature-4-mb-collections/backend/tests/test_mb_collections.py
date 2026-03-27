"""
Feature 4 — MusicBrainz Collections as Playlists (LB-1231, LB-961) — Unit Tests

Tests for the MB API client and JSPF converter.
"""

import unittest
from unittest.mock import patch, MagicMock
from listenbrainz.features.mb_collections.mb_api import (
    fetch_mb_collection,
    map_recordings_to_jspf,
    build_collection_jspf,
    MB_API_BASE,
)


class TestMapRecordingsToJSPF(unittest.TestCase):
    """Tests for map_recordings_to_jspf."""

    def test_empty_list(self):
        """An empty recording list produces an empty track list."""
        self.assertEqual(map_recordings_to_jspf([]), [])

    def test_single_recording(self):
        """A single recording is correctly converted."""
        recordings = [{
            "id": "e8f9b188-f819-4e43-ab0f-4bd26ce9ff56",
            "title": "Never Gonna Give You Up",
            "artist-credit": [{"name": "Rick Astley"}],
            "length": 213000,
        }]
        result = map_recordings_to_jspf(recordings)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["title"], "Never Gonna Give You Up")
        self.assertEqual(result[0]["creator"], "Rick Astley")
        self.assertEqual(result[0]["duration"], 213000)
        self.assertIn("https://musicbrainz.org/recording/e8f9b188", result[0]["identifier"][0])

    def test_missing_artist_credit(self):
        """A recording without artist-credit uses 'Unknown Artist'."""
        recordings = [{"id": "abc", "title": "Mystery Track"}]
        result = map_recordings_to_jspf(recordings)
        self.assertEqual(result[0]["creator"], "Unknown Artist")

    def test_missing_title(self):
        """A recording without a title uses 'Unknown Title'."""
        recordings = [{"id": "abc"}]
        result = map_recordings_to_jspf(recordings)
        self.assertEqual(result[0]["title"], "Unknown Title")

    def test_no_duration(self):
        """A recording without length should not have 'duration' key."""
        recordings = [{"id": "abc", "title": "Short Song"}]
        result = map_recordings_to_jspf(recordings)
        self.assertNotIn("duration", result[0])

    def test_multiple_recordings(self):
        """Multiple recordings are all converted."""
        recordings = [
            {"id": "a", "title": "Song A", "artist-credit": [{"name": "Artist A"}]},
            {"id": "b", "title": "Song B", "artist-credit": [{"name": "Artist B"}]},
            {"id": "c", "title": "Song C"},
        ]
        result = map_recordings_to_jspf(recordings)
        self.assertEqual(len(result), 3)


class TestBuildCollectionJSPF(unittest.TestCase):
    """Tests for build_collection_jspf."""

    def test_basic_structure(self):
        """The output has the expected JSPF structure."""
        mb_data = {
            "name": "My Collection",
            "recordings": [
                {"id": "abc", "title": "Test", "artist-credit": [{"name": "Me"}]}
            ],
        }
        result = build_collection_jspf(mb_data)
        self.assertIn("playlist", result)
        self.assertEqual(result["playlist"]["title"], "My Collection")
        self.assertEqual(len(result["playlist"]["track"]), 1)
        self.assertTrue(result["playlist"]["extension"]["https://musicbrainz.org/doc/jspf"]["is_mb_collection"])
        self.assertTrue(result["playlist"]["extension"]["https://musicbrainz.org/doc/jspf"]["read_only"])

    def test_fallback_title(self):
        """If the collection has no name, use the default title."""
        mb_data = {"recordings": []}
        result = build_collection_jspf(mb_data)
        self.assertEqual(result["playlist"]["title"], "MusicBrainz Collection")

    def test_recording_list_key(self):
        """Handle the alternative 'recording-list' key from older MB API responses."""
        mb_data = {
            "name": "Old Format",
            "recording-list": [
                {"id": "xyz", "title": "Old Song"}
            ],
        }
        result = build_collection_jspf(mb_data)
        self.assertEqual(len(result["playlist"]["track"]), 1)


class TestFetchMBCollection(unittest.TestCase):
    """Tests for fetch_mb_collection."""

    @patch("listenbrainz.features.mb_collections.mb_api.requests.get")
    def test_successful_fetch(self, mock_get):
        """A successful fetch returns parsed JSON."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"recordings": []}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = fetch_mb_collection("test-mbid", "test-token")
        self.assertEqual(result, {"recordings": []})
        mock_get.assert_called_once()

    @patch("listenbrainz.features.mb_collections.mb_api.requests.get")
    def test_auth_header(self, mock_get):
        """The request includes the correct Authorization header."""
        mock_response = MagicMock()
        mock_response.json.return_value = {}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        fetch_mb_collection("test-mbid", "my-token")
        call_kwargs = mock_get.call_args
        self.assertEqual(call_kwargs[1]["headers"]["Authorization"], "Bearer my-token")


if __name__ == "__main__":
    unittest.main()
