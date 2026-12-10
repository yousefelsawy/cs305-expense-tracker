# AGENTS.md — how we work in this repo

Living document. **Every new working rule agreed in conversation is written here in the same turn**, before any
further work. It is the first file a new session (or a teammate) should read.

## 1. The project

- **Course:** CS305 — Web Programming, Fall 2026.
- **Assignment:** project **#22 — Expense Tracker** from `Projects List.docx` (the "hard" tier, 21–30).
- **Marks:** hard project = **15** of the 25 project/assignment marks (≈15% of the course).
- **Required feature text:** *"Expense tracker: categories, monthly totals, and charts, exposed through a REST API with a React front end."*
- **Stack:** Django 5.2 + Django REST Framework (backend, SQLite) and Next.js 16 (React 19 front end).
- **Team:** 5 students.

### Division of labour (important)

- **Implementation:** the user and the agent build the whole project together. The other team members do **not** write code.
- **Presentation:** after the build is finished, the 10-minute explanation is **split across the 5 team members**, so each person must be able to explain one part of the site credibly. That is a design constraint on the code: it must be separable into ~5 clearly explainable blocks (see §8).

### Deliverables (what we are actually graded on)

1. **Written part** — Title, Introduction, Overview, Steps, Code.
2. **1-minute short video** — the app in action.
3. **Explanation video, ≤10 minutes** — how it works, split across the team.

The written part and the videos are deliverables in their own right, not afterthoughts. Code that cannot be explained on camera is not finished.

## 2. Non-negotiables

1. **The user must understand every part.** For each file or feature: what it does, why it is written that way, and how to demo it. No unexplained magic, no copy-pasted incantations.
2. **Deep audit for every feature before "done".** Not just "it renders" — permissions, validation, error paths, empty states, loading states, tests. Use the checklist in §6.
3. **Git is part of the work, not a formality.** Branch per feature, reviewed PR into `dev`, `main` only holds working releases.
4. **Public GitHub repository**, single repo containing backend + frontend.
5. **Never commit**: `.venv/`, `node_modules/`, `db.sqlite3`, `.env`, secrets, `__pycache__`, `.next/`.
6. **No dead code and no half-features on `main`.** If it is not finished, it stays on its feature branch.
7. **Both dev servers stay running in background jobs** when work finishes (see §3), so the user can open the app without starting anything.
8. **Every front-end feature ends with a screenshot pasted into the final reply** (see §6), captured with the headless browser — never claim a screen looks right without looking at it.
9. **Deep audits are delegated to a subagent**, not done in this conversation's context (see §6). The main agent implements, the subagent audits, the main agent fixes and records.

## 3. Environment facts (already set up)

| Thing | Where / value |
|---|---|
| Python | 3.14.2, interpreter `py -3.14` |
| Virtualenv | `.venv/` at repo root (already created and populated) |
| Django | 5.2.20 (LTS) |
| DRF | 3.16.1 |
| Backend folder | `backend/` (settings module `config`) |
| Database | `backend/db.sqlite3` (local, git-ignored) |
| Frontend | `frontend/` (Next.js 16 App Router, client-side React + Tailwind 4, npm) |
| Screenshot tool | `tools/screenshots/` (Playwright, headless Chromium) |
| Screenshots out | `docs/screenshots/*.png` (committed — used in the report and PRs) |
| Backend URL | http://127.0.0.1:8000 |
| Frontend URL | http://localhost:3000 |
| GitHub (public) | https://github.com/yousefelsawy/cs305-expense-tracker |
| Git identity | `yousefelsawy` / `yosefelsawy201066@gmail.com` (global config) |

### Commands

```powershell
# backend
cd backend
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py seed_demo
..\.venv\Scripts\python.exe manage.py test
..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000

# frontend
cd frontend
npm run dev        # http://localhost:3000
npm run build      # compile + type-check + prerender
npm run lint

# screenshots (both servers must be running, demo data seeded)
node tools/screenshots/capture.mjs dashboard
```

Demo account created by `seed_demo`: **demo / demo12345** (105 expenses over six months, deterministic).

### Servers run as background jobs

When a turn ends, leave **both** servers running as background jobs:
`manage.py runserver 127.0.0.1:8000` and `npm run dev` (port 3000). The user opens them directly; do not make
them start anything by hand. Before starting, check for an already-running job to avoid "port already in use".

### Environment gotchas (learned the hard way — do not rediscover)

- **Package installs need approval.** The sandbox blocks `pip`/`npm` writes to their own temp dirs; an escalated one-shot run is required. Do not recreate `.venv` (its `ensurepip` step fails under the sandbox).
- **`npm run build` / `npm run dev` need a wider run**: Next.js spawns workers and the sandbox reports `spawn EPERM`. The same applies to Playwright launching Chromium.
- **`TruncDate()` on a `DateField` crashes SQLite** (`user-defined function raised exception`): Django's UDF calls `date.replace(tzinfo=...)`. Group by the plain `date` column instead. `TruncMonth()` is fine.
- **Emoji look garbled in the Windows console** — that is console encoding, not the data. Check the browser/JSON, not the terminal.
- Files under `G:\yosef\Projects\web-university-project-fall-2026` may need the ACL repair (already applied once).
- **React 19 lint rule `react-hooks/set-state-in-effect`**: no `setState` directly in an effect body. Derive loading state or set it from promise callbacks.

### Pushing to GitHub (sandbox workaround)

`gh` is logged in as `yousefelsawy`, but the sandbox blocks git credential helpers (shell-based helpers die with
"couldn't create signal pipe") and the local `~/.ssh/id_ed25519` key is **not registered** on GitHub, so plain
`git push` fails. Push with a one-shot auth header; the token is never written to disk or to the remote URL:

```powershell
$b64 = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("x-access-token:" + (gh auth token).Trim()))
git -c "http.https://github.com/.extraheader=AUTHORIZATION: basic $b64" push origin <branch>
```

Permanent fix (one command, user's own key, needs their consent): `gh ssh-key add $env:USERPROFILE\.ssh\id_ed25519.pub -t "this laptop"`, then `git remote set-url origin git@github.com:yousefelsawy/cs305-expense-tracker.git`.
PRs work normally: `gh pr create --base dev --head <branch>`.

## 4. Layout

```
backend/
  manage.py
  requirements.txt
  config/            settings, root urls, wsgi/asgi
  expenses/          models, serializers, views, urls, admin, tests, migrations
    management/commands/seed_demo.py
frontend/
  app/               routes: /, /login, /register, /dashboard
  components/        RequireAuth, AppShell, AuthLayout, FormField
  lib/               api.ts, token.ts, types.ts, format.ts
tools/screenshots/   Playwright capture script (not part of the app)
docs/                audit log, screenshots, report material
.venv/
AGENTS.md  README.md  .gitignore
```

## 5. Git workflow

Branches:

- `main` — stable, always runnable, only receives merges from `dev` at milestones. Tag releases (`v0.1`, `v0.2`, ...).
- `dev` — integration branch; features land here first.
- `feat/<short-name>`, `fix/<short-name>`, `docs/<short-name>`, `chore/<short-name>` — one branch per unit of work, branched from `dev`.

Rules:

1. Never commit directly to `main`. Keep `dev` green.
2. Small commits, imperative subject, Conventional-Commits style: `feat(api): add summary endpoint`, `fix(ui): show error when amount is empty`.
3. Every feature branch ends in a **pull request into `dev`** with: what changed, how it was tested, a screenshot for UI changes, and any follow-ups.
4. Squash-merge the PR; delete the branch after merge.
5. `dev` → `main` only when the milestone is demo-able end to end; tag it.
6. Commit messages and PRs are in English.

### PR template (paste into each PR)

```markdown
## What
Short description of the change.

## Why
Which requirement / rubric line it serves.

## How tested
- [ ] `manage.py test` green
- [ ] `npm run build` + `npm run lint` green
- [ ] screenshot captured and attached
- [ ] permission check with a second user
- [ ] error/empty state checked

## Follow-ups
Anything deliberately left out.
```

## 6. Definition of done (per feature) — the audit

A feature is done only when **all** of these hold:

- [ ] Works in the browser as a real user, not just in tests.
- [ ] **Authorization:** a second user cannot read or modify the data (IDOR check).
- [ ] **Validation:** bad input (empty, negative, wrong type, huge) shows a readable error.
- [ ] **States:** loading, empty, and error states exist on screen.
- [ ] **Tests:** automated test added or updated; the whole suite is green.
- [ ] **No regressions:** previously working screens still work.
- [ ] **Code quality:** no dead code, no debug `print`/`console.log`, consistent naming, docstrings/comments where the logic is not obvious.
- [ ] **Docs:** README / API table / report steps updated.
- [ ] **Git:** committed on a feature branch, PR opened into `dev`, CI/manual checks listed.
- [ ] **Screenshot:** captured with the headless browser and pasted into the final reply.

Record each audit in `docs/audit-log.md` (one entry per feature: date, branch/PR, what was checked, issues found and fixed).

### Visual verification (screenshots)

The agent has no eyes on the desktop, so every front-end change is checked the same way:

1. Both servers running; demo data seeded (`manage.py seed_demo`).
2. `node tools/screenshots/capture.mjs dashboard` (or `login`, `expenses`) — headless Chromium logs in as the
   demo user and writes a full-page PNG to `docs/screenshots/<name>.png`.
3. Look at the PNG with `read_image` **before** calling the feature done. A blank or broken render is a bug.
4. Paste it into the final reply with `![name](docs/screenshots/<name>.png)` so the user sees the result immediately.
5. Commit the PNG: it is also the screenshot required by the PR and the report.

If the capture script itself fails (server down, selector changed), fix the script — never ship a front-end change
without a screenshot.

### Deep audit runs in a subagent

The main agent implements and self-checks; a **fresh subagent** then audits, so the review does not consume the
working conversation's context and does not inherit its assumptions.

1. Spawn one audit subagent per feature (`subagent`, not `subagent_fork`) with a self-contained brief:
   the goal of the feature, the files changed, the API contract, the §6 checklist, and the fact that its job is to
   find defects, not to rewrite the feature.
2. The subagent returns a verdict plus concrete, file-and-line defects ranked by severity. It must not "fix" the
   code itself; the main agent fixes, so the implementer stays accountable.
3. The main agent fixes the findings, re-runs the checks, and records `audit -> findings -> fixes` in
   `docs/audit-log.md`.
4. Only then: commit, PR, squash-merge.

Checks the subagent can run without extra permissions: `git diff dev...HEAD`, reading files, `manage.py test`
(works confined), and reading the PNGs in `docs/screenshots/`. Builds and headless captures need a wider run, so
the main agent runs those and hands the subagent the artifacts.

## 7. API contract (keep in sync with the code)

Base URL: `/api/` — all endpoints require `Authorization: Token <key>` except register/login.

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/auth/register/` | create user, returns token |
| POST | `/api/auth/login/` | username+password → token |
| POST | `/api/auth/logout/` | delete the caller's token |
| GET | `/api/auth/me/` | current user |
| GET/POST | `/api/categories/` | list / create category |
| GET/PUT/PATCH/DELETE | `/api/categories/<id>/` | category detail (delete blocked while it has expenses) |
| GET/POST | `/api/expenses/` | list (paginated, 20) / create |
| GET/PUT/PATCH/DELETE | `/api/expenses/<id>/` | expense detail |
| GET | `/api/summary/?month=YYYY-MM` | month total, per-category share, per-day series, 6-month trend |

Filters on `/api/expenses/`: `?month=YYYY-MM`, `?category=<id>`, `?search=<text>`.

## 8. Code conventions

- **Every queryset starts from `request.user`.** Never trust an ID from the URL or body to decide access.
- Ownership is set in `perform_create` from the authenticated user, never from client input.
- Validation lives in serializers; business rules that must always hold live in the model (DB constraints).
- Aggregates are computed in SQL (`Sum`, `annotate`), not by downloading rows into Python/JS.
- Front end: no business logic duplicated in React — it renders what the API returns.
- All HTTP goes through `frontend/lib/api.ts`; components never call `fetch` directly.
- Small functions with one reason to change; comments explain *why*, not *what*.

### Presentation split (fill in before the video)

Each member owns one explainable block, so the 10-minute video divides cleanly:

1. **Data model & migrations** — `expenses/models.py`, why two tables, constraints, indexes.
2. **API & serializers** — endpoints, validation, pagination, DRF responses.
3. **Auth & security** — tokens, per-user isolation, CSRF, password hashing.
4. **Dashboard & charts** — summary endpoint → React charts.
5. **Frontend UX + deployment** — forms, states, build, README/demo.

## 9. Status

- [x] Project chosen (#22) and stack decided.
- [x] Django project, models, migrations, admin, seed command.
- [x] REST API: auth, categories, expenses, summary; 20 tests green; verified over HTTP.
- [x] Next.js shell: API client, guard, login/register (PR #1).
- [x] Dark ink theme with neon accents (PR #2).
- [x] Dashboard charts + month selector (PR #3).
- [x] Donut legend colour key (PR #4).
- [x] Expenses screen: table, filters, form, delete (PR #5).
- [x] Category management: list, create, rename, recolour, guarded delete (PR #6).
- [ ] `dev → main` release tagged `v0.1`.
- [ ] Report, 1-minute video, 10-minute split presentation.

Every merged feature has an `audit -> findings -> fixes` entry in `docs/audit-log.md`.

