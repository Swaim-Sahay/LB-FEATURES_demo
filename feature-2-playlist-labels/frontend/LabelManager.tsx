import * as React from "react";
import { faTags, faPlus, faTimes } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { IconProp } from "@fortawesome/fontawesome-svg-core";
import { toast } from "react-toastify";
import { ToastMsg } from "../../notifications/Notifications";
import GlobalAppContext from "../../utils/GlobalAppContext";

export type LabelManagerProps = {
  playlistMBID: string;
};

/**
 * Feature 2 — Playlist Labels (LB-1302)
 *
 * Component to add, remove, and view personal labels on a playlist.
 */
export default function LabelManager({ playlistMBID }: LabelManagerProps) {
  const { APIService, currentUser } = React.useContext(GlobalAppContext);

  const [labels, setLabels] = React.useState<string[]>([]);
  const [newLabel, setNewLabel] = React.useState("");
  const [loading, setLoading] = React.useState(false);

  // Fetch current user's labels for this playlist
  const fetchLabels = React.useCallback(async () => {
    if (!currentUser?.auth_token) return;
    try {
      const response = await fetch(
        `/1/playlist/labels`,
        {
          headers: {
            Authorization: `Token ${currentUser.auth_token}`,
          },
        }
      );
      if (response.ok) {
        const data = await response.json();
        setLabels(data.labels || []);
      }
    } catch (error) {
      // Silently fail — labels are a non-critical feature
    }
  }, [currentUser]);

  React.useEffect(() => {
    fetchLabels();
  }, [fetchLabels]);

  const addLabel = async () => {
    if (!currentUser?.auth_token || !newLabel.trim()) return;
    setLoading(true);
    try {
      const response = await fetch(
        `/1/playlist/${playlistMBID}/label`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Token ${currentUser.auth_token}`,
          },
          body: JSON.stringify({ label_name: newLabel.trim() }),
        }
      );
      if (response.ok) {
        setLabels((prev) =>
          prev.includes(newLabel.trim()) ? prev : [...prev, newLabel.trim()]
        );
        setNewLabel("");
        toast.success(
          <ToastMsg title="Label added" message={`Added label "${newLabel.trim()}"`} />,
          { toastId: "label-added" }
        );
      }
    } catch (error) {
      toast.error(
        <ToastMsg title="Error" message="Failed to add label" />,
        { toastId: "label-error" }
      );
    } finally {
      setLoading(false);
    }
  };

  const removeLabel = async (labelName: string) => {
    if (!currentUser?.auth_token) return;
    try {
      const response = await fetch(
        `/1/playlist/${playlistMBID}/label/${encodeURIComponent(labelName)}`,
        {
          method: "DELETE",
          headers: {
            Authorization: `Token ${currentUser.auth_token}`,
          },
        }
      );
      if (response.ok) {
        setLabels((prev) => prev.filter((l) => l !== labelName));
        toast.success(
          <ToastMsg title="Label removed" message={`Removed label "${labelName}"`} />,
          { toastId: "label-removed" }
        );
      }
    } catch (error) {
      toast.error(
        <ToastMsg title="Error" message="Failed to remove label" />,
        { toastId: "label-error" }
      );
    }
  };

  if (!currentUser?.auth_token) return null;

  return (
    <div className="label-manager" style={{ marginTop: "8px" }}>
      <div style={{ display: "flex", alignItems: "center", gap: "8px", marginBottom: "6px" }}>
        <FontAwesomeIcon icon={faTags as IconProp} style={{ color: "#888" }} />
        <strong style={{ fontSize: "0.85em" }}>Labels</strong>
      </div>
      <div style={{ display: "flex", flexWrap: "wrap", gap: "4px", marginBottom: "6px" }}>
        {labels.map((label) => (
          <span
            key={label}
            className="badge"
            style={{
              background: "#353070",
              color: "#fff",
              padding: "4px 8px",
              borderRadius: "12px",
              fontSize: "0.8em",
              display: "inline-flex",
              alignItems: "center",
              gap: "4px",
            }}
          >
            {label}
            <button
              type="button"
              onClick={() => removeLabel(label)}
              style={{
                background: "none",
                border: "none",
                color: "#ccc",
                cursor: "pointer",
                padding: 0,
                fontSize: "0.9em",
              }}
              aria-label={`Remove label ${label}`}
            >
              <FontAwesomeIcon icon={faTimes as IconProp} />
            </button>
          </span>
        ))}
      </div>
      <div style={{ display: "flex", gap: "4px" }}>
        <input
          type="text"
          className="form-control form-control-sm"
          placeholder="Add label…"
          value={newLabel}
          onChange={(e) => setNewLabel(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") addLabel();
          }}
          style={{ maxWidth: "180px", fontSize: "0.85em" }}
          id="label-input"
        />
        <button
          type="button"
          className="btn btn-sm btn-info"
          onClick={addLabel}
          disabled={loading || !newLabel.trim()}
        >
          <FontAwesomeIcon icon={faPlus as IconProp} />
        </button>
      </div>
    </div>
  );
}
