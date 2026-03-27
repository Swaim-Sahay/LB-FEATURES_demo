"""
Feature 4 — MusicBrainz Collections as Playlists (LB-1231, LB-961)

Fetches MusicBrainz release collections and converts them to JSPF format.
Collections are NOT stored in the ListenBrainz database — they are fetched
and converted in real-time.

Flow: User Request → LB Server → MB API → JSPF Converter → LB UI
"""

import requests


MB_API_BASE = "https://musicbrainz.org/ws/2"


def fetch_mb_collection(mbid, token):
    """Fetch a MusicBrainz collection's recordings via the MB API.

    Arguments:
        mbid: the collection's MusicBrainz mbid
        token: the user's MB OAuth bearer token

    Returns:
        Parsed JSON response from the MB API.

    Raises:
        requests.exceptions.HTTPError: if the MB API returns an error.
    """
    resp = requests.get(
        f"{MB_API_BASE}/collection/{mbid}/recordings",
        headers={"Authorization": f"Bearer {token}"},
        params={"fmt": "json", "limit": 100}
    )
    resp.raise_for_status()
    return resp.json()


def map_recordings_to_jspf(recordings):
    """Convert MusicBrainz recording objects to JSPF track format.

    Arguments:
        recordings: list of recording dicts from the MB API.

    Returns:
        A list of JSPF track dicts.
    """
    tracks = []
    for rec in recordings:
        track = {
            "title": rec.get("title", "Unknown Title"),
            "creator": (
                rec.get("artist-credit", [{}])[0].get("name", "Unknown Artist")
                if rec.get("artist-credit")
                else "Unknown Artist"
            ),
            "identifier": [f"https://musicbrainz.org/recording/{rec.get('id', '')}"],
        }
        if rec.get("length"):
            track["duration"] = rec["length"]
        tracks.append(track)
    return tracks


def build_collection_jspf(mb_data):
    """Build a full JSPF playlist dict from MB collection data.

    Arguments:
        mb_data: the full JSON response from the MB API.

    Returns:
        A JSPF-formatted dict ready for jsonify.
    """
    recordings = mb_data.get("recordings", mb_data.get("recording-list", []))

    return {
        "playlist": {
            "title": mb_data.get("name", "MusicBrainz Collection"),
            "track": map_recordings_to_jspf(recordings),
            "extension": {
                "https://musicbrainz.org/doc/jspf": {
                    "is_mb_collection": True,
                    "read_only": True
                }
            }
        }
    }
