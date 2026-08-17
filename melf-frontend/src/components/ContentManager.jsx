import { useEffect, useState } from "react";
import { api, unwrap } from "../api";

const BLOOM_LEVELS = ["knowledge", "comprehension", "application", "analysis"];

export default function ContentManager() {
  const [skills, setSkills] = useState([]);
  const [modules, setModules] = useState([]);
  const [assessments, setAssessments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [banner, setBanner] = useState(null);

  const [moduleForm, setModuleForm] = useState({
    title: "", skill: "", difficulty: 3, bloom_level: "knowledge", summary: "", estimated_minutes: 10,
  });
  const [questionForm, setQuestionForm] = useState({
    assessment: "", skill: "", bloom_level: "knowledge", text: "", choices: "", correct_answer: "", difficulty: 3,
  });
  const [assessmentForm, setAssessmentForm] = useState({ title: "", assessment_type: "formative", module: "" });

  async function loadAll() {
    setError(null);
    try {
      const [skillsData, modulesData, assessmentsData] = await Promise.all([
        api.skills(),
        api.modules(),
        api.assessments(),
      ]);
      setSkills(unwrap(skillsData));
      setModules(unwrap(modulesData));
      setAssessments(unwrap(assessmentsData));
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAll();
  }, []);

  async function submitModule(e) {
    e.preventDefault();
    try {
      await api.createModule({ ...moduleForm, skill: Number(moduleForm.skill) });
      setBanner("Module created.");
      setModuleForm({ title: "", skill: "", difficulty: 3, bloom_level: "knowledge", summary: "", estimated_minutes: 10 });
      loadAll();
    } catch (e) {
      setBanner(`Error: ${e.message}`);
    }
  }

  async function submitQuestion(e) {
    e.preventDefault();
    try {
      await api.createQuestion({
        ...questionForm,
        assessment: Number(questionForm.assessment),
        skill: Number(questionForm.skill),
        choices: questionForm.choices.split(",").map((c) => c.trim()).filter(Boolean),
      });
      setBanner("Question created.");
      setQuestionForm({ assessment: "", skill: "", bloom_level: "knowledge", text: "", choices: "", correct_answer: "", difficulty: 3 });
      loadAll();
    } catch (e) {
      setBanner(`Error: ${e.message}`);
    }
  }

  async function submitAssessment(e) {
    e.preventDefault();
    try {
      await api.createAssessment({
        title: assessmentForm.title,
        assessment_type: assessmentForm.assessment_type,
        module: assessmentForm.module ? Number(assessmentForm.module) : null,
      });
      setBanner("Assessment created.");
      setAssessmentForm({ title: "", assessment_type: "formative", module: "" });
      loadAll();
    } catch (e) {
      setBanner(`Error: ${e.message}`);
    }
  }

  async function removeModule(id) {
    await api.deleteModule(id);
    loadAll();
  }

  if (loading) return <p className="muted">Loading content…</p>;
  if (error) return <p className="quick-check__result--error">{error}</p>;

  return (
    <div className="grid" style={{ gap: "2rem" }}>
      {banner && <div className="banner">{banner}</div>}

      <div className="grid grid--split">
        <section className="card">
          <h2 className="card__title">Add an assessment</h2>
          <p className="muted">Create a pre-test, post-test, or formative check that questions attach to.</p>
          <form onSubmit={submitAssessment} className="form-grid">
            <label>
              Title
              <input required value={assessmentForm.title} onChange={(e) => setAssessmentForm({ ...assessmentForm, title: e.target.value })} />
            </label>
            <label>
              Type
              <select value={assessmentForm.assessment_type} onChange={(e) => setAssessmentForm({ ...assessmentForm, assessment_type: e.target.value })}>
                <option value="pre_test">Pre-test (baseline)</option>
                <option value="post_test">Post-test (endline)</option>
                <option value="delayed_post_test">Delayed post-test (retention)</option>
                <option value="formative">Formative / in-module check</option>
              </select>
            </label>
            <label>
              Module (optional)
              <select value={assessmentForm.module} onChange={(e) => setAssessmentForm({ ...assessmentForm, module: e.target.value })}>
                <option value="">— none —</option>
                {modules.map((m) => <option key={m.id} value={m.id}>{m.title}</option>)}
              </select>
            </label>
            <button className="btn btn--primary" type="submit">Create assessment</button>
          </form>
        </section>

        <section className="card">
          <h2 className="card__title">Add a module</h2>
          <form onSubmit={submitModule} className="form-grid">
            <label>
              Title
              <input required value={moduleForm.title} onChange={(e) => setModuleForm({ ...moduleForm, title: e.target.value })} />
            </label>
            <label>
              Skill
              <select required value={moduleForm.skill} onChange={(e) => setModuleForm({ ...moduleForm, skill: e.target.value })}>
                <option value="">Select…</option>
                {skills.map((s) => (
                  <option key={s.id} value={s.id}>{s.name}</option>
                ))}
              </select>
            </label>
            <label>
              Difficulty (1-5)
              <input type="number" min={1} max={5} value={moduleForm.difficulty} onChange={(e) => setModuleForm({ ...moduleForm, difficulty: Number(e.target.value) })} />
            </label>
            <label>
              Bloom level
              <select value={moduleForm.bloom_level} onChange={(e) => setModuleForm({ ...moduleForm, bloom_level: e.target.value })}>
                {BLOOM_LEVELS.map((b) => <option key={b} value={b}>{b}</option>)}
              </select>
            </label>
            <label className="form-grid__full">
              Summary
              <textarea value={moduleForm.summary} onChange={(e) => setModuleForm({ ...moduleForm, summary: e.target.value })} />
            </label>
            <button className="btn btn--primary" type="submit">Create module</button>
          </form>
        </section>

        <section className="card">
          <h2 className="card__title">Add a question</h2>
          <form onSubmit={submitQuestion} className="form-grid">
            <label>
              Assessment
              <select required value={questionForm.assessment} onChange={(e) => setQuestionForm({ ...questionForm, assessment: e.target.value })}>
                <option value="">Select…</option>
                {assessments.map((a) => (
                  <option key={a.id} value={a.id}>{a.title}</option>
                ))}
              </select>
            </label>
            <label>
              Skill
              <select required value={questionForm.skill} onChange={(e) => setQuestionForm({ ...questionForm, skill: e.target.value })}>
                <option value="">Select…</option>
                {skills.map((s) => (
                  <option key={s.id} value={s.id}>{s.name}</option>
                ))}
              </select>
            </label>
            <label className="form-grid__full">
              Question text
              <textarea required value={questionForm.text} onChange={(e) => setQuestionForm({ ...questionForm, text: e.target.value })} />
            </label>
            <label className="form-grid__full">
              Choices (comma-separated)
              <input required value={questionForm.choices} onChange={(e) => setQuestionForm({ ...questionForm, choices: e.target.value })} placeholder="Option A, Option B, Option C" />
            </label>
            <label>
              Correct answer
              <input required value={questionForm.correct_answer} onChange={(e) => setQuestionForm({ ...questionForm, correct_answer: e.target.value })} />
            </label>
            <label>
              Difficulty (1-5)
              <input type="number" min={1} max={5} value={questionForm.difficulty} onChange={(e) => setQuestionForm({ ...questionForm, difficulty: Number(e.target.value) })} />
            </label>
            <button className="btn btn--primary" type="submit">Create question</button>
          </form>
        </section>
      </div>

      <section className="card">
        <h2 className="card__title">Existing modules</h2>
        {modules.length === 0 ? (
          <p className="muted">No modules yet.</p>
        ) : (
          <table className="at-risk-table">
            <thead>
              <tr><th>Title</th><th>Skill</th><th>Difficulty</th><th></th></tr>
            </thead>
            <tbody>
              {modules.map((m) => (
                <tr key={m.id}>
                  <td>{m.title}</td>
                  <td className="muted">{m.skill_name}</td>
                  <td className="mono">{m.difficulty}/5</td>
                  <td>
                    <button className="btn btn--ghost btn--small" onClick={() => removeModule(m.id)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  );
}
