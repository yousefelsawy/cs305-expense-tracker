# Camera map — where to point, in sync with the video script

The code is annotated with camera markers. Each one is a comment on the line **above** the thing to
point at, and carries the timestamp from [`video-10min-script.md`](video-10min-script.md):

```
# 🎬 2:10 · point at: UNIQUE (LOWER(name), user) — case-insensitive, per user
```

## How to jump to one

**Fastest:** `Ctrl+G` in VS Code, type the line number from the table below, `Enter`. The marker is the
line immediately above the code you point at.

**Or search for them:** `Ctrl+F`, enable regex (`.*` button), search

```
🎬 \d
```

then press `Enter` repeatedly to cycle through the markers in file order.

> The Entertainment category uses a 🎬 emoji as its icon (in `seed_demo.py` and `serializers.py`). The
> regex above includes a time, so it never lands on those.

Line numbers below are correct at commit `ac80852`. If the code changes, the **numbers shift but the
marker text does not** — search for the timestamp (`2:10`) instead.

## The map, in recording order

| Time | File | Line | Point at |
|---|---|---|---|
| 1:55 | `backend/expenses/models.py` | 15 | `class Category` — name, colour, emoji, owner |
| 2:10 | `backend/expenses/models.py` | 42 | the `UniqueConstraint` on `Lower("name")` |
| 2:30 | `backend/expenses/models.py` | 69 | `PROTECT` on the category foreign key |
| 2:50 | `backend/expenses/models.py` | 75 | `DecimalField` for the amount |
| 3:05 | `backend/expenses/models.py` | 91 | the `(user, -date)` index |
| 3:20 | `backend/config/urls.py` | 11 | the line that mounts everything under `/api/` |
| 3:25 | `backend/expenses/urls.py` | 20 | `router = DefaultRouter()` and the two `register()` calls |
| 3:30 | `backend/expenses/views.py` | 100 | `class CategoryViewSet` |
| 4:15 | `backend/expenses/serializers.py` | 94 | `validate_category` |
| 4:30 | `backend/expenses/views.py` | 144 | `class ExpenseViewSet` — the filters |
| 5:10 | `backend/expenses/views.py` | 78 | `class LogoutView` |
| 5:30 | `backend/expenses/serializers.py` | 113 | `validate_password` |
| 5:40 | `frontend/lib/api.ts` | 90 | the `Authorization` header |
| 5:50 | `frontend/lib/api.ts` | 119 | the `401` branch |
| 5:55 | `frontend/components/RequireAuth.tsx` | 90 | `caught.isAuthError` |
| 6:15 | `backend/expenses/views.py` | 188 | `class SummaryView` |
| 6:20 | `frontend/app/dashboard/page.tsx` | 82 | the `api.summary(month)` call |
| 6:40 | `frontend/app/dashboard/page.tsx` | 176 | `<SpendingDonut` |
| 7:00 | `frontend/components/charts/TrendChart.tsx` | 22 | the `TrendChart` component |
| 7:10 | `frontend/components/charts/DailyChart.tsx` | 23 | the `DailyChart` component |
| 7:35 | `backend/expenses/tests.py` | 18 | `class ExpenseApiTests` |

## Two notes while recording

**`views.py` is visited out of order.** Line 78 (`LogoutView`, 5:10) is *above* line 100
(`CategoryViewSet`, 3:30). So during Beat 4 you jump to line 100, and during Beat 5 you scroll **up**
to 78. That is expected, not a mistake — `Ctrl+G` makes it one keystroke.

**Line 176 of the dashboard page** is the `<SpendingDonut` element inside the JSX; line 82 is where the
data comes from. In Beat 6 you can show them in either order, but showing 82 first and then scrolling
to 176 tells a better story: data in, charts out.

## Why `/api/` has no folder

A question worth answering on camera, because it confuses anyone coming from Next.js:

- In **Next.js**, folders are routes: `app/dashboard/page.tsx` → `/dashboard`.
- In **Django**, URLs are a lookup table in Python: `config/urls.py` maps `"api/"` to
  `include("expenses.urls")`, and that second file maps `"expenses"` to a viewset.

So `/api/` only exists at runtime. The code that produces it lives in
`backend/config/urls.py` (line 11) and `backend/expenses/urls.py`. Nothing on disk is called `api`.
