import { useEffect, useState } from "react";
import { api, unwrap } from "../api";

export default function StudentHistory() {
  const [results, setResults] = useState([]);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([api.assessmentResults(), api.interactionLogs()])
      .then(([resultsData, logsData]) => {
        setResults(unwrap(resultsData));
        setLogs(unwrap(logsData));
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p className="muted">Loading your history…</p>;
  if (error) return <p className="quick-check__result--error">{error}</p>;

  return (
    <div className="grid" style={{ gap: "2rem" }}>
      <section className="card">
        <h2 className="card__title">Assessment results</h2>
        {results.length === 0 ? (
          <p className="muted">No completed assessments yet.</p>
        ) : (
          <table className="at-risk-table">
            <thead>
              <tr>
                <th>Assessment</th>
                <th>Score</th>
                <th>Completed</th>
              </tr>
            </thead>
            <tbody>
              {results.map((r) => (
                <tr key={r.id}>
                  <td>{r.assessment_title}</td>
                  <td className="mono">{r.score_percent != null ? `${r.score_percent}%` : "—"}</td>
                  <td className="muted">
                    {r.completed_at ? new Date(r.completed_at).toLocaleString() : "In progress"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section className="card">
        <h2 className="card__title">Recent activity</h2>
        {logs.length === 0 ? (
          <p className="muted">No activity recorded yet.</p>
        ) : (
          <table className="at-risk-table">
            <thead>
              <tr>
                <th>Event</th>
                <th>Skill</th>
                <th>Result</th>
                <th>When</th>
              </tr>
            </thead>
            <tbody>
              {logs.slice(0, 20).map((log) => (
                <tr key={log.id}>
                  <td>{log.event_type.replace(/_/g, " ")}</td>
                  <td className="muted">{log.skill ? String(log.skill) : "—"}</td>
                  <td>
                    {log.response_correct === null || log.response_correct === undefined ? (
                      "—"
                    ) : (
                      <span className={log.response_correct ? "mono" : "mono"}>
                        {log.response_correct ? "Correct" : "Incorrect"}
                      </span>
                    )}
                  </td>
                  <td className="muted">{new Date(log.timestamp).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  );
}
