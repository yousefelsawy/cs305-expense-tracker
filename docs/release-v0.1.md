# v0.1 — first complete release

The first version of the Expense Tracker that does everything the assignment asks for, end to end.

## What you can do

- **Accounts** — register and sign in; each account only ever sees its own data. Signing out
  invalidates the token server-side.
- **Categories** — six sensible defaults on registration, then create, rename, recolour and delete
  your own. A category that still has expenses cannot be deleted.
- **Expenses** — add, edit and delete, filter by month, category or free text, paginated.
- **Dashboard** — month total, entry count, average, share by category (donut), six months of
  history, and daily spending for the selected month.
- **Admin** — Django's admin at `/admin/` exposes both tables for inspection.

## Under the hood

- Django 5.2 + DRF, token auth, SQLite, 28 automated tests
- Next.js 16 + React 19 + Tailwind 4 + Recharts, purely client-side against the API
- Every queryset is scoped to the authenticated user (no IDOR), password validators actually run,
  and unique constraints are enforced in the database, not only in the API

## Notable fixes found by pre-release audits

- Password validation was configured but never executed — `password` was accepted. Fixed and
  tested.
- Production settings hardened: `DEBUG=0` now requires a real `SECRET_KEY` and enables HSTS,
  secure cookies and HTTPS redirects.
- The front end treated *any* `/me` failure as "logged out" — an API outage now shows a retry card.
- Dialogs could be dismissed mid-save; delete confirmation now focuses Cancel, not Delete.
- `TruncDate()` on a `DateField` crashed SQLite; month grouping uses the plain date column.

Full findings and fixes: [`docs/audit-log.md`](../docs/audit-log.md).

## Known limits

- No client-side test runner yet (backend is covered).
- Category names are unique per user, case-insensitively; expenses are not soft-deleted.
- Designed for local use: single SQLite file, no background jobs, no email.
