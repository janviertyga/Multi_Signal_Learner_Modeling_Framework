import { useEffect, useMemo, useState } from "react";
import { api, unwrap } from "../api";
import { SKILL_LABELS } from "./MasteryCompass";

export default function LessonsLibrary() {
  const [modules, setModules] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    api
      .modules()
      .then((data) => setModules(unwrap(data)))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  const bySkill = useMemo(() => {
    const groups = {};
    for (const m of modules) {
      groups[m.skill] = groups[m.skill] || { skill_name: m.skill_name, items: [] };
      groups[m.skill].items.push(m);
    }
    Object.values(groups).forEach((g) => g.items.sort((a, b) => a.difficulty - b.difficulty));
    return groups;
  }, [modules]);

  if (loading) return <p className="muted">Loading lessons…</p>;
  if (error) return <p className="quick-check__result--error">{error}</p>;
  if (!modules.length) return <div className="empty-state"><p>No lessons published yet.</p></div>;

  return (
    <div className="grid" style={{ gap: "1.75rem" }}>
      {Object.entries(bySkill).map(([skillId, group]) => (
        <section key={skillId} className="card">
          <h2 className="card__title">{group.skill_name}</h2>
          <div className="lesson-grid">
            {group.items.map((m) => (
              <div key={m.id} className="lesson-card">
                <div className="lesson-card__top">
                  <span className="pill pill--ok">Level {m.difficulty}/5</span>
                  <span className="muted">~{m.estimated_minutes} min</span>
                </div>
                <h3>{m.title}</h3>
                <p className="muted">{m.summary}</p>
              </div>
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
