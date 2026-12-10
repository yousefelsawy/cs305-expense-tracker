# Live team presentation — draft split (to be written later)

> **Status:** this is the five-block split for the **live team presentation**, kept as a starting point.
> The recorded 10-minute explanation is Youssef's solo video and lives in
> [`video-10min-script.md`](video-10min-script.md) (English) and
> [`video-10min-script.ar.md`](video-10min-script.ar.md) (Egyptian Arabic).
> The live script will be written last, on request; the split and the Q&A bank below still apply.

The purpose of this split is that each person owns one part of the repository, so nobody has to defend
code they did not touch.

Five blocks, one per team member, each about **1 minute 40**. Plus a 30-second intro and a
40-second close. Total ≈ 9:30, leaving room to breathe.

| # | Block | Owner | Files | Time |
|---|---|---|---|---|
| 0 | Intro | Member 1 | — | 0:30 |
| 1 | Data model and migrations | Member 1 | `backend/expenses/models.py`, `migrations/` | 1:40 |
| 2 | API and serializers | Member 2 | `serializers.py`, `views.py`, `urls.py` | 1:40 |
| 3 | Auth and security | Member 3 | `views.py` (auth), `RequireAuth.tsx`, `lib/api.ts` | 1:40 |
| 4 | Dashboard and charts | Member 4 | `views.py` (summary), `components/charts/*` | 1:40 |
| 5 | Front-end UX and release | Member 5 | `app/expenses`, `app/categories`, `.github/workflows`, `README` | 1:40 |
| 6 | Close | Member 1 | — | 0:40 |

---

## Who says what

### Block 0 — Intro (Member 1, 30 s)

> "We built an expense tracker. You record what you spend, and it shows you where the money went —
> by category, by month, and over the last six months. It is a Django REST API with a React front
> end, and we will walk through it in five parts: the data, the API, security, the charts, and the
> screens."

**Show:** the dashboard, already loaded, mouse still.

---

### Block 1 — Data model (Member 1, 1:40)

**Say:**
> "Two tables plus Django's user table. A Category has a name, a colour and an emoji, and belongs to
> one user. An Expense has an amount, a date, a note, and a category.
>
> Two decisions matter. First, category names are unique per user in the database, ignoring case:
> `UNIQUE (LOWER(name), user)`. So one user cannot create 'Food' and 'food', but every user can have
> their own 'Food'. Second, a category that still has expenses cannot be deleted — the foreign key
> uses `PROTECT`. We do not want a delete to silently destroy someone's financial records.
>
> The models are turned into real tables by migrations, which are committed like code."

**Show:** `backend/expenses/models.py`, scroll to the `Meta` class with the constraint, then
`manage.py showmigrations expenses` in a terminal (optional).

**Memorise:** *"Uniqueness and deletion rules are in the database, not only in the API."*

**Likely question:** *Why a decimal for money?* — Because 0.1 + 0.2 is not 0.3 in binary floating
point. Money is stored as `DECIMAL(10,2)` and serialised as a string.

---

### Block 2 — API and serializers (Member 2, 1:40)

**Say:**
> "The API is under `/api/`. For the two models we use DRF viewsets, which generate list, create,
> read, update and delete from about ten lines each. For everything that is not plain CRUD —
> registration, logout, 'who am I', and the dashboard summary — we wrote the view by hand.
>
> Serializers do the validation: the amount must be positive, the colour must be a hex value, and
> an expense cannot be filed under another user's category. Errors come back as a 400 with a message
> per field, which the front end shows under the right input.
>
> Lists are paginated, twenty per page, and can be filtered by month, category or text."

**Show:** the browsable API at `http://127.0.0.1:8000/api/expenses/` (log in via `/admin/` first), or
a prepared terminal with `curl`.

**Memorise:** *"Viewsets for CRUD, hand-written views where the behaviour is not CRUD."*

**Likely question:** *Why not GraphQL?* — The screen needs five fixed aggregates; one REST endpoint
returning them is simpler to build, cache and explain.

---

### Block 3 — Auth and security (Member 3, 1:40)

**Say:**
> "Passwords are hashed by Django — the plain value is never stored — and the validators really run:
> registering the word 'password' is rejected. Signing in returns a random token, which the browser
> sends in the `Authorization` header. Signing out deletes it on the server, so a copied token stops
> working.
>
> The important part is in the views: every queryset starts with `filter(user=request.user)`. If you
> ask for someone else's expense id, it is simply not in your queryset, and you get a 404. We do not
> check permissions after fetching; the data you are allowed to see *is* the query.
>
> On the front end, a guard component checks the token before rendering a protected page, and treats
> only a 401 or 403 as 'you are logged out'. If the server is simply down, it shows a retry, because
> an outage is not a logout."

**Show:** open the browser DevTools → Network, show the `Authorization: Token …` header on a request
(blur the token). Then a second browser profile trying `/api/expenses/1/` → 404 (optional).

**Memorise:** *"You cannot request what is not in your query."*

**Likely question:** *Why not JWT?* — Token auth is simpler, and revocation is trivial: the token is
a row, and logout deletes it.

---

### Block 4 — Dashboard and charts (Member 4, 1:40)

**Say:**
> "The dashboard is one request: `/api/summary/?month=2026-12`. The database does the arithmetic —
> `SUM` grouped by category, by day, and by month — and returns five small arrays.
>
> The front end draws them with Recharts: a donut whose slices carry the category colours, a legend
> with the exact numbers, six bars for the six months, and bars per day. The selected month is cyan
> in the trend chart.
>
> Notice what the browser never does: it never downloads the expense list to add it up. That is the
> difference between a dashboard and a spreadsheet in a browser.
>
> The daily chart uses bars, not a line, because days without spending do not exist in the data — a
> line would draw a slope through them and suggest money moved."

**Show:** dashboard, hover one donut slice and one trend bar to show the tooltip; click **←** once
to show another month.

**Memorise:** *"One request, computed in SQL, drawn by React."*

**Likely question:** *How do you know the numbers are right?* — Unit tests assert exact totals
including month boundaries, and the seed data is deterministic so the same figures appear every time.

---

### Block 5 — Front-end UX and release (Member 5, 1:40)

**Say:**
> "Every list has four states, and we built all of them: loading skeleton, empty, error, and data.
> Forms validate locally first and then show the server's field errors; dialogs cannot be dismissed
> while a request is in flight, and the delete confirmation focuses **Cancel**, not Delete.
>
> Filters live in the URL of the request, pagination has a proper 'page X of Y', and deleting the
> last row of a page steps back instead of asking for a page that no longer exists.
>
> The project is released as `v0.1`: GitHub Actions runs all 28 backend tests plus the front-end
> lint and build on every push, the README explains how to run it, and the release notes list what
> changed. Before releasing we ran three audits — backend, front end, repository — and fixed what
> they found; the log is in `docs/audit-log.md`."

**Show:** the GitHub repository page — CI green tick, the `v0.1` release, `docs/audit-log.md`.

**Memorise:** *"Loading, empty, error, data — every screen has all four."*

**Likely question:** *Did you test the front end?* — Honestly: build, lint and headless screenshot
runs, not interaction tests; that is listed as future work in the report.

---

### Block 6 — Close (Member 1, 40 s)

> "To summarise: two tables with the rules in the database, a REST API that only ever answers about
> your own data, a dashboard computed in SQL, and a front end with real states. The code, the
> screenshots and the audit log are on GitHub at `yousefelsawy/cs305-expense-tracker`. Thank you —
> we are happy to take questions."

---

## Optional 6th beat (if you have 30 spare seconds): the admin

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py seed_demo --admin
```

Then open <http://127.0.0.1:8000/admin/>, log in as `demo / demo12345`, and show **Expenses** filtered
by category. One sentence: *"Django generates this CRUD interface from the models — it is how we
inspect the raw data behind the dashboard."*

Do **not** demo the admin if you are short on time; it is a bonus, not a requirement.

---

## Demo runbook (rehearse this twice)

Open these tabs in this order before you start:

1. `http://localhost:3000/login` — clean, signed out.
2. `http://localhost:3000/dashboard` — will redirect to login; fine.
3. `http://127.0.0.1:8000/admin/` — only if you are doing the admin beat.
4. The GitHub repository page.

Rules for the live demo:

- **Never** type a password quickly on camera; type it slowly or paste it.
- If a page errors, **do not debug it live**. Say "the server is restarting" and move to the next
  prepared tab.
- Do not open DevTools unless a specific question needs it.
- Keep the terminal closed unless you are showing `manage.py test`.

---

## Questions to prepare for

1. **Why Django and not PHP?** — Batteries included: ORM, migrations, auth, admin, security
   middleware. Less hand-written code means fewer places to get security wrong.
2. **Why Next.js if the backend is Django?** — The assignment asks for React; Next.js is React with
   routing. We use it client-side only, so Django remains the only backend.
3. **Where is the database?** — SQLite, `backend/db.sqlite3`, created by migrations. The ORM would
   let us swap to PostgreSQL without changing the code.
4. **How do you prevent two users seeing each other's data?** — Every queryset starts from
   `request.user`; ownership is set server-side on create; serializers reject foreign categories.
5. **What happens if the token is stolen?** — It is valid until logout, which deletes it. We do not
   claim more than that; a production system would add expiry and HTTPS-only cookies.
6. **How is money handled?** — `Decimal(10,2)` in the database, strings over the wire, formatted in
   the UI. Never floats.
7. **What was the hardest bug?** — The `TruncDate` crash on SQLite; explain the cause in one
   sentence (date vs datetime) and the fix.
8. **What would you add next?** — Budgets with alerts, recurring expenses, and client-side tests.
9. **How do you know it works?** — 28 tests, CI on every push, and screenshots of every screen.
10. **What did the AI-assisted process change?** — Be honest: we used tooling to move faster; every
    decision is documented in `AGENTS.md` and `docs/audit-log.md`, and each of us can explain the
    part they own.
