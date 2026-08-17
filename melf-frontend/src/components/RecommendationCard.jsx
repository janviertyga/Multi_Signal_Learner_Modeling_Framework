const BLOOM_LABEL = {
  knowledge: "Knowledge",
  comprehension: "Comprehension",
  application: "Application",
  analysis: "Analysis",
};

export default function RecommendationCard({ recommendation, onComplete }) {
  const mod = recommendation.module_detail;
  return (
    <article className="rec-card">
      <div className="rec-card__top">
        <span className="rec-card__rank">#{recommendation.rank}</span>
        <span className="rec-card__skill">{mod.skill_name}</span>
        <span className="rec-card__bloom">{BLOOM_LABEL[mod.bloom_level]}</span>
      </div>

      <h3 className="rec-card__title">{mod.title}</h3>
      <p className="rec-card__summary">{mod.summary}</p>

      <p className="rec-card__explanation">
        <span className="rec-card__explanation-label">Why this?</span> {recommendation.explanation_text}
      </p>

      <div className="rec-card__footer">
        <span className="rec-card__meta">
          ~{mod.estimated_minutes} min · level {mod.difficulty}/5
        </span>
        <button className="btn btn--primary btn--small" onClick={() => onComplete(recommendation.id)}>
          Mark complete
        </button>
      </div>
    </article>
  );
}
