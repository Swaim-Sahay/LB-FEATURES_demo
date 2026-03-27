"""
Feature 2 — Playlist Labels (LB-1302)

Flask API endpoints for personal playlist labels.
"""

from flask import Blueprint, jsonify, request, current_app

from listenbrainz.features.playlist_labels import db as label_db
from listenbrainz.webserver import db_conn, ts_conn
from listenbrainz.webserver.decorators import crossdomain, api_listenstore_needed
from listenbrainz.webserver.errors import APIInternalServerError
from listenbrainz.webserver.views.api import serialize_playlists
from listenbrainz.webserver.views.api_tools import log_raise_400, is_valid_uuid, validate_auth_header
from brainzutils.ratelimit import ratelimit

playlist_labels_bp = Blueprint('playlist_labels_v1', __name__)


@playlist_labels_bp.post("/<playlist_mbid>/label")
@crossdomain
@ratelimit()
@api_listenstore_needed
def add_label(playlist_mbid):
    """
    Add a label to a playlist for the authenticated user.

    :reqheader Authorization: Token <user token>
    :statuscode 200: label added.
    :statuscode 400: invalid JSON sent, see error message for details.
    :statuscode 401: invalid authorization. See error message for details.
    :resheader Content-Type: *application/json*
    """
    user = validate_auth_header()

    if not is_valid_uuid(playlist_mbid):
        log_raise_400("Provided playlist ID is invalid.")

    data = request.json
    if not data or "label_name" not in data:
        log_raise_400("JSON document must contain a 'label_name' field.")

    label_name = data["label_name"]
    if not label_name or not isinstance(label_name, str):
        log_raise_400("label_name must be a non-empty string.")

    try:
        label_db.add_label(ts_conn, playlist_mbid, user["id"], label_name)
    except Exception as e:
        current_app.logger.error("Error while adding label to playlist: {}".format(e))
        raise APIInternalServerError("Failed to add label. Please try again.")

    return jsonify({"status": "ok"})


@playlist_labels_bp.delete("/<playlist_mbid>/label/<label_name>")
@crossdomain
@ratelimit()
@api_listenstore_needed
def remove_label(playlist_mbid, label_name):
    """
    Remove a label from a playlist for the authenticated user.

    :reqheader Authorization: Token <user token>
    :statuscode 200: label removed.
    :statuscode 401: invalid authorization. See error message for details.
    :resheader Content-Type: *application/json*
    """
    user = validate_auth_header()

    if not is_valid_uuid(playlist_mbid):
        log_raise_400("Provided playlist ID is invalid.")

    try:
        label_db.remove_label(ts_conn, playlist_mbid, user["id"], label_name)
    except Exception as e:
        current_app.logger.error("Error while removing label from playlist: {}".format(e))
        raise APIInternalServerError("Failed to remove label. Please try again.")

    return jsonify({"status": "ok"})


@playlist_labels_bp.get("/labels/<label_name>")
@crossdomain
@ratelimit()
@api_listenstore_needed
def get_playlists_by_label(label_name):
    """
    Get all playlists that have a specific label for the authenticated user.

    :reqheader Authorization: Token <user token>
    :statuscode 200: Yay, you have data!
    :statuscode 401: invalid authorization. See error message for details.
    :resheader Content-Type: *application/json*
    """
    user = validate_auth_header()

    playlists = label_db.get_playlists_by_label(db_conn, ts_conn, user["id"], label_name)

    return jsonify(serialize_playlists(playlists, len(playlists), len(playlists), 0))


@playlist_labels_bp.get("/labels")
@crossdomain
@ratelimit()
@api_listenstore_needed
def get_labels():
    """
    Get all unique labels for the authenticated user.

    :reqheader Authorization: Token <user token>
    :statuscode 200: Yay, you have data!
    :statuscode 401: invalid authorization. See error message for details.
    :resheader Content-Type: *application/json*
    """
    user = validate_auth_header()

    labels = label_db.get_labels_for_user(ts_conn, user["id"])

    return jsonify({"labels": labels})
