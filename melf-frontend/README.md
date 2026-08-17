# MELF Frontend — Adaptive Learning Console

A React client for the MELF backend (`../melf/`), implementing the client
layer described in **Section 3.5.1 (Layer 1)** and **Section 3.6.3** of
the proposal — the pieces that are actually a browser UI rather than an
API. It is a Progressive Web App skeleton (Vite + React Router), not the
full offline-first PWA with a service worker described in the proposal
(see "What's not built yet" in the backend README) — that would be the
next sprint's work, layered on top of this shell and the existing
`/api/sync/delta/` endpoint.

## What's here

Three portals, one login screen (plus a public `/register` page for
students) — role returned by `/api/accounts/me/` decides where you land.

**Student Portal** (`/`)
- **Dashboard** — the *Mastery Compass*: a 5-spoke radar chart, one spoke
  per Table-of-Specifications skill domain, showing live BKT mastery,
  weakest skill marked in gold. A "quick check" quiz submits straight to
  `/api/interactions/logs/respond/` and shows the mastery update
  immediately. Recommendation cards show the human-readable
  `explanation_text` the backend generates from the transparent BKT
  parameters.
- **Diagnostic assessment** — take a full multi-item assessment
  (pre-test/post-test/formative) in one sitting; submission scores it
  and returns per-skill percentages.
- **Lessons** — browse the full content library by skill, independent of
  what's currently recommended.
- **History** — past assessment results and a recent-activity log.

**Teacher Portal** (`/teacher`)
- **Dashboard** — class-wide stats and an intervention list of at-risk
  students needing support.
- **Students** — the full assigned roster (including students with zero
  activity yet), each row expandable into that student's Mastery
  Compass, recent assessment results, and current recommendations.
  Toggle to filter to at-risk only.
- **Content** — create assessments, modules, and questions.
- **Activity** — recent interaction log across the whole school.

**Administrator Portal** (`/admin`)
- **Overview** — total students, at-risk %, average mastery per skill.
- **Manage students** / **Manage teachers** — separate filtered views
  over account creation, role changes, password resets,
  activate/deactivate, delete.
- **Schools** — create/delete pilot sites.
- **Content** — same content manager as the teacher portal.
- **System activity** — platform-wide interaction log.

It is a Progressive Web App skeleton (Vite + React Router), not the
full offline-first PWA with a service worker described in the proposal
(see "What's not built yet" in the backend README) — that would be the
next sprint's work, layered on top of this shell and the existing
`/api/sync/delta/` endpoint.

## Running it

Requires the backend running first (see `../melf/README.md`).

```bash
npm install
cp .env.example .env.local   # only needed if the API isn't on localhost:8000
npm run dev
```

Open `http://localhost:5173`. New students can self-register at
`/register`, or log in with a seeded demo account (password
`DemoPass123!` for all):

| username | role | lands on |
|---|---|---|
| `student_demo1`, `student_demo2` | student | `/` |
| `teacher_demo` | teacher | `/teacher` |
| `admin_demo` | admin | `/admin` |

`npm run build` produces a static production bundle in `dist/` — serve it
from any static host or the pilot schools' edge/CDN node (Figure 3.8).

## Structure

```
src/
├── api.js                        # fetch client: JWT storage, auto-refresh, endpoint helpers
├── AuthContext.jsx                 # current-user state, login/logout
├── App.jsx                         # routing + role-based route guards
├── pages/
│   ├── LoginPage.jsx
│   ├── RegisterPage.jsx              # public student self-registration
│   ├── StudentDashboard.jsx          # tabs: Dashboard / Diagnostic assessment / Lessons / History
│   ├── TeacherDashboard.jsx          # tabs: Dashboard / Students / Content / Activity
│   └── AdminDashboard.jsx            # tabs: Overview / Manage students / Manage teachers / Schools / Content / System activity
├── components/
│   ├── MasteryCompass.jsx            # signature radar-chart visualization
│   ├── RecommendationCard.jsx
│   ├── QuickCheck.jsx                # mini quiz -> /interactions/logs/respond/
│   ├── DiagnosticAssessment.jsx      # full multi-item assessment flow -> /interactions/results/
│   ├── LessonsLibrary.jsx            # module browser grouped by skill
│   ├── StudentHistory.jsx            # past results + activity
│   ├── TeacherStudentRoster.jsx        # full class roster + per-student drill-down
│   ├── TeacherActivityLog.jsx          # reused for admin's System activity tab
│   ├── ContentManager.jsx              # assessment/module/question CRUD (teacher + admin)
│   ├── AdminUsersManager.jsx           # roleFilter prop drives Students/Teachers views
│   ├── AdminSchoolsManager.jsx
│   ├── AdminStatsPanel.jsx
│   └── NavShell.jsx            # shared tabbed sidebar shell
└── styles/
    ├── tokens.css               # design tokens (palette, type scale)
    └── app.css
```

## Design notes

Palette and type are a deliberate "notebook held up to a night classroom
window" pairing — deep indigo chrome (`--ink`) framing warm parchment
content surfaces (`--paper`), Fraunces for display type, IBM Plex Sans for
UI text, IBM Plex Mono for data figures (mastery %, timestamps). Teal and
coral are used strictly as semantic colors (mastery vs. at-risk), never as
decoration.
