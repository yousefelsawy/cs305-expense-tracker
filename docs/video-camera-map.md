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

The table below is generated from the markers by `python tools/camera_map.py`, so re-run that after
any edit instead of fixing numbers by hand. If a number is ever stale, search for the timestamp
(`2:10`) — the marker text itself never moves.

## The map, in recording order

| Time | File | Line | Point at |
|---|---|---|---|
| 1:55 | `backend/expenses/models.py` | 15 | "class Category" (name, colour, emoji, owner) |
| 2:10 | `backend/expenses/models.py` | 42 | UNIQUE (LOWER(name), user) — case-insensitive, per user |
| 2:30 | `backend/expenses/models.py` | 69 | PROTECT — a category with expenses cannot be deleted |
| 2:50 | `backend/expenses/models.py` | 75 | DecimalField — money is a decimal, never a float |
| 3:05 | `backend/expenses/models.py` | 91 | the (user, -date) index behind every list request |
| 3:20 | `backend/config/urls.py` | 11 | "/api/" is a URL prefix, not a folder. It lives here. |
| 3:25 | `backend/expenses/urls.py` | 20 | two register() calls become twelve REST routes |
| 3:30 | `backend/expenses/views.py` | 101 | a viewset is CRUD in about ten lines |
| 4:15 | `backend/expenses/serializers.py` | 94 | another user's category is rejected, on POST and on PATCH |
| 4:30 | `backend/expenses/views.py` | 145 | filters are query parameters (?month, ?category, ?search) |
| 4:50 | `backend/expenses/views.py` | 58 | the view that hashes the password and returns a token |
| 5:10 | `backend/expenses/views.py` | 79 | logout deletes the token on the server |
| 5:30 | `backend/expenses/serializers.py` | 113 | Django's validators actually run here (they did not, once) |
| 5:40 | `backend/expenses/views.py` | 157 | the invariant — every queryset starts from request.user |
| 5:50 | `frontend/lib/api.ts` | 90 | the token header attached to every request |
| 5:50 | `frontend/lib/api.ts` | 119 | 401 clears the session; an outage does not |
| 5:55 | `frontend/components/RequireAuth.tsx` | 90 | only a real auth error signs the user out |
| 6:15 | `backend/expenses/views.py` | 190 | one endpoint, and SQL does the arithmetic |
| 6:20 | `frontend/app/dashboard/page.tsx` | 82 | one request feeds every chart on this screen |
| 6:25 | `frontend/app/dashboard/page.tsx` | 176 | the same summary object feeds the donut, the trend and the daily bars |
| 7:00 | `frontend/components/charts/TrendChart.tsx` | 22 | the selected month is the cyan bar |
| 7:10 | `frontend/components/charts/DailyChart.tsx` | 23 | bars, not a line — empty days have no row |
| 7:35 | `backend/expenses/tests.py` | 18 | 28 tests; "the interesting ones are not happy paths" |

## Two notes while recording

**`views.py` is visited out of order.** `LogoutView` (**5:10**) sits *above* `CategoryViewSet`
(**3:30**), and `RegisterView` (**4:50**) is above both. So Beat 4 jumps down the file, then Beat 5
scrolls back **up**. That is expected, not a mistake — `Ctrl+G` makes it one keystroke per stop:

- **3:30** → `CategoryViewSet`
- **4:30** → `ExpenseViewSet`
- **4:50** → `RegisterView` (scroll up)
- **5:10** → `LogoutView` (still up)
- **5:40** → `ExpenseViewSet.get_queryset` (back down)
- **6:15** → `SummaryView` (back down)

**Line numbers move when the code changes.** That is why the table above is generated from the markers
by `python tools/camera_map.py` — re-run it after any edit instead of fixing numbers by hand. The
marker text never moves, so searching for the timestamp always works even if the numbers are stale.

**Line 176 of the dashboard page** is the `<SpendingDonut` element inside the JSX; line 82 is where the
data comes from. In Beat 6 you can show them in either order, but showing 82 first and then scrolling
to 176 tells a better story: data in, charts out.

## Why `/api/` has no folder

A question worth answering on camera, because it confuses anyone coming from Next.js:

- In **Next.js**, folders are routes: `app/dashboard/page.tsx` → `/dashboard`.
- In **Django**, URLs are a lookup table in Python: `config/urls.py` maps `"api/"` to
  `include("expenses.urls")`, and that second file maps `"expenses"` to a viewset.

So `/api/` only exists at runtime. The code that produces it lives in
`backend/config/urls.py` (line 12) and `backend/expenses/urls.py`. Nothing on disk is called `api`.
