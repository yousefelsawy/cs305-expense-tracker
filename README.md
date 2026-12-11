# Expense Tracker

A full-stack expense tracker: record what you spend, see where the money goes.

![Dashboard](docs/screenshots/dashboard.png)

Users record expenses in colour-coded categories and get a monthly dashboard with totals, a
category breakdown, a six-month trend and daily spending. Everything the charts show is aggregated
by the database and delivered over a REST API.

- **Backend:** Django 5.2 + Django REST Framework, SQLite, token authentication
- **Frontend:** Next.js 16 (App Router) + React 19 + Tailwind 4, charts with Recharts
- **Course:** CS305 — Web Programming, Fall 2026 · project #22
- **Releases:** [v1.1](https://github.com/yousefelsawy/cs305-expense-tracker/releases/tag/v1.1) (docs) · [v1.0](https://github.com/yousefelsawy/cs305-expense-tracker/releases/tag/v1.0) — the submitted version

## Features

- Register / sign in — per-user data isolation, tokens invalidated on sign out
- Categories with colour and emoji, editable and protected from deletion while in use
- Expenses: create, edit, delete, filter by month, category or text, paginated
- Dashboard: month totals, average, category share, six-month trend, daily spending
- Django admin at `/admin/` for browsing the raw data

## Prerequisites

- **Python 3.12+** (developed on 3.14)
- **Node.js 20.9+** and npm (developed on 24)
- Windows commands are shown; on macOS/Linux replace `.\.venv\Scripts\python.exe` with
  `.venv/bin/python` and `py -3.14` with `python3`.

## Quick start

### 1. Backend

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt

cd backend
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py seed_demo --admin
..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

`seed_demo --admin` creates the demo account **demo / demo12345** with 105 sample expenses and
staff access. Use `--admin` only locally if you want to open <http://127.0.0.1:8000/admin/>.

The sample dates are generated relative to **today**, so the totals change with the day you seed. Add
`--today 2026-12-10` to reproduce exactly the figures in the screenshots (7,704.00 for December 2026):

```powershell
..\.venv\Scripts\python.exe manage.py seed_demo --admin --today 2026-12-10
```

### 2. Frontend

Open a **second terminal at the repository root**:

```powershell
cd frontend
npm install
npm run dev
```

Then open <http://localhost:3000> and sign in with **demo / demo12345**.

The API URL defaults to `http://127.0.0.1:8000/api`. If yours differs, copy
`frontend/.env.example` to `frontend/.env.local` and edit `NEXT_PUBLIC_API_URL`.

### 3. Tests

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py test
```

## API

Base URL `/api/`. Everything needs `Authorization: Token <key>` except register and login.

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/auth/register/` | create account, returns token (public) |
| POST | `/api/auth/login/` | username + password → token (public) |
| POST | `/api/auth/logout/` | invalidate the caller's token |
| GET | `/api/auth/me/` | current user |
| GET/POST | `/api/categories/` | list / create |
| GET/PATCH/DELETE | `/api/categories/<id>/` | detail (delete blocked while it has expenses) |
| GET/POST | `/api/expenses/` | list / create — filters: `?month=YYYY-MM&category=<id>&search=<text>` |
| GET/PUT/PATCH/DELETE | `/api/expenses/<id>/` | detail |
| GET | `/api/summary/?month=YYYY-MM` | dashboard aggregates |

## How it fits together

```
Browser (React, client components)
   │  fetch + "Authorization: Token …"
   ▼
Django REST API  ──►  SQLite
   │
   └─ the same database backs the Django admin
```

The front end holds no business logic: it renders what `/api/summary/` returns. Every API queryset
is filtered by the authenticated user, so one account cannot read or change another's data.

## Layout

```
backend/            Django project `config` + app `expenses` (models, serializers, views, tests)
frontend/           Next.js routes, components, API client
docs/               audit log and screenshots used in the report
tools/screenshots/  Playwright script that captures the screens (optional)
```

## Screenshots

| | |
|---|---|
| Login | ![Login](docs/screenshots/login.png) |
| Expenses | ![Expenses](docs/screenshots/expenses.png) |
| Categories | ![Categories](docs/screenshots/categories.png) |

## Licence

MIT — see [LICENSE](LICENSE).
