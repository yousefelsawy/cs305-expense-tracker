# Expense Tracker — front end

Next.js 16 (App Router) + React 19 + Tailwind 4. Everything is a **Client Component that talks to
the Django REST API**; this app never holds its own data or API routes.

## Run it

The Django backend must be running first (see the root `README.md`):

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Then:

```powershell
cd frontend
npm install        # first time only
npm run dev        # http://localhost:3000
```

Demo login: **demo / demo12345** (after `manage.py seed_demo`).

## Where things live

| Path | Purpose |
|---|---|
| `app/page.tsx` | entry redirect (token → dashboard, else login) |
| `app/login`, `app/register` | auth screens |
| `app/dashboard` | stats, category donut, six-month trend, daily bars |
| `app/expenses` | table, filters, create/edit dialog, delete |
| `app/categories` | category cards, create/edit dialog, guarded delete |
| `app/error.tsx`, `app/not-found.tsx` | route error boundary and 404 |
| `components/RequireAuth.tsx` | route guard + `useUser()` |
| `components/AppShell.tsx` | header, nav, sign-out, page frame |
| `components/charts/` | donut, trend, daily bars, shared tooltip |
| `lib/api.ts` | the only place that calls `fetch` |
| `lib/token.ts` | token in localStorage |
| `lib/types.ts` | API response types |
| `lib/format.ts` | money, month and date formatting |

## Configuration

Copy `.env.example` to `.env.local` if the API is not on `http://127.0.0.1:8000/api`.

## Checks

```powershell
npm run build   # compiles + type-checks + prerenders every route
npm run lint
```
