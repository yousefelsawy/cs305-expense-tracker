# 10-minute explanation video — solo script (English)

You record this alone, screen and voice. The professor caps it at **10 minutes but rewards shorter**, so
this script is built for **8:30**, with a marked cut list to reach ~7:00 if you speak slowly.

**Two kinds of timestamp.** Those with a `🎬` marker (see the [camera map](video-camera-map.md)) point at
a line of code — when the script says **2:10**, the code has a comment with `2:10` above the line to
show. The rest (**0:40**, **1:00**, **1:25**, **4:40**…) are *screen* cues: the browser, not the editor.

Rule of thumb: **never read the code out loud**. Point at it, name the idea, move on.

---

## Before you hit record

1. Both servers running, demo data seeded, signed out:
   ```powershell
   cd backend
   ..\.venv\Scripts\python.exe manage.py seed_demo
   ..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
   # second terminal
   cd frontend
   npm run dev
   ```
2. Open these tabs **in this order** so you can switch with `Ctrl+Tab`:
   1. `http://localhost:3000/login`
   2. `http://localhost:3000/dashboard`
   3. `backend/expenses/models.py` in your editor
   4. `backend/expenses/views.py`
   5. `backend/expenses/serializers.py`
   6. `http://127.0.0.1:8000/api/expenses/` (browsable API, after logging into `/admin/`)
   7. GitHub repository page
3. Editor: large font (16–18 pt), no minimap, no AI assistant panel visible.
4. Record at 1080p. One take per beat is fine — you can stitch 5 clips.
5. Speak slightly slower than feels natural. Pause before switching tabs.

---

## Beat 1 — Intro (0:00 – 0:40)

**On screen:** the login page.

**Say:**
> **0:00** — "Hi, I'm Youssef Elsawy from group five. This is our project for CS305, project
> twenty-two: an expense tracker with categories, monthly totals and charts.
>
> **0:20** — "It is a Django REST API with a Next.js React front end. Over the next eight minutes I'll
> show what it does, then how the data is modelled, how the API works, how security is enforced, how the
> charts are computed, and finally the testing and release process. Everything is on GitHub."

---

## Beat 2 — What it does (0:40 – 1:50)

**On screen:** log in (`demo` / `demo12345`) → dashboard.

**Say:**
> **0:40** — "This is the dashboard. Seven thousand seven hundred and four pounds this month, sixteen
> entries, an average of four hundred and eighty-one.
>
> **1:00** — "The donut shows the share of each category — rent is seventy-seven percent — and the legend
> gives the exact number, not just the colour.
>
> **1:10** — "Below, six months of history, and at the bottom, spending per day.
>
> **1:20** — "If I go back a month with the arrows… the whole screen reloads for September. This is one
> API request, not a page refresh."

**Then (1:25):** switch to **Expenses**, add one expense (`250`, Food, today, "demo"), show it appear.

**Say:**
> **1:25** — "Expenses: filterable by month, category and text, paginated, with a create and edit dialog."

**Then (1:40):** delete it, and cancel the confirmation dialog.

**Say:**
> **1:40** — "Deleting asks for confirmation — and notice the confirmation focuses *Cancel*, not Delete."

**Then (1:45):** switch to **Categories** for three seconds.

**Say:**
> **1:45** — "And categories, where each user can rename and recolour their own."

---

## Beat 3 — Data model (1:50 – 3:20)

**On screen:** `backend/expenses/models.py`. Markers at **1:55**, **2:10**, **2:30**, **2:50**, **3:05**.

**Say:**
> **1:55** — "Two tables plus Django's user table. A Category belongs to one user, and has a name, a
> colour and an emoji — the colour and emoji are what the charts use. An Expense belongs to one user and
> one category, with an amount, a date and a note.
>
> **2:10** — "Three decisions matter here, and they appear in this order in the file. First, category
> names are unique per user, ignoring case — this constraint. You cannot have 'Food' and 'food', but every
> user can have their own 'Food'. And note this is enforced by the database, not only by the API, because
> the API is not the only way to write: the admin writes too.
>
> **2:30** — "Second, the category foreign key uses `PROTECT`. If a category still has expenses, deleting
> it fails. We deliberately do not let a delete silently destroy somebody's records.
>
> **2:50** — "Third, the amount is a decimal with two places, not a float, because money must not round
> the way binary floats do.
>
> **3:05** — "And this index on user plus date, because every list request is 'my expenses, newest
> first'. The models became real tables through migrations, which are committed like code."

**Optional (3:15):** the migration file, then `manage.py showmigrations expenses`.

---

## Beat 4 — The API (3:20 – 4:50)

**On screen:** `backend/config/urls.py`, then `backend/expenses/urls.py`, then `views.py`, then
`serializers.py`. Markers at **3:20**, **3:25**, **3:30**, **4:15**, **4:30**.

**Say:**
> **3:20** — "The API lives under `/api/`. Note that this is not a folder — in Django there is no
> directory called api. This line mounts everything under that prefix."
>
> **3:25** — "And this router turns two `register` calls into twelve REST routes."
>
> **3:30** — "For the two models we use DRF viewsets: list, create, read, update and delete are generated
> from about ten lines. For everything that is not plain CRUD — registration, logout, 'who am I', and the
> dashboard summary — the view is written by hand.
>
> **4:15** — "Validation lives in the serializers. This one, `validate_category`, refuses an expense filed
> under another user's category, and it runs on create *and* on update. Errors come back as a four hundred
> with a message per field."
>
> **4:30** — "Filters are query parameters: `?month=2026-12`, `?category=3`, `?search=coffee`. Pagination
> is twenty per page."

**Then (4:40):** the browsable API tab — open `/api/expenses/?month=2026-12`, then
`/api/summary/?month=2026-12`.

**Say:**
> **4:40** — "The browsable API is generated by DRF, so you can explore the endpoints without Postman. And
> this is the one endpoint the dashboard calls: month total, count, average, per-category share, per-day
> series and six months of trend."

---

## Beat 5 — Security (4:50 – 6:10)

**On screen:** `views.py` (**scroll up** — `LogoutView` is above the viewsets), then `serializers.py`,
then `lib/api.ts`, then `RequireAuth.tsx`. Markers at **5:10**, **5:30**, **5:40**, **5:50**, **5:55**.

**Say:**
> **4:50** — "Passwords are hashed by Django, and the validators actually run — registering the word
> 'password' is rejected. Signing in returns a random token, and this is the view that creates it."
>
> **5:10** — "Signing out deletes the token on the server, here, so a copied token stops working.
>
> **5:30** — "And this is the password validation. It is one line, and we shipped without it at first —
> the validators were configured but never called. A test now covers it.
>
> **5:40** — "This is the important part: every queryset starts with `filter(user=request.user)`. If I ask
> for somebody else's expense id, it is not in my queryset, so the answer is four-oh-four. We do not fetch
> data and then check permission — the data we are allowed to see *is* the query."
>
> **5:50** — "On the front end, a guard asks 'who am I' before rendering a protected page. If the token is
> rejected, it is cleared and you go back to the login screen.
>
> **5:55** — "But only for a real authentication error. If the server is simply down, it shows a retry
> card instead, because an outage is not a logout. We learned that the hard way."

---

## Beat 6 — Charts (6:10 – 7:30)

**On screen:** `/api/summary/` JSON, then `views.py` (SummaryView), then the dashboard with a tooltip.
Markers at **6:15**, **6:20**, **6:40**, **7:00**, **7:10**.

**Say:**
> **6:15** — "The dashboard does not download expenses and add them up in JavaScript. The database does
> the arithmetic: `SUM` grouped by category, by day, by month. The browser receives five small arrays."
>
> **6:20** — "On the front end, one call fills the whole screen. This is the only request the dashboard
> makes.
>
> **6:40** — "And these are the charts: a donut that uses each category's colour, so the legend and the
> slices always agree.
>
> **7:00** — "A six-month trend, where the selected month is the cyan bar — so the screen also answers
> 'where does this month sit?'.
>
> **7:10** — "And daily spending as bars, not a line — because days without spending have no row in the
> data, and a line would draw a slope through them and imply money moved when it did not."

---

## Beat 7 — Tests and release (7:30 – 8:30)

**On screen:** `tests.py`, then GitHub → Actions → Releases. Markers at **7:35**.

**Say:**
> **7:35** — "The backend has twenty-eight automated tests. The interesting ones are not the happy paths:
> a second user cannot read, edit or delete another user's data — that returns four-oh-four; a category
> with expenses cannot be deleted; weak passwords are rejected; logging out invalidates the token.
>
> **8:00** — "Before releasing, we ran three audits — backend, front end, and the repository itself — and
> they found real bugs. For example, the password validators were configured but never executed, so
> 'password' was accepted. The log of every finding and fix is in the repository, in `docs/audit-log.md`.
>
> **8:15** — "GitHub Actions now runs the tests plus the front-end build on every push, and the project is
> released as version zero point one."

---

## Beat 8 — Close (8:30 – 9:00)

**On screen:** dashboard, still.

**Say:**
> **8:30** — "To summarise: two tables with the rules in the database, a REST API that only ever answers
> about your own data, a dashboard computed in SQL, and a front end with real loading, empty and error
> states.
>
> **8:50** — "The code, the screenshots and the audit log are on GitHub at yousef-selawy slash
> c-s-three-oh-five-expense-tracker. Thank you for watching."

---

## If you are running long — cut list

Cut in this order until you are under 8 minutes:

1. The categories screen at **1:45** (saves ~10 s).
2. The browsable-API demo at **4:40** — keep only the summary JSON (saves ~25 s).
3. The migration mention at **3:15** (saves ~15 s).
4. The audit story at **8:00** — keep one sentence (saves ~30 s).

Do **not** cut Beat 3 (data model) or Beat 5 (security). Those are what distinguishes the project.

## If something breaks while recording

- **Page fails to load:** say "the API is restarting", wait 3 seconds, retry. If it persists, stop the
  take — do not narrate debugging.
- **Wrong month on the dashboard:** click "This month", continue.
- **You forget your next line:** stop. Re-record from the start of that beat. You are stitching clips
  anyway.
- **Numbers differ from the script** (for example the total): say your number, not the script's. The demo
  data is deterministic, but a stray edit changes it.

## Editing

- Cut pauses, not content. Keep at most 0.5 s of silence between beats.
- No background music. No transitions.
- Add a small lower-third on Beat 1 with your name, ID and group.
- Export 1080p, name it `CS305-expense-tracker-explanation.mp4`.
