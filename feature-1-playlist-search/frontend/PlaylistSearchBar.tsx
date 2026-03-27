import * as React from "react";
import { faSearch, faTimes } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { IconProp } from "@fortawesome/fontawesome-svg-core";

export type PlaylistSearchBarProps = {
  playlists: JSPFPlaylist[];
  onFilter: (filtered: JSPFPlaylist[]) => void;
};

/**
 * Feature 1 — Personal Playlist Search (GSoC 2025)
 *
 * A search bar that filters a list of playlists in real-time by title
 * or description using case-insensitive substring matching.
 */
export default function PlaylistSearchBar({
  playlists,
  onFilter,
}: PlaylistSearchBarProps) {
  const [query, setQuery] = React.useState("");

  const handleChange = React.useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const value = e.target.value;
      setQuery(value);

      if (!value.trim()) {
        onFilter(playlists);
        return;
      }

      const lowerQuery = value.toLowerCase();
      const filtered = playlists.filter((pl) => {
        const titleMatch = pl.title?.toLowerCase().includes(lowerQuery);
        const descMatch = pl.annotation?.toLowerCase().includes(lowerQuery);
        return titleMatch || descMatch;
      });
      onFilter(filtered);
    },
    [playlists, onFilter]
  );

  const handleClear = React.useCallback(() => {
    setQuery("");
    onFilter(playlists);
  }, [playlists, onFilter]);

  return (
    <div className="playlist-search-bar" style={{ position: "relative" }}>
      <FontAwesomeIcon
        icon={faSearch as IconProp}
        style={{
          position: "absolute",
          left: "12px",
          top: "50%",
          transform: "translateY(-50%)",
          color: "#888",
          pointerEvents: "none",
        }}
      />
      <input
        type="text"
        className="form-control"
        placeholder="Search playlists by title or description…"
        value={query}
        onChange={handleChange}
        style={{ paddingLeft: "36px", paddingRight: "36px" }}
        id="playlist-search-input"
      />
      {query && (
        <button
          type="button"
          onClick={handleClear}
          style={{
            position: "absolute",
            right: "8px",
            top: "50%",
            transform: "translateY(-50%)",
            background: "none",
            border: "none",
            cursor: "pointer",
            color: "#888",
            padding: "4px",
          }}
          aria-label="Clear search"
        >
          <FontAwesomeIcon icon={faTimes as IconProp} />
        </button>
      )}
    </div>
  );
}
