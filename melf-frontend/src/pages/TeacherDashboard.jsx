import { useEffect, useState } from "react";
import { api, unwrap } from "../api";
import ContentManager from "../components/ContentManager";
import NavShell from "../components/NavShell";
import TeacherActivityLog from "../components/TeacherActivityLog";
import TeacherStudentRoster from "../components/TeacherStudentRoster";
import { SKILL_LABELS } from "../components/MasteryCompass";

const TABS = [
  { id: "dashboard", label: "Dashboard" },
  { id: "students", label: "Students" },
  { id: "content", label: "Content" },
  { id: "activity", label: "Activity" },
];

const TAB_COPY = {
  dashboard: { eyebrow: "Class overview", title: "Teacher dashboard" },
  students: { eyebrow: "Class roster", title: "Learner progress & mastery" },
  content: { eyebrow: "Content library", title: "Manage modules & questions" },
  activity: { eyebrow: "Class overview", title: "Recent activity" },
};

export default function TeacherDashboard() {
  const [tab, setTab] = useState("dashboard");
  const [stats, setStats] = useState(null);
  const [atRisk, setAtRisk] = useState([]);

  useEffect(() => {
    api.learnerStats().then(setStats).catch(() => {});
    api
      .atRiskProfiles()
      .then((data) => setAtRisk(unwrap(data)))
      .catch(() => {});
  }, [tab]);

  const copy = TAB_COPY[tab];

  return (
    <NavShell title="Teacher Portal" tabs={TABS} activeTab={tab} onTabChange={setTab}>
      <header className="page-header">
        <div>
          <p className="page-header__eyebrow">{copy.eyebrow}</p>
          <h1>{copy.title}</h1>
        </div>
      </header>

      {tab === "dashboard" && (
        <>
          {stats && (
            <div className="stat-row">
              <div className="stat-card">
                <span className="stat-card__value">{stats.total_students}</span>
                <span className="stat-card__label">Assigned students</span>
              </div>
              <div className="stat-card stat-card--risk">
                <span className="stat-card__value">{stats.at_risk_count}</span>
                <span className="stat-card__label">At-risk ({stats.at_risk_percent}%)</span>
              </div>
            </div>
          )}

          <section className="card">
            <h2 className="card__title">Recommendations for intervention</h2>
            <p className="muted">Students currently below the mastery threshold on one or more skills.</p>
            {atRisk.length === 0 ? (
              <p className="muted" style={{ marginTop: "1rem" }}>No students currently flagged.</p>
            ) : (
              <table className="at-risk-table" style={{ marginTop: "1rem" }}>
                <thead><tr><th>Student</th><th>Needs support on</th></tr></thead>
                <tbody>
                  {atRisk.map((p) => (
                    <tr key={p.id}>
                      <td>{p.student_username}</td>
                      <td>
                        {p.at_risk_skills.map((c) => (
                          <span key={c} className="pill pill--risk">{SKILL_LABELS[c] || c}</span>
                        ))}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
            <button className="btn btn--ghost btn--small" style={{ marginTop: "1rem" }} onClick={() => setTab("students")}>
              View full roster →
            </button>
          </section>
        </>
      )}

      {tab === "students" && <TeacherStudentRoster />}
      {tab === "content" && <ContentManager />}
      {tab === "activity" && <TeacherActivityLog />}
    </NavShell>
  );
}
