# Expense Tracker — CS305 Web Programming

A full-stack expense tracker: users record expenses in categories and get a monthly dashboard with
totals, a per-category breakdown, and charts.

- **Backend:** Django 5.2 + Django REST Framework (token auth, SQLite)
- **Frontend:** Next.js (React)
- **Course:** CS305 — Web Programming, Fall 2026 · project #22 of `Projects List.docx`

## Features

- Register / log in, per-user data isolation
- Categories with colour + emoji
- Expenses: create, edit, delete, filter by month, category, or text
- Dashboard: month total, average, per-category share, per-day series, six-month trend
- Free Django admin at `/admin/` for browsing the raw data

## Quick start

### 1. Backend

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt

cd backend
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py seed_demo
..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Demo account: **demo / demo12345** (105 sample expenses over six months).
API docs: browse <http://127.0.0.1:8000/api/expenses/> after logging in at `/admin/`, or use a token.

### 2. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open <http://localhost:3000>.

### 3. Tests

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py test
```

## API overview

All routes live under `/api/` and need `Authorization: Token <key>` unless noted.

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/auth/register/` | create account, returns token (public) |
| POST | `/api/auth/login/` | username + password → token (public) |
| POST | `/api/auth/logout/` | invalidate token |
| GET | `/api/auth/me/` | current user |
| GET/POST | `/api/categories/` | list / create |
| GET/PUT/PATCH/DELETE | `/api/categories/<id>/` | detail |
| GET/POST | `/api/expenses/` | list (`?month=YYYY-MM&category=<id>&search=<text>`) / create |
| GET/PUT/PATCH/DELETE | `/api/expenses/<id>/` | detail |
| GET | `/api/summary/?month=YYYY-MM` | dashboard aggregates |

## Layout

```
backend/    Django project (`config`) and the `expenses` app
frontend/   Next.js front end
docs/       report material, diagrams, audit log
```

## Notes

- `AGENTS.md` documents the workflow, conventions, and definition of done for every feature.
- Never commit `.venv/`, `db.sqlite3`, `node_modules/`, or `.env`.
