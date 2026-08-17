import { useCallback, useEffect, useState } from "react";
import { api, unwrap } from "../api";
import DiagnosticAssessment from "../components/DiagnosticAssessment";
import LessonsLibrary from "../components/LessonsLibrary";
import MasteryCompass from "../components/MasteryCompass";
import NavShell from "../components/NavShell";
import QuickCheck from "../components/QuickCheck";
import RecommendationCard from "../components/RecommendationCard";
import StudentHistory from "../components/StudentHistory";

const TABS = [
  { id: "dashboard", label: "Dashboard" },
  { id: "assessment", label: "Diagnostic assessment" },
  { id: "lessons", label: "Lessons" },
  { id: "history", label: "History" },
];

const TAB_COPY = {
  dashboard: { eyebrow: "Your learning profile", title: "Where you stand today" },
  assessment: { eyebrow: "Formal assessment", title: "Diagnostic assessment" },
  lessons: { eyebrow: "Content library", title: "Lessons" },
  history: { eyebrow: "Learning history", title: "Past results & activity" },
};

export default function StudentDashboard() {
  const [tab, setTab] = useState("dashboard");
  const [profile, setProfile] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadAll = useCallback(async () => {
    setError(null);
    try {
      const [profileData, recsData, questionsData] = await Promise.all([
        api.learnerProfileMe(),
        api.recommendationsMe(),
        api.questions(),
      ]);
      setProfile(profileData);
      setRecommendations(recsData);
      setQuestions(unwrap(questionsData));
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  async function handleAnswered() {
    const [profileData, recsData] = await Promise.all([api.learnerProfileMe(), api.refreshRecommendations()]);
    setProfile(profileData);
    setRecommendations(recsData);
  }

  async function handleComplete(id) {
    await api.updateRecommendation(id, "completed");
    setRecommendations((rs) => rs.filter((r) => r.id !== id));
  }

  const weakestSkill = profile
    ? Object.entries(profile.skill_mastery).sort((a, b) => a[1] - b[1])[0]?.[0]
    : undefined;

  const copy = TAB_COPY[tab];

  return (
    <NavShell title="Student Portal" tabs={TABS} activeTab={tab} onTabChange={setTab}>
      <header className="page-header">
        <div>
          <p className="page-header__eyebrow">{copy.eyebrow}</p>
          <h1>{copy.title}</h1>
        </div>
        {tab === "dashboard" && (
          <button className="btn btn--ghost btn--small" onClick={loadAll}>
            Refresh
          </button>
        )}
      </header>

      {tab === "dashboard" && (
        <>
          {loading && <p className="muted">Loading your profile…</p>}
          {error && <p className="quick-check__result--error">{error}</p>}

          {profile && (
            <div className="grid grid--split">
              <section className="card card--compass">
                <h2 className="card__title">Learning profile</h2>
                <MasteryCompass mastery={profile.skill_mastery} weakestSkill={weakestSkill} />
                {profile.is_at_risk && (
                  <p className="pill pill--risk pill--standalone">
                    Flagged for support on: {profile.at_risk_skills.join(", ").replace(/_/g, " ")}
                  </p>
                )}
                {Object.keys(profile.skill_mastery).length === 0 && (
                  <p className="muted center">
                    Answer a quick check below, or take the diagnostic assessment, to start
                    building your mastery profile.
                  </p>
                )}
              </section>

              <section className="card">
                <h2 className="card__title">Quick check</h2>
                <p className="muted">
                  Answering updates your Bayesian Knowledge Tracing estimate immediately, and
                  regenerates your recommendations.
                </p>
                <QuickCheck questions={questions} onAnswered={handleAnswered} />
              </section>
            </div>
          )}

          <section>
            <h2 className="section-title">Recommended next</h2>
            {recommendations.length === 0 ? (
              <div className="empty-state">
                <p>No recommendations yet.</p>
                <p className="muted">Answer a quick-check question above to generate your first set.</p>
              </div>
            ) : (
              <div className="grid grid--cards">
                {recommendations.map((rec) => (
                  <RecommendationCard key={rec.id} recommendation={rec} onComplete={handleComplete} />
                ))}
              </div>
            )}
          </section>
        </>
      )}

      {tab === "assessment" && <DiagnosticAssessment />}
      {tab === "lessons" && <LessonsLibrary />}
      {tab === "history" && <StudentHistory />}
    </NavShell>
  );
}
