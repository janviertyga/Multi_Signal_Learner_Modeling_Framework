import { Fragment, useEffect, useMemo, useState } from "react";
import { api, unwrap } from "../api";
import MasteryCompass, { SKILL_LABELS } from "./MasteryCompass";

function avgMastery(skillMastery) {
  const values = Object.values(skillMastery || {});
  if (!values.length) return null;
  return values.reduce((a, b) => a + b, 0) / values.length;
}

export default function TeacherStudentRoster() {
  const [profiles, setProfiles] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [expandedId, setExpandedId] = useState(null);
  const [filterAtRisk, setFilterAtRisk] = useState(false);

  useEffect(() => {
    Promise.all([api.learnerProfiles(), api.recommendationsForSchool(), api.assessmentResults()])
      .then(([profilesData, recsData, resultsData]) => {
        setProfiles(unwrap(profilesData));
        setRecommendations(unwrap(recsData));
        setResults(unwrap(resultsData));
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  const visible = useMemo(
    () => (filterAtRisk ? profiles.filter((p) => p.is_at_risk) : profiles),
    [profiles, filterAtRisk]
  );

  if (loading) return <p className="muted">Loading class roster…</p>;
  if (error) return <p className="quick-check__result--error">{error}</p>;

  return (
    <div>
      <div className="toolbar">
        <label className="toolbar__toggle">
          <input type="checkbox" checked={filterAtRisk} onChange={(e) => setFilterAtRisk(e.target.checked)} />
          At-risk only
        </label>
        <span className="muted">
          {visible.length} of {profiles.length} students
        </span>
      </div>

      {visible.length === 0 ? (
        <div className="empty-state">
          <p>No students match this view.</p>
        </div>
      ) : (
        <table className="at-risk-table">
          <thead>
            <tr>
              <th>Student</th>
              <th>Avg. mastery</th>
              <th>Status</th>
              <th>Last updated</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {visible.map((p) => {
              const avg = avgMastery(p.skill_mastery);
              const isOpen = expandedId === p.id;
              const studentRecs = recommendations.filter((r) => r.learner_profile === p.id);
              const studentResults = results.filter((r) => r.student === p.student);
              return (
                <Fragment key={p.id}>
                  <tr className={isOpen ? "at-risk-table__row--open" : ""}>
                    <td>{p.student_username}</td>
                    <td className="mono">{avg !== null ? `${Math.round(avg * 100)}%` : "—"}</td>
                    <td>
                      {p.is_at_risk ? (
                        <span className="pill pill--risk">
                          {p.at_risk_skills.map((c) => SKILL_LABELS[c] || c).join(", ")}
                        </span>
                      ) : (
                        <span className="pill pill--ok">On track</span>
                      )}
                    </td>
                    <td className="muted">{new Date(p.updated_at).toLocaleDateString()}</td>
                    <td>
                      <button
                        className="btn btn--ghost btn--small"
                        onClick={() => setExpandedId(isOpen ? null : p.id)}
                      >
                        {isOpen ? "Hide" : "View"}
                      </button>
                    </td>
                  </tr>
                  {isOpen && (
                    <tr>
                      <td colSpan={5}>
                        <div className="student-detail">
                          <div className="student-detail__compass">
                            <MasteryCompass mastery={p.skill_mastery} />
                          </div>
                          <div className="student-detail__recs">
                            <h4>Recent assessment results</h4>
                            {studentResults.length === 0 ? (
                              <p className="muted">No completed assessments yet.</p>
                            ) : (
                              <ul className="student-detail__rec-list">
                                {studentResults.slice(0, 5).map((r) => (
                                  <li key={r.id}>
                                    <strong>{r.assessment_title}</strong>
                                    <p className="muted">
                                      {r.score_percent != null ? `${r.score_percent}%` : "In progress"} ·{" "}
                                      {r.completed_at ? new Date(r.completed_at).toLocaleDateString() : "—"}
                                    </p>
                                  </li>
                                ))}
                              </ul>
                            )}

                            <h4 style={{ marginTop: "1.25rem" }}>Current recommendations</h4>
                            {studentRecs.length === 0 ? (
                              <p className="muted">No pending recommendations.</p>
                            ) : (
                              <ul className="student-detail__rec-list">
                                {studentRecs.map((r) => (
                                  <li key={r.id}>
                                    <strong>{r.module_detail.title}</strong>
                                    <p className="muted">{r.explanation_text}</p>
                                  </li>
                                ))}
                              </ul>
                            )}
                          </div>
                        </div>
                      </td>
                    </tr>
                  )}
                </Fragment>
              );
            })}
          </tbody>
        </table>
      )}
    </div>
  );
}
