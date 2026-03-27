"""
Feature 4 — MusicBrainz Collections as Playlists (LB-1231, LB-961)

Flask API endpoint for fetching a MusicBrainz collection as a JSPF playlist.
"""

import requests
from flask import Blueprint, jsonify, current_app

from listenbrainz.features.mb_collections.mb_api import fetch_mb_collection, build_collection_jspf
from listenbrainz.webserver.decorators import crossdomain, api_listenstore_needed
from listenbrainz.webserver.errors import APIInternalServerError, APIError
from listenbrainz.webserver.views.api_tools import log_raise_400, is_valid_uuid, validate_auth_header
from brainzutils.ratelimit import ratelimit

mb_collections_bp = Blueprint('mb_collections_v1', __name__)


@mb_collections_bp.get("/collection/<collection_mbid>")
@crossdomain
@ratelimit()
@api_listenstore_needed
def get_mb_collection(collection_mbid):
    """
    Fetch a MusicBrainz collection and return it as a JSPF playlist.

    The collection is fetched from MusicBrainz in real-time and converted
    to JSPF format. Collections are NOT stored in the ListenBrainz database.

    :param collection_mbid: The MusicBrainz collection mbid.
    :reqheader Authorization: Token <user token>
    :statuscode 200: Yay, you have data!
    :statuscode 401: invalid authorization. See error message for details.
    :resheader Content-Type: *application/json*
    """
    user = validate_auth_header()

    if not is_valid_uuid(collection_mbid):
        log_raise_400("Provided collection ID is invalid.")

    try:
        mb_data = fetch_mb_collection(collection_mbid, user.get("mb_token", ""))
    except requests.exceptions.HTTPError as e:
        raise APIError(
            f"Failed to fetch collection from MusicBrainz: {e.response.reason}",
            e.response.status_code
        )
    except Exception as e:
        current_app.logger.error("Error fetching MB collection: {}".format(e))
        raise APIInternalServerError("Failed to fetch MusicBrainz collection.")

    jspf = build_collection_jspf(mb_data)
    return jsonify(jspf)
