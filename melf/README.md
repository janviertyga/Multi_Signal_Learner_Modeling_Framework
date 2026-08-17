# MELF — Multi-Signal Learner Modeling Framework (Prototype)

This is the working prototype referenced in **Objective 3** (Section 1.3.2)
of the research proposal *"Design and Evaluation of a Multi-Signal Learner
Modeling Framework for Adaptive, Interpretable E-Learning Recommendations
in Rwanda."* It implements the architecture specified in **Section 3.5
(System Design and Architecture)** using the exact technology stack
specified in **Section 3.6 (Implementation Technologies)**.

It is a backend-first build: the API gateway, learner-modeling engine,
recommendation/explanation engine, and data layer are fully implemented
and tested. The client layer (React PWA, Section 3.6.3) is not included —
see "What's not built yet" below.

---

## 1. Architecture map (Section 3.5.1)

| Proposal layer | This repo |
|---|---|
| Layer 1 — Client / presentation | *Not built (see below).* Django REST Framework's browsable API and `/admin/` stand in for manual testing. |
| Layer 2 — API gateway & application layer | `melf_core/` (Django project), `accounts/` (auth, roles, schools) |
| Layer 3 — Multi-signal learner modeling & recommendation | `interaction/` (signal ingestion), `learning/` (BKT modeling engine), `recommendations/` (interpretable recommender + explanation generator) |
| Layer 4 — Data layer | Django models across all apps → PostgreSQL (or SQLite for local evaluation) |
| Layer 5 — External integration | `sync_api/` (offline delta-sync). REB E-Learning Platform/SDMS integration is stubbed as a future integration point — no external system to connect to yet. |

Diagram-by-diagram:

- **3.5.2 Context diagram** → the four external entities (Student, Teacher,
  Administrator, REB/SDMS) map to `accounts.User.Role` + the external
  integration point in `sync_api`.
- **3.5.3 Use case diagram** → see `endpoints.md`-style list below; every
  named use case (login, take assessment, view recommendations, sync
  offline, monitor class progress, at-risk alerts, manage users/content,
  configure model parameters) has a corresponding endpoint.
- **3.5.4 ERD** → `accounts.School/User`, `content.Module/Assessment/Question`,
  `interaction.InteractionLog/AssessmentResult`, `learning.LearnerProfile`,
  `recommendations.Recommendation` (with its `explanation_text` field, as
  specified).
- **3.5.5 Sequence diagram (adaptive-recommendation cycle)** → implemented
  end-to-end in `interaction/views.py:respond()` → `learning/services.py`
  → `learning/tasks_recommend.py` (Celery, async) →
  `recommendations/services.py`. The parallel at-risk branch is
  `learning/tasks.py:push_at_risk_alert`.
- **3.5.6 Recommendation engine architecture** → `learning/bkt.py`
  (knowledge-state estimator + pacing/ZPD estimator) and
  `recommendations/engine.py` (content ranking + explanation generator).
- **3.5.7 Deployment diagram** → `docker-compose.yml` (Postgres, Redis,
  Django app container, Celery worker container).
- **3.5.8 Activity diagram** → the decision logic ("knowledge gap
  detected? → recommend : proceed") lives in
  `recommendations/engine.py:RecommendationEngine.generate()`, which
  always targets the learner's weakest skills first.

## 2. Technology stack actually used (Section 3.6)

| Spec (Section 3.6) | Implemented as |
|---|---|
| Python 3.x backend | Python 3.12 |
| Django + DRF | Django 6.1, DRF 3.18 |
| PostgreSQL | `docker-compose.yml` service `db`; SQLite fallback for zero-dependency local evaluation (see `melf_core/settings.py`) |
| Redis (cache/session/broker) | `docker-compose.yml` service `redis` |
| Celery | `melf_core/celery.py`, tasks in `learning/tasks.py` and `learning/tasks_recommend.py`. Runs **synchronously** by default (`CELERY_TASK_ALWAYS_EAGER=True`) so the prototype needs no broker to evaluate; set to `False` + provide `REDIS_URL` for the real async pilot topology. |
| pyBKT / py-irt | `learning/bkt.py` — a small, dependency-free reference implementation of the same four-parameter BKT model pyBKT exposes (`p_init`, `p_transit`, `p_slip`, `p_guess`), so it can be swapped for the `pyBKT` package without touching any caller. IRT equating (Section 3.8.3b) is **not implemented** — see below. |
| Docker | `Dockerfile`, `docker-compose.yml` |
| pytest | 37 tests across `accounts/`, `learning/`, `recommendations/`, `interaction/`, `sync_api/` — all passing |
| JWT auth | `djangorestframework-simplejwt` |
| SQLite (offline client) | N/A — no client was built; `sync_api` is ready to receive from one |

## 3. What's not built yet

Being upfront about scope, since a full production system is a multi-sprint
Agile effort (Section 3.7), not a single build:

- **React PWA client / offline-first app / service worker caching** — not
  built. `sync_api/delta/` is ready to receive batched offline events from
  one once it exists.
- **USSD/SMS fallback channel** — not built (would sit in front of Layer 2
  as a separate gateway integration).
- **Item Response Theory (IRT) form equating** across the three parallel
  test forms (Section 3.8.3b) — not implemented; `AssessmentResult` scoring
  currently uses raw percent-correct, not an IRT-calibrated ability scale.
- **REB E-Learning Platform / SDMS integration** — no real external system
  to integrate with yet; `School.reb_school_code` is a placeholder field
  for when that MoU (Section 3.8.9) is in place.
- **Bandwidth-aware payload compression** — the API returns plain JSON;
  compression middleware would be a small addition (e.g. `django-compression-middleware`
  + response payload trimming) once real device/bandwidth constraints from
  the pilot sites are known.
- **CI (GitHub Actions)** — not included; `requirements.txt` + `pytest.ini`
  are ready to plug into a workflow.

## 4. Quick start (local, no Docker)

macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env       # defaults use SQLite + synchronous Celery

python manage.py migrate
python manage.py seed_demo   # creates a demo school, skills, modules,
                              # a 12-item question bank, and 4 accounts
python manage.py runserver
```

Windows (Command Prompt) — note the venv **must** be activated before
`pip install`, or packages silently install to your system Python instead:
```bat
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
copy .env.example .env

python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

`requirements.txt` has no PostgreSQL/gunicorn dependency, so this never
needs to compile anything — it runs on SQLite out of the box. Use
`requirements-postgres.txt` only for Docker/production (see below).

Demo accounts (seeded, password `DemoPass123!` for all):

| username | role |
|---|---|
| `admin_demo` | admin |
| `teacher_demo` | teacher |
| `student_demo1`, `student_demo2` | student |

Django admin: `http://localhost:8000/admin/` (log in as `admin_demo`).
DRF browsable API: any endpoint below, e.g. `http://localhost:8000/api/content/modules/`.

## 5. Quick start (Docker — full pilot topology)

```bash
docker compose up --build
docker compose exec web python manage.py seed_demo
```

This brings up Postgres, Redis, the Django app, and a Celery worker,
matching Figure 3.8. The Docker image installs `requirements-postgres.txt`
(core requirements + `psycopg2-binary` + `gunicorn`) since it has the
build tools available; your local venv doesn't need those.

## 6. Running tests

```bash
pytest
```

37 tests cover: the BKT recursion in isolation (monotonicity, bounds,
parameter validation), the ZPD difficulty-band mapping, the learner
modeling service, the recommendation engine's ranking/explanation logic,
the `/respond/` API endpoint (auth, scoring, permissions), the delta-sync
endpoint's idempotency (duplicate `client_event_id` is skipped), the
admin stats aggregate, admin-only user management (role changes,
deactivation, deletion, password resets, and that teachers are correctly
forbidden from it), that public self-registration can never grant
anything but the student role regardless of what's in the request body,
and that a teacher's roster includes students who haven't done anything
yet (not just ones with an existing learner profile).

## 7. API walkthrough

All endpoints are under `/api/`. Auth is JWT (`Authorization: Bearer <token>`).
Role scoping is enforced server-side throughout: students always see only
their own records; teachers see everything for their own school; admins
see everything.

```
POST   /api/accounts/register/              public self-registration (role is always forced to student)
POST   /api/accounts/token/                 obtain JWT (login)
GET    /api/accounts/me/                    current user profile
GET    /api/accounts/users/                 [admin: all · teacher: own school's students]
POST   /api/accounts/users/                 [admin] create a user of any role, with password
PATCH  /api/accounts/users/{id}/            [admin] edit role/school/active-state, reset password
DELETE /api/accounts/users/{id}/            [admin] delete a user
GET    /api/accounts/schools/               [admin] list/manage pilot schools (full CRUD)

GET    /api/content/skills/                 the 5 TOS content domains (Table 3.3)
GET    /api/content/modules/                content repository (write: teacher/admin)
GET    /api/content/questions/              item bank (answer key hidden from students)
GET    /api/content/assessments/{id}/       assessment with its full question list (nested, answers hidden)
POST   /api/content/assessments/            [teacher/admin] create a pre/post-test or formative check

POST   /api/interactions/logs/respond/      submit a single item response (quick check)
                                             -> triggers BKT update + async recommendation regen
POST   /api/interactions/logs/event/        log a non-response event (login, content_access, ...)
GET    /api/interactions/logs/              own logs (student) / school logs (teacher/admin)
POST   /api/interactions/results/           submit a full assessment attempt -> auto-scored per-skill
GET    /api/interactions/results/           own results (student) / school results (teacher/admin)

GET    /api/learning/profiles/me/           own learner profile (per-skill mastery)
GET    /api/learning/profiles/              [teacher/admin] full class/school roster (backfilled — every
                                             enrolled student appears, even with zero activity)
GET    /api/learning/profiles/at-risk/      [teacher/admin] at-risk students only
GET    /api/learning/profiles/stats/        [teacher/admin] aggregate stats (total, at-risk %, avg mastery/skill)

GET    /api/recommendations/list/me/        current pending recommendations + explanation_text
GET    /api/recommendations/list/           [teacher/admin] recommendations across their students
POST   /api/recommendations/list/me/refresh/  force-regenerate synchronously

POST   /api/sync/delta/                     offline batch sync (idempotent by client_event_id)
```

Example: a student answers a question, and their recommendations update
with a plain-language explanation:

```bash
curl -X POST http://localhost:8000/api/interactions/logs/respond/ \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"question_id": 1, "submitted_answer": "Keyboard", "response_latency_ms": 4200}'

curl http://localhost:8000/api/recommendations/list/me/refresh/ \
  -X POST -H "Authorization: Bearer $TOKEN"
```

`explanation_text` on the returned recommendation reads, e.g.:

> "Recommended because your current estimated mastery of 'Computing
> Concepts & Digital Literacy' is 72.7% (Bayesian Knowledge Tracing
> estimate). This module is difficulty level 4/5, matching your target
> learning band (level 4/5) — just beyond what you have already mastered,
> consistent with the Zone of Proximal Development."

— directly satisfying the interpretability requirement in Objective 2 and
the explanation_text field specified in the ERD (Section 3.5.4).

## 8. Repository layout

```
melf/
├── melf_core/          # Django project: settings, urls, celery app
├── accounts/           # School, User (roles), auth endpoints
├── content/            # Skill, Module, Assessment, Question + seed_demo command
├── interaction/         # InteractionLog, AssessmentResult, /respond/ endpoint (signal ingestion)
├── learning/            # bkt.py (BKT engine), LearnerProfile, LearnerModelingService, celery tasks
├── recommendations/     # Recommendation model, engine.py (ranking + explanation generator)
├── sync_api/             # Offline delta-sync endpoint + idempotency ledger
├── docker-compose.yml    # Postgres + Redis + web + celery_worker (Figure 3.8)
├── Dockerfile
├── requirements.txt
├── pytest.ini
└── .env.example
```

## 9. Extending toward the full pilot build

Suggested next sprints, following the Agile plan in Section 3.7:

1. **Swap in `pyBKT`** for `learning/bkt.py` if per-skill Bayesian
   parameter *fitting* (rather than fixed priors) is needed — the
   `BKTEngine` interface is designed to make this a drop-in change.
2. **React PWA client** with Workbox offline caching, consuming
   `/api/sync/delta/` for reconciliation.
3. **IRT form equating** (`py-irt`) for the three achievement-test forms.
4. **GitHub Actions CI** running `pytest` + linting on every PR.
5. **Bandwidth compression middleware** once real pilot-site connectivity
   data is available (Section 2.3.6).
