import * as React from "react";
import { faSort } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { IconProp } from "@fortawesome/fontawesome-svg-core";

export type SortOption = "position" | "title" | "artist" | "date_added" | "random";

export type SortByDropdownProps = {
  currentSort: SortOption;
  onSortChange: (sort: SortOption) => void;
};

const SORT_LABELS: Record<SortOption, string> = {
  position: "Default Order",
  title: "Track Title (A-Z)",
  artist: "Artist Name (A-Z)",
  date_added: "Date Added (Newest)",
  random: "Shuffle",
};

/**
 * Feature 3 — Track Ordering (LB-1374)
 *
 * Dropdown to let users pick how tracks within a playlist are sorted.
 */
export default function SortByDropdown({
  currentSort,
  onSortChange,
}: SortByDropdownProps) {
  return (
    <div
      className="track-sort-controls"
      style={{ display: "flex", alignItems: "center", gap: "8px" }}
    >
      <FontAwesomeIcon icon={faSort as IconProp} style={{ color: "#888" }} />
      <label htmlFor="track-sort-by" style={{ margin: 0, fontSize: "0.9em" }}>
        Sort tracks:
      </label>
      <select
        id="track-sort-by"
        value={currentSort}
        onChange={(e) => onSortChange(e.target.value as SortOption)}
        className="form-select form-select-sm"
        style={{ width: "180px" }}
      >
        {(Object.keys(SORT_LABELS) as SortOption[]).map((option) => (
          <option key={option} value={option}>
            {SORT_LABELS[option]}
          </option>
        ))}
      </select>
    </div>
  );
}
