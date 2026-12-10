# Audit log

One entry per feature, following the definition of done in `AGENTS.md` §6.
This file is also raw material for the report's "problems found and fixed" section.

---

## 2026-12-10 — Backend foundation (models, migrations, admin, seed)

**Branch:** `dev` (initial scaffold)

**Checked**

- Migrations apply on a clean database (`manage.py migrate`).
- `Category` refuses a duplicate name for the same user (DB unique constraint).
- `Category` with expenses cannot be deleted (`PROTECT` → API returns 400, not 500).
- `seed_demo` is idempotent: re-running resets the demo user's data, no duplicates.
- Admin screens list, filter and search both models.

**Issues found and fixed**

- None yet at this layer.

---

## 2026-12-10 — REST API (auth, categories, expenses, summary)

**Branch:** `dev` (initial scaffold)

**Checked**

- 10 automated tests green: auth required, login returns token, register creates user,
  cross-user isolation on list, foreign-category rejection, month filter, invalid month → 400,
  summary maths, category delete protection, category ownership on create.
- Verified over real HTTP with the dev server: login → token → `/auth/me/`, `/summary/`, `/expenses/`.
- Pagination returns `count` / `next` / `previous` / `results`.
- Summary returns month total, count, average, per-category share, per-day series, 6-month trend.

**Issues found and fixed**

- **`TruncDate` on a `DateField` crashed SQLite** with `user-defined function raised exception`.
  Cause: the value is a date-only string, Django's `typecast_timestamp()` returns a `date`, and the
  SQLite UDF then calls `date.replace(tzinfo=...)`, which does not exist on `date`.
  Fix: `date` is already a day bucket — group by `values("date")` instead of truncating.
  Test `test_summary_aggregates_the_selected_month` now covers it.

**Known gaps (deliberate, next iteration)**

- No rate limiting on login; acceptable for a course project, worth mentioning in the report.
- Summary is not cached; fine at this data size.
