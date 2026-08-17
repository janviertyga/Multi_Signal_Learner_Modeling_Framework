import { useEffect, useState } from "react";
import { api } from "../api";
import { SKILL_LABELS } from "./MasteryCompass";

export default function AdminStatsPanel() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.learnerStats().then(setStats).catch((e) => setError(e.message));
  }, []);

  if (error) return <p className="quick-check__result--error">{error}</p>;
  if (!stats) return <p className="muted">Loading system statistics…</p>;

  return (
    <div className="grid" style={{ gap: "2rem" }}>
      <div className="stat-row">
        <div className="stat-card">
          <span className="stat-card__value">{stats.total_students}</span>
          <span className="stat-card__label">Total students</span>
        </div>
        <div className="stat-card stat-card--risk">
          <span className="stat-card__value">{stats.at_risk_count}</span>
          <span className="stat-card__label">At-risk ({stats.at_risk_percent}%)</span>
        </div>
      </div>

      <section className="card">
        <h2 className="card__title">Average mastery by skill</h2>
        {Object.keys(stats.avg_mastery_by_skill).length === 0 ? (
          <p className="muted">No mastery data yet — students haven't answered any quick checks.</p>
        ) : (
          <table className="at-risk-table">
            <thead><tr><th>Skill</th><th>Average mastery</th></tr></thead>
            <tbody>
              {Object.entries(stats.avg_mastery_by_skill).map(([code, value]) => (
                <tr key={code}>
                  <td>{SKILL_LABELS[code] || code}</td>
                  <td className="mono">{Math.round(value * 100)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  );
}
