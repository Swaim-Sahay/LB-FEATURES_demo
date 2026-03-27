import * as React from "react";
import { faDatabase, faSpinner } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { IconProp } from "@fortawesome/fontawesome-svg-core";
import { toast } from "react-toastify";
import { ToastMsg } from "../../notifications/Notifications";
import GlobalAppContext from "../../utils/GlobalAppContext";

export type CollectionsTabProps = {
  collectionMBID?: string;
};

/**
 * Feature 4 — MusicBrainz Collections as Playlists (LB-1231, LB-961)
 *
 * Fetches a MusicBrainz collection on-the-fly and displays it as
 * a read-only JSPF playlist.
 */
export default function CollectionsTab({ collectionMBID }: CollectionsTabProps) {
  const { currentUser } = React.useContext(GlobalAppContext);

  const [tracks, setTracks] = React.useState<JSPFTrack[]>([]);
  const [title, setTitle] = React.useState("MusicBrainz Collection");
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  const fetchCollection = React.useCallback(async (mbid: string) => {
    if (!currentUser?.auth_token) {
      setError("You must be logged in to view collections.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(
        `/1/playlist/collection/${mbid}`,
        {
          headers: {
            Authorization: `Token ${currentUser.auth_token}`,
          },
        }
      );
      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.error || "Failed to fetch collection");
      }
      const data = await response.json();
      setTitle(data.playlist?.title || "MusicBrainz Collection");
      setTracks(data.playlist?.track || []);
    } catch (err: any) {
      setError(err.message);
      toast.error(
        <ToastMsg title="Error" message={err.message} />,
        { toastId: "collection-error" }
      );
    } finally {
      setLoading(false);
    }
  }, [currentUser]);

  React.useEffect(() => {
    if (collectionMBID) {
      fetchCollection(collectionMBID);
    }
  }, [collectionMBID, fetchCollection]);

  if (!collectionMBID) {
    return (
      <div
        className="collections-info"
        style={{ padding: "20px", textAlign: "center" }}
      >
        <FontAwesomeIcon icon={faDatabase as IconProp} size="2x" style={{ color: "#666", marginBottom: "12px" }} />
        <h3>MusicBrainz Collections</h3>
        <p className="text-muted">
          Your MusicBrainz collections are displayed here as read-only
          playlists. Collections are fetched on the fly from MusicBrainz and
          converted to JSPF format.
        </p>
        <p className="text-muted">
          Use the API endpoint:{" "}
          <code>GET /1/playlist/collection/&lt;collection_mbid&gt;</code>
        </p>
      </div>
    );
  }

  if (loading) {
    return (
      <div style={{ textAlign: "center", padding: "40px" }}>
        <FontAwesomeIcon icon={faSpinner as IconProp} spin size="2x" />
        <p style={{ marginTop: "12px" }}>Loading collection from MusicBrainz…</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="alert alert-danger" style={{ margin: "20px" }}>
        {error}
      </div>
    );
  }

  return (
    <div className="mb-collection-playlist">
      <h3>{title}</h3>
      <p className="text-muted" style={{ fontSize: "0.85em" }}>
        Read-only — fetched from MusicBrainz in real-time
      </p>
      {tracks.length === 0 ? (
        <p className="text-muted">No recordings found in this collection.</p>
      ) : (
        <table className="table table-striped">
          <thead>
            <tr>
              <th>#</th>
              <th>Title</th>
              <th>Artist</th>
            </tr>
          </thead>
          <tbody>
            {tracks.map((track, index) => (
              <tr key={`${track.identifier}-${index}`}>
                <td>{index + 1}</td>
                <td>{track.title || "Unknown Title"}</td>
                <td>{track.creator || "Unknown Artist"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
