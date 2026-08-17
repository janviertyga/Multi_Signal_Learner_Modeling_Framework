import { useMemo } from "react";

const SIZE = 320;
const CENTER = SIZE / 2;
const MAX_RADIUS = 118;
const RINGS = [0.25, 0.5, 0.75, 1];

const SKILL_ORDER = [
  "computing_concepts",
  "programming_fundamentals",
  "databases",
  "networks",
  "digital_safety",
];

const SKILL_LABELS = {
  computing_concepts: "Digital Literacy",
  programming_fundamentals: "Programming",
  databases: "Databases",
  networks: "Networks",
  digital_safety: "Digital Safety",
};

function pointOnSpoke(index, total, radiusFraction) {
  const angle = (Math.PI * 2 * index) / total - Math.PI / 2;
  const r = radiusFraction * MAX_RADIUS;
  return [CENTER + r * Math.cos(angle), CENTER + r * Math.sin(angle)];
}

/**
 * The "Mastery Compass" — this product's signature element. Each spoke is
 * one of the five Table-of-Specifications content domains (Table 3.3); its
 * length is the student's current BKT mastery estimate for that skill. The
 * gold marker sits on whichever spoke is weakest — literally the skill the
 * recommendation engine is targeting next, so the chart doubles as a
 * legend for "why am I seeing this recommendation."
 */
export default function MasteryCompass({ mastery = {}, weakestSkill }) {
  const skills = useMemo(
    () => SKILL_ORDER.map((code) => ({ code, value: mastery[code] ?? 0 })),
    [mastery]
  );

  const polygonPoints = skills
    .map((s, i) => pointOnSpoke(i, skills.length, s.value).join(","))
    .join(" ");

  return (
    <svg viewBox={`0 0 ${SIZE} ${SIZE}`} className="compass" role="img" aria-label="Skill mastery compass">
      {RINGS.map((r) => (
        <polygon
          key={r}
          points={SKILL_ORDER.map((_, i) => pointOnSpoke(i, SKILL_ORDER.length, r).join(",")).join(" ")}
          className="compass__ring"
        />
      ))}

      {SKILL_ORDER.map((code, i) => {
        const [x, y] = pointOnSpoke(i, SKILL_ORDER.length, 1);
        return <line key={code} x1={CENTER} y1={CENTER} x2={x} y2={y} className="compass__spoke" />;
      })}

      <polygon points={polygonPoints} className="compass__fill" />
      {skills.map((s, i) => {
        const [x, y] = pointOnSpoke(i, skills.length, s.value);
        const isWeakest = s.code === weakestSkill;
        return (
          <circle
            key={s.code}
            cx={x}
            cy={y}
            r={isWeakest ? 7 : 4.5}
            className={isWeakest ? "compass__dot compass__dot--target" : "compass__dot"}
          />
        );
      })}

      {SKILL_ORDER.map((code, i) => {
        const [x, y] = pointOnSpoke(i, SKILL_ORDER.length, 1.28);
        const value = mastery[code];
        return (
          <text key={code} x={x} y={y} textAnchor="middle" dominantBaseline="middle" className="compass__label">
            {SKILL_LABELS[code]}
            {value !== undefined && (
              <tspan x={x} dy="1.15em" className="compass__label-value">
                {Math.round(value * 100)}%
              </tspan>
            )}
          </text>
        );
      })}
    </svg>
  );
}

export { SKILL_LABELS };
