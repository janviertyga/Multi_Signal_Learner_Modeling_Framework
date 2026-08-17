import { useEffect, useState } from "react";
import { api, unwrap } from "../api";

export default function TeacherActivityLog() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    api
      .interactionLogs()
      .then((data) => setLogs(unwrap(data)))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p className="muted">Loading activity…</p>;
  if (error) return <p className="quick-check__result--error">{error}</p>;
  if (!logs.length) return <div className="empty-state"><p>No activity recorded yet for this school.</p></div>;

  return (
    <table className="at-risk-table">
      <thead>
        <tr>
          <th>Student</th>
          <th>Event</th>
          <th>Result</th>
          <th>When</th>
        </tr>
      </thead>
      <tbody>
        {logs.slice(0, 50).map((log) => (
          <tr key={log.id}>
            <td>{log.student}</td>
            <td>{log.event_type.replace(/_/g, " ")}</td>
            <td>
              {log.response_correct === null || log.response_correct === undefined
                ? "—"
                : log.response_correct
                ? "Correct"
                : "Incorrect"}
            </td>
            <td className="muted">{new Date(log.timestamp).toLocaleString()}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
