"""
Feature 2 — Playlist Labels (LB-1302)

Database operations for personal playlist labels.
Labels are per-user, meaning each user can tag any visible playlist
with their own labels independently.
"""

from sqlalchemy import text


def add_label(ts_conn, playlist_mbid, user_id, label_name):
    """Add a label to a playlist for a specific user.

    Arguments:
        ts_conn: timescale database connection
        playlist_mbid: the mbid of the playlist
        user_id: the user id
        label_name: the label name to add
    """
    query = text("""
        INSERT INTO playlist.user_playlist_label (playlist_id, user_id, label_name)
        SELECT id, :user_id, :label_name FROM playlist.playlist WHERE mbid = :mbid
        ON CONFLICT DO NOTHING
    """)
    ts_conn.execute(query, {"mbid": playlist_mbid, "user_id": user_id, "label_name": label_name})
    ts_conn.commit()


def remove_label(ts_conn, playlist_mbid, user_id, label_name):
    """Remove a label from a playlist for a specific user.

    Arguments:
        ts_conn: timescale database connection
        playlist_mbid: the mbid of the playlist
        user_id: the user id
        label_name: the label name to remove
    """
    query = text("""
        DELETE FROM playlist.user_playlist_label
         WHERE playlist_id = (SELECT id FROM playlist.playlist WHERE mbid = :mbid)
           AND user_id = :user_id
           AND label_name = :label_name
    """)
    ts_conn.execute(query, {"mbid": playlist_mbid, "user_id": user_id, "label_name": label_name})
    ts_conn.commit()


def get_playlists_by_label(db_conn, ts_conn, user_id, label_name):
    """Get all playlists that have a specific label for a user.

    Arguments:
        db_conn: database connection
        ts_conn: timescale database connection
        user_id: the user id
        label_name: the label name to filter by

    Returns:
        A list of Playlist objects
    """
    from listenbrainz.db.playlist import _playlist_resultset_to_model

    query = text("""
        SELECT pl.id
             , pl.mbid
             , pl.creator_id
             , pl.name
             , pl.description
             , pl.public
             , pl.created
             , pl.last_updated
             , pl.copied_from_id
             , pl.created_for_id
             , pl.additional_metadata
             , copy.mbid as copied_from_mbid
          FROM playlist.playlist AS pl
     LEFT JOIN playlist.playlist AS copy
            ON pl.copied_from_id = copy.id
          JOIN playlist.user_playlist_label AS upl
            ON pl.id = upl.playlist_id
         WHERE upl.user_id = :user_id
           AND upl.label_name = :label_name
      ORDER BY pl.created DESC
    """)
    result = ts_conn.execute(query, {"user_id": user_id, "label_name": label_name})
    playlists = _playlist_resultset_to_model(db_conn, ts_conn, result, False)
    return playlists


def get_labels_for_user(ts_conn, user_id):
    """Get all unique labels for a user.

    Arguments:
        ts_conn: timescale database connection
        user_id: the user id

    Returns:
        A list of label name strings
    """
    query = text("""
        SELECT DISTINCT label_name
          FROM playlist.user_playlist_label
         WHERE user_id = :user_id
      ORDER BY label_name
    """)
    result = ts_conn.execute(query, {"user_id": user_id})
    return [row[0] for row in result.fetchall()]
