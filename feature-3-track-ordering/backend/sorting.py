"""
Feature 3 — Track Ordering (LB-1374)

Provides sort-column resolution for ordering tracks within a playlist.
Supported sort options: position, title, artist, date_added, random.
"""

# Mapping from user-facing sort option → SQL column expression
SORT_COLUMN_MAP = {
    "position":   "pr.position",
    "title":      "data->>'title'",
    "artist":     "data->'creator'->>'\\''identifier\\'''",
    "date_added": "pr.created",
    "random":     "RANDOM()"
}

# Valid sort options that the API will accept
VALID_SORT_OPTIONS = tuple(SORT_COLUMN_MAP.keys())


def get_sort_clause(sort_by: str) -> str:
    """Resolve a sort option string to a safe SQL ORDER BY expression.

    Arguments:
        sort_by: one of the VALID_SORT_OPTIONS strings.

    Returns:
        A SQL column expression string for use in ORDER BY.
        Falls back to "pr.position" if sort_by is invalid.
    """
    return SORT_COLUMN_MAP.get(sort_by, "pr.position")
