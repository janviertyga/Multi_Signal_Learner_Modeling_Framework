import { useState } from "react";
import { api } from "../api";

export default function QuickCheck({ questions, onAnswered }) {
  const [index, setIndex] = useState(0);
  const [selected, setSelected] = useState(null);
  const [result, setResult] = useState(null);
  const [startedAt, setStartedAt] = useState(() => Date.now());
  const [busy, setBusy] = useState(false);

  const question = questions[index];
  if (!question) {
    return <p className="muted">No questions available in the item bank yet.</p>;
  }

  async function submit() {
    if (selected === null || busy) return;
    setBusy(true);
    try {
      const latency = Date.now() - startedAt;
      const res = await api.respond(question.id, selected, latency);
      setResult(res);
      onAnswered?.(res);
    } catch (e) {
      setResult({ error: e.message });
    } finally {
      setBusy(false);
    }
  }

  function next() {
    setIndex((i) => (i + 1) % questions.length);
    setSelected(null);
    setResult(null);
    setStartedAt(Date.now());
  }

  return (
    <div className="quick-check">
      <p className="quick-check__eyebrow">
        Quick check · item {index + 1} of {questions.length}
      </p>
      <h3 className="quick-check__question">{question.text}</h3>

      <div className="quick-check__choices">
        {(question.choices || []).map((choice) => (
          <label
            key={choice}
            className={`quick-check__choice ${selected === choice ? "quick-check__choice--selected" : ""}`}
          >
            <input
              type="radio"
              name="choice"
              value={choice}
              checked={selected === choice}
              onChange={() => setSelected(choice)}
              disabled={!!result}
            />
            {choice}
          </label>
        ))}
      </div>

      {!result ? (
        <button className="btn btn--primary" onClick={submit} disabled={selected === null || busy}>
          {busy ? "Checking…" : "Submit answer"}
        </button>
      ) : result.error ? (
        <div className="quick-check__result quick-check__result--error">
          <p>{result.error}</p>
          <button className="btn btn--ghost btn--small" onClick={next}>
            Try another item
          </button>
        </div>
      ) : (
        <div className={`quick-check__result ${result.correct ? "quick-check__result--correct" : "quick-check__result--incorrect"}`}>
          <p>
            {result.correct ? "Correct." : "Not quite."} Updated mastery for{" "}
            <strong>{result.skill.replace(/_/g, " ")}</strong>:{" "}
            <span className="mono">{Math.round(result.updated_mastery * 100)}%</span>
          </p>
          <button className="btn btn--ghost btn--small" onClick={next}>
            Next item
          </button>
        </div>
      )}
    </div>
  );
}
