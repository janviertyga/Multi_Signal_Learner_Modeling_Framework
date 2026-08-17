import { useEffect, useState } from "react";
import { api, unwrap } from "../api";

const TYPE_LABEL = {
  pre_test: "Pre-test (baseline)",
  post_test: "Post-test (endline)",
  delayed_post_test: "Delayed post-test (retention)",
  formative: "Formative check",
};

export default function DiagnosticAssessment() {
  const [assessments, setAssessments] = useState([]);
  const [active, setActive] = useState(null);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    api
      .assessments()
      .then((data) => setAssessments(unwrap(data)))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  async function openAssessment(id) {
    setError(null);
    setResult(null);
    setAnswers({});
    try {
      const detail = await api.assessmentDetail(id);
      setActive(detail);
    } catch (e) {
      setError(e.message);
    }
  }

  async function submit(e) {
    e.preventDefault();
    setSubmitting(true);
    try {
      const res = await api.submitAssessmentResult(active.id, answers);
      setResult(res);
    } catch (e) {
      setError(e.message);
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) return <p className="muted">Loading assessments…</p>;
  if (error) return <p className="quick-check__result--error">{error}</p>;

  if (!active) {
    return (
      <div className="card">
        <h2 className="card__title">Available assessments</h2>
        {assessments.length === 0 ? (
          <p className="muted">No assessments have been published yet.</p>
        ) : (
          <table className="at-risk-table">
            <thead><tr><th>Title</th><th>Type</th><th>Items</th><th></th></tr></thead>
            <tbody>
              {assessments.map((a) => (
                <tr key={a.id}>
                  <td>{a.title}</td>
                  <td className="muted">{TYPE_LABEL[a.assessment_type] || a.assessment_type}</td>
                  <td className="mono">{a.questions.length}</td>
                  <td>
                    <button className="btn btn--primary btn--small" onClick={() => openAssessment(a.id)}>
                      Start
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    );
  }

  if (result) {
    return (
      <div className="card">
        <h2 className="card__title">Results: {active.title}</h2>
        <p className="quick-check__result quick-check__result--correct" style={{ display: "block", marginTop: "1rem" }}>
          Overall score: <strong className="mono">{result.score_percent}%</strong>
        </p>
        {Object.keys(result.per_skill_scores || {}).length > 0 && (
          <table className="at-risk-table" style={{ marginTop: "1rem" }}>
            <thead><tr><th>Skill</th><th>Score</th></tr></thead>
            <tbody>
              {Object.entries(result.per_skill_scores).map(([code, score]) => (
                <tr key={code}><td>{code.replace(/_/g, " ")}</td><td className="mono">{score}%</td></tr>
              ))}
            </tbody>
          </table>
        )}
        <button className="btn btn--ghost btn--small" style={{ marginTop: "1.25rem" }} onClick={() => setActive(null)}>
          Back to assessments
        </button>
      </div>
    );
  }

  return (
    <div className="card">
      <h2 className="card__title">{active.title}</h2>
      <p className="muted">{active.questions.length} items · answer all, then submit.</p>

      <form onSubmit={submit} className="diagnostic-form">
        {active.questions.map((q, idx) => (
          <fieldset key={q.id} className="diagnostic-form__item">
            <legend>{idx + 1}. {q.text}</legend>
            <div className="quick-check__choices">
              {(q.choices || []).map((choice) => (
                <label key={choice} className={`quick-check__choice ${answers[q.id] === choice ? "quick-check__choice--selected" : ""}`}>
                  <input
                    type="radio"
                    name={`q-${q.id}`}
                    checked={answers[q.id] === choice}
                    onChange={() => setAnswers({ ...answers, [q.id]: choice })}
                  />
                  {choice}
                </label>
              ))}
            </div>
          </fieldset>
        ))}

        {error && <p className="quick-check__result--error">{error}</p>}

        <div style={{ display: "flex", gap: "0.75rem" }}>
          <button className="btn btn--primary" type="submit" disabled={submitting || Object.keys(answers).length < active.questions.length}>
            {submitting ? "Submitting…" : "Submit assessment"}
          </button>
          <button className="btn btn--ghost" type="button" onClick={() => setActive(null)}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}
