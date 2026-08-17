# MELF — Full-Stack Prototype

**Design and Evaluation of a Multi-Signal Learner Modeling Framework for
Adaptive, Interpretable E-Learning Recommendations in Rwanda** — the
working prototype for Objective 3 of the proposal, now with both halves:

- **`melf/`** — Django + DRF backend: BKT learner modeling, interpretable
  recommendation engine, offline delta-sync, JWT auth, role-scoped APIs
  for students/teachers/admins, Postgres/Redis/Celery. See
  `melf/README.md` for the full Chapter 3 architecture mapping.
- **`melf-frontend/`** — React client with three role-based portals:
  **Student** (mastery compass, quick-check quiz, explained
  recommendations, history), **Teacher** (full class roster with
  per-student drill-down, content management, activity log), and
  **Administrator** (learner statistics, user management, school
  management, content management). See `melf-frontend/README.md`.

## Run both together (local dev, no Docker)

**Terminal 1 — backend:**

macOS / Linux:
```bash
cd melf
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Windows (Command Prompt):
```bat
cd melf
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Windows (PowerShell):
```powershell
cd melf
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

> **You must activate the venv (`venv\Scripts\activate...`) before `pip
> install`.** If the prompt doesn't show `(venv)` at the start of the
> line, packages install to your system Python instead of the project's
> venv, and `python manage.py ...` will fail with `ModuleNotFoundError`
> even though pip reported success.
>
> `requirements.txt` intentionally has **no PostgreSQL or gunicorn
> dependency** — the app defaults to SQLite locally, so nothing needs to
> compile. Only use `requirements-postgres.txt` (`pip install -r
> requirements-postgres.txt`) inside Docker or a real Postgres deployment;
> `psycopg2-binary` doesn't ship prebuilt wheels for every Python version,
> and building it from source needs PostgreSQL's `pg_config`, which most
> dev machines don't have.

**Terminal 2 — frontend:**
```bash
cd melf-frontend
npm install
npm run dev
```

Open **http://localhost:5173** and log in with a seeded demo account —
password `DemoPass123!` for all:

| username | role | portal |
|---|---|---|
| `student_demo1`, `student_demo2` | student | Student Portal (`/`) |
| `teacher_demo` | teacher | Teacher Portal (`/teacher`) |
| `admin_demo` | admin | Administrator Portal (`/admin`) |

The frontend is pre-configured (`melf-frontend/.env.example` →
`VITE_API_BASE=http://localhost:8000/api`) to talk to the backend above,
and the backend's CORS settings already allow `http://localhost:5173`.

## What actually happens end-to-end

1. A new student can self-register at `/register` (public sign-up is
   hard-locked to the student role server-side — no one can grant
   themselves teacher/admin access this way) or log in with a seeded
   demo account, landing on their **Dashboard** — a Mastery Compass, one
   spoke per skill domain from the Table of Specifications (Table 3.3),
   showing live BKT mastery estimates.
2. They can either answer a **quick check** question inline, or take a
   full **diagnostic assessment** (multiple items, scored per-skill on
   submission) — both hit the same BKT update pipeline in real time.
3. Recommendations regenerate automatically, each with a plain-language
   `explanation_text` — e.g. *"Recommended because your current estimated
   mastery of 'Networks & Connectivity' is 42.0%... matching your target
   learning band..."* — visible directly on the recommendation card. They
   can also browse the full **Lessons** library independent of what's recommended.
4. If a skill mastery estimate drops below the at-risk threshold, the
   student is flagged, an async Celery alert fires, and the teacher sees
   them immediately on their **Dashboard**'s intervention list.
5. The teacher's **Students** tab lists every student assigned to their
   school — including ones who haven't done anything yet — each
   expandable into that student's mastery compass, recent assessment
   results, and current recommendations. They can add content, create new
   assessments/questions, and check the school's activity log.
6. The administrator sees the same picture rolled up across the whole
   school on **Overview** — total students, at-risk %, average mastery per
   skill — manages student and teacher accounts separately, manages pilot
   schools and content, and monitors platform-wide activity.

This is the full Section 3.5.5 adaptive-recommendation cycle, running
through an actual browser UI across all three roles, not curl commands.

## Portal reference

| Portal | Route | Tabs |
|---|---|---|
| Student | `/` (register at `/register`) | Dashboard · Diagnostic assessment · Lessons · History |
| Teacher | `/teacher` | Dashboard · Students · Content · Activity |
| Administrator | `/admin` | Overview · Manage students · Manage teachers · Schools · Content · System activity |

## Tests

```bash
cd melf && pytest   # 37 tests: BKT engine, recommendation engine, API
                     # permissions per role, delta-sync idempotency,
                     # admin user management, public-registration security,
                     # roster backfill for zero-activity students
cd melf-frontend && npm run build   # verifies the client compiles cleanly
```

## Docker (full pilot topology — backend only)

```bash
cd melf
docker compose up --build
docker compose exec web python manage.py seed_demo
```

Point the frontend's `VITE_API_BASE` at the containerized backend and
`npm run dev` (or `npm run build` + serve `dist/` from any static host)
as usual — the frontend isn't containerized in this prototype; see
"What's not built yet" in `melf/README.md`.
"# Multi_Signal_Learner_Modeling_Framework" 
