# 10-minute explanation video — solo script (English)

You record this alone, screen and voice. The professor caps it at **10 minutes and accepts shorter**, so
this script is built for **about 8:45**, with a cut list that gets you to ~8:00. That leaves roughly
75 seconds of slack under the cap — enough to breathe, not enough to ramble.

**Two kinds of timestamp.** Those with a `🎬` marker (see the [camera map](video-camera-map.md)) point at
a line of code — when the script says **2:10**, the code has a comment with `2:10` above the line to
show. The rest (**0:40**, **1:00**, **1:25**, **6:40**…) are *screen* cues: the browser, not the editor.

Rule of thumb: **never read the code out loud**. Point at it, name the idea, move on.

> **Record while December 2026 is still the current month.** The seed is pinned to 2026-12-10 so the
> totals are reproducible, but the dashboard always opens on *today's* month. The numbers below
> (7,704 / 16 / 481.50 / 77.9 %) are December 2026; in January the dashboard opens on an empty month.

---

## Before you hit record

1. **Servers are already running** (Django on 8000, Next.js on 3000). If one died, restart it:

   ```powershell
   cd backend; ..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000   # terminal 1
   cd frontend; npm run dev                                                      # terminal 2
   ```

2. **Re-seed with the pinned anchor and admin rights.** Two flags, both load-bearing:

   - `--admin` — the browsable-API demo at **4:40** needs a staff login; a plain `seed_demo` *removes*
     that flag from the account.
   - `--today 2026-12-10` — the sample dates are generated **relative to today**, so seeding on another
     day produces different totals and every number in this script goes stale. The pin reproduces exactly
     7,704.00 / 16 / 481.50 / 77.9 %.

   ```powershell
   cd backend
   ..\.venv\Scripts\python.exe manage.py seed_demo --admin --today 2026-12-10
   ```

3. **Sign out in the browser first.** The login page redirects to the dashboard if a token is stored, so
   "signed out" has to be true, not assumed.

4. **Open these tabs in this order** (`Ctrl+Tab` cycles forward; `Ctrl+P` in the editor finds a file
   faster than a tab hunt):

   | # | Tab | Used at |
   |---|---|---|
   | 1 | `http://localhost:3000/login` | 0:40 |
   | 2 | `backend/expenses/models.py` | 1:55–3:05 |
   | 3 | `backend/config/urls.py` | 3:20 |
   | 4 | `backend/expenses/urls.py` | 3:25 |
   | 5 | `backend/expenses/views.py` | 3:30, 4:30, 4:50, 5:10, 5:40, 6:15 |
   | 6 | `backend/expenses/serializers.py` | 4:15, 5:30 |
   | 7 | `http://127.0.0.1:8000/api/expenses/?month=2026-12` | 4:40 |
   | 8 | `frontend/lib/api.ts` | 5:50 |
   | 9 | `frontend/components/RequireAuth.tsx` | 5:55 |
   | 10 | `frontend/app/dashboard/page.tsx` | 6:20, 6:25 |
   | 11 | `frontend/components/charts/TrendChart.tsx` | 7:00 |
   | 12 | `frontend/components/charts/DailyChart.tsx` | 7:10 |
   | 13 | `backend/expenses/tests.py` | 7:35 |
   | 14 | The GitHub repository page | 8:15 |

   Before recording, log into `http://127.0.0.1:8000/admin/` once in tab 7 — that session is what makes
   the browsable API render instead of returning 401.

5. Editor: large font (16–18 pt), no minimap, no AI assistant panel visible.
6. Record at 1080p. One take per beat is fine — there are eight beats.
7. Speak slightly slower than feels natural. Pause before switching tabs.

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

> This is the **tightest beat in the script**: ~51 s of speech in a 70 s window, and the create dialog
> alone needs 15–25 s of clicking. Rehearse it once. If you overrun by 15 s, keep going — the slack is
> under the 10-minute cap, and the later timestamps are guides, not a metronome.

**Say:**
> **0:40** — "This is the dashboard. Seven thousand seven hundred and four pounds this month, sixteen
> entries, an average of four eighty-one fifty.
>
> **1:00** — "The donut shows the share of each category — rent is just under seventy-eight percent —
> and the legend gives the exact number, not just the colour.
>
> **1:10** — "Below, six months of history, and at the bottom, spending per day.
>
> **1:20** — "If I go back one month with the arrow… the whole screen reloads for November. This is one
> API request, not a page refresh."

**Then (1:25):** switch to **Expenses** and add one expense — `250`, Food, today, note "demo". Type
quickly and skip the note if you are behind.

**Say:**
> **1:25** — "Expenses: filterable by month, category and text, paginated, with a create and edit dialog."

**Then (1:40):** click **Delete** on the new row.

**Say:**
> **1:40** — "Deleting asks for confirmation — and notice the confirmation focuses *Cancel*, not Delete."

**Then (1:44):** press **Delete** in the dialog to confirm. The row disappears and the numbers return to
exactly what you quoted at 0:40.

**Say:**
> **1:44** — "I'll confirm it, so the demo data stays exactly as it was seeded."

**Then (1:47):** switch to **Categories** for a couple of seconds.

**Say:**
> **1:47** — "And categories, where each user can rename and recolour their own."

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
> the way binary floats do. That guarantee is enforced by Django and the API, which serialise it as a
> string with two decimals.
>
> **3:05** — "And this index on user plus date, because every list request is 'my expenses, newest
> first'. The models became real tables through migrations, which are committed like code."

**Optional (an action, no spoken line):** open the migration file, then `manage.py showmigrations
expenses`. Cut this first if you are behind.

---

## Beat 4 — The API (3:20 – 4:50)

**On screen:** `config/urls.py` (3:20) → `expenses/urls.py` (3:25) → `views.py` (3:30) →
`serializers.py` (4:15) → **back to `views.py`** (4:30) → the browsable API in the browser (4:40).
Markers at **3:20**, **3:25**, **3:30**, **4:15**, **4:30**.

**Say:**
> **3:20** — "The API lives under `/api/`. Note that this is not a folder — in Django there is no
> directory called api. This line mounts everything under that prefix."
>
> **3:25** — "And this router turns two `register` calls into twelve REST operations — six per resource."
>
> **3:30** — "For the two models we use DRF viewsets: list, create, read, update and delete come from
> about ten lines of configuration. The class itself is longer, because of the filters and the ownership
> override. Everything that is not plain CRUD — registration, logout, 'who am I', and the dashboard
> summary — is written by hand."
>
> **4:15** — "Validation lives in the serializers. This one, `validate_category`, refuses an expense filed
> under another user's category, and it runs on create *and* on update. Errors come back as a four hundred
> with a message per field."
>
> **4:30** — "Back in the viewset: filters are query parameters — `?month=2026-12`, `?category=3`,
> `?search=coffee` — and pagination is twenty per page."

**Then (4:40):** the browsable API tab. Open `/api/expenses/?month=2026-12`, then
`/api/summary/?month=2026-12`.

**Say:**
> **4:40** — "The browsable API is generated by DRF, so you can explore the endpoints without Postman.
> And this is the data endpoint the dashboard calls: month total, count, average, per-category share,
> per-day series and six months of trend."

---

## Beat 5 — Security (4:50 – 6:10)

**On screen:** `views.py` — `RegisterView` (4:50) and `LogoutView` (5:10) are **above** the viewsets, so
start near the top of the file; then `serializers.py` (5:30), back to `views.py` for `get_queryset`
(5:40), then `lib/api.ts` (5:50) and `RequireAuth.tsx` (5:55). Markers at **4:50**, **5:10**, **5:30**,
**5:40**, **5:50**, **5:55**.

**Say:**
> **4:50** — "Passwords are hashed by Django, and the validators actually run — registering the word
> 'password' is rejected. Registering returns a random token, and this is the view that creates it.
>
> **5:10** — "Signing out deletes the token on the server, here, so a copied token stops working.
>
> **5:30** — "And this is the password validation. It is one line, and we shipped without it at first —
> the validators were configured but never called. A test now covers it.
>
> **5:40** — "This is the important part: every queryset starts with `filter(user=request.user)`. If I ask
> for somebody else's expense id, it is not in my queryset, so the answer is four-oh-four. We do not fetch
> data and then check permission — the data we are allowed to see *is* the query.
>
> **5:50** — "On the front end, every request carries the token in this header. If it comes back rejected,
> it is cleared and you return to the login screen.
>
> **5:55** — "And a guard asks 'who am I' before rendering a protected page — but only a real
> authentication error signs you out. If the server is simply down, it shows a retry card, because an
> outage is not a logout. We learned that the hard way."

---

## Beat 6 — Charts (6:10 – 7:30)

**On screen:** `/api/summary/` JSON (6:15) → `views.py` `SummaryView` (6:15) → `dashboard/page.tsx`
(6:20 and 6:25) → **the dashboard in the browser**, hovering the donut and then the trend (6:40, 6:50) →
`TrendChart.tsx` (7:00) → `DailyChart.tsx` (7:10). Markers at **6:15**, **6:20**, **6:25**, **7:00**,
**7:10**.

**Say:**
> **6:15** — "The dashboard does not download expenses and add them up in JavaScript. The database does
> the arithmetic: `SUM` grouped by category, by day, by month. The browser receives three arrays and four
> numbers.
>
> **6:20** — "On the front end, one call fills the whole screen. This is the only *data* request the
> dashboard makes — the route guard also asks 'who am I' once.
>
> **6:25** — "And the same object feeds all three views: the donut from the category share, the trend
> from six months, the bars from the daily series.

**Then (6:40), in the browser:** hover one donut slice, then one trend bar.

> **6:40** — "These are the charts: the donut uses each category's own colour, so the legend and the
> slices always agree.
>
> **6:50** — "And the six-month trend highlights the selected month in cyan — so the screen also answers
> 'where does this month sit?'."

**Say (7:00, back in the editor):**
> **7:00** — "Here is how that highlight is drawn — the selected month gets the cyan fill.
>
> **7:10** — "And daily spending is bars, not a line — because days without spending have no row in the
> data, and a line would draw a slope through them and imply money moved when it did not."

---

## Beat 7 — Tests and release (7:30 – 8:30)

**On screen:** `tests.py` (7:35), then GitHub → Actions → Releases (8:15). Marker at **7:35**.

**Say:**
> **7:35** — "The backend has twenty-eight automated tests. The interesting ones are not the happy paths:
> a second user cannot read, edit or delete another user's data — that returns four-oh-four; a category
> with expenses cannot be deleted; weak passwords are rejected; logging out invalidates the token.
>
> **8:00** — "Before releasing, we ran three audits — backend, front end, and the repository itself — and
> they found real bugs. For example, the password validators were configured but never executed, so
> 'password' was accepted. The log of every finding and fix is in the repository, in `docs/audit-log.md`.
>
> **8:15** — "GitHub Actions runs the tests plus the front-end build on every push to main or dev, and on
> every pull request. The project is released as version zero point one."

---

## Beat 8 — Close (8:30 – 9:00)

**On screen:** dashboard, still.

**Say:**
> **8:30** — "To summarise: two tables with the rules in the database, a REST API that only ever answers
> about your own data, a dashboard computed in SQL, and a front end with real loading, empty and error
> states.
>
> **8:50** — "The code, the screenshots and the audit log are on GitHub at yousefelsawy slash
> c-s-three-oh-five-expense-tracker. Thank you for watching."

---

## If you are running long — cut list

Cut in this order; together they save **45–60 seconds**, taking ~8:45 down to ~7:50:

1. The categories stop at **1:47** — saves ~7 s.
2. The browsable-API demo at **4:40**, keeping only the summary JSON — saves ~15 s.
3. The migration mention at the end of **3:05** — saves ~15 s.
4. The audit story at **8:00**, reduced to one sentence — saves ~20 s.

Do **not** cut Beat 3 (data model) or Beat 5 (security). Those are what distinguishes the project.

## If something breaks while recording

- **Page fails to load:** say "the API is restarting", wait 3 seconds, retry. If it persists, stop the
  take — do not narrate debugging.
- **The browsable API shows 401 at 4:40:** you are not logged into `/admin/` in that browser profile.
  Skip the beat and re-record it afterwards — do not debug on camera.
- **Wrong month on the dashboard:** click "This month", continue.
- **You forget your next line:** stop. Re-record from the start of that beat. You are stitching clips
  anyway.
- **Numbers differ from the script:** say your number, not the script's. If you added an expense and did
  not delete it, the December figures rise by that amount — either delete it or re-run
  `seed_demo --admin` before Beat 6.

## Editing

- Cut pauses, not content. Keep at most 0.5 s of silence between beats.
- No background music. No transitions.
- Add a small lower-third on Beat 1 with your name, ID and group.
- Export 1080p, name it `CS305-expense-tracker-explanation.mp4`.
