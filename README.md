# ListenBrainz Playlist Features (GSoC 2025)

Implementation of 4 playlist features for the ListenBrainz project.

## Repository Structure

```
├── feature-1-playlist-search/    # Personal Playlist Search
│   └── frontend/
│       ├── PlaylistSearchBar.tsx  # Real-time search bar component
│       └── index.ts
│
├── feature-2-playlist-labels/    # Playlist Organizing with Labels (LB-1302)
│   ├── backend/
│   │   ├── db.py                 # Label CRUD database operations
│   │   ├── api.py                # Flask Blueprint (POST/DELETE/GET endpoints)
│   │   └── tests/test_labels.py  # Unit tests
│   └── frontend/
│       ├── LabelManager.tsx      # Label management UI component
│       └── index.ts
│
├── feature-3-track-ordering/     # Track Ordering within Playlists (LB-1374)
│   ├── backend/
│   │   ├── sorting.py            # SORT_COLUMN_MAP, get_sort_clause()
│   │   └── tests/test_sorting.py # Unit tests
│   └── frontend/
│       ├── SortByDropdown.tsx     # Sort options dropdown component
│       └── index.ts
│
├── feature-4-mb-collections/     # MusicBrainz Collections as Playlists (LB-1231, LB-961)
│   ├── backend/
│   │   ├── mb_api.py             # MB API client + JSPF converter
│   │   ├── api.py                # Flask Blueprint (GET /collection/<mbid>)
│   │   └── tests/test_mb_collections.py
│   └── frontend/
│       ├── CollectionsTab.tsx     # Read-only collection display
│       └── index.ts
│
└── integration-changes/
    └── Playlists.tsx              # Modified main playlists page (Feature 1 integrated)
```

## Feature Details

### Feature 1: Personal Playlist Search
Adds a search bar to the "Personal Playlists" section that filters playlists in real-time by title or description.

### Feature 2: Playlist Labels (LB-1302)
Enables personal labeling of playlists. Users can tag any playlist with custom labels. Labels are per-user (not global). Includes a new `user_playlist_label` database table.

**API Endpoints:**
- `POST /1/playlist/<mbid>/label` — Add a label
- `DELETE /1/playlist/<mbid>/label/<name>` — Remove a label
- `GET /1/playlist/labels` — List all user labels
- `GET /1/playlist/labels/<name>` — Get playlists by label

### Feature 3: Track Ordering (LB-1374)
Introduces a `?sort=` query parameter to the playlist API. Options: `position`, `title`, `artist`, `date_added`, `random`.

### Feature 4: MusicBrainz Collections as Playlists (LB-1231, LB-961)
Dynamically treats MusicBrainz Release Collections as ListenBrainz playlists. Collections are fetched from the MB API in real-time and converted to JSPF format — no persistence in the LB database.

**API Endpoint:**
- `GET /1/playlist/collection/<collection_mbid>` — Fetch collection as JSPF

## Tech Stack
- **Backend:** Python, Flask, SQLAlchemy, PostgreSQL/TimescaleDB
- **Frontend:** React, TypeScript, Font Awesome, react-toastify
- **Testing:** unittest (Python), mock-based tests

## Integration
These features are designed to be integrated into the [ListenBrainz Server](https://github.com/metabrainz/listenbrainz-server) codebase:
- Backend modules go under `listenbrainz/features/`
- Frontend components go under `frontend/js/src/features/`
- Blueprints are registered in `listenbrainz/webserver/__init__.py`
