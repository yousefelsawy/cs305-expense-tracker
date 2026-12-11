# Expense Tracker

**CS305 — Web Programming, Fall 2026**

**Project #22 — "Expense tracker: categories, monthly totals, and charts, exposed through a REST API with a React front end."**

**Repository:** [github.com/yousefelsawy/cs305-expense-tracker](https://github.com/yousefelsawy/cs305-expense-tracker)

## Team

| Name | ID |
|---|---|
| Youssef Elsawy (team lead) | 202401033 |
| Mohamed Elsayed | 202401201 |
| Marwan Yehia | 202401049 |
| Abd el Rahman Mahmoud | 202403803 |
| Omar Saeed | 202400891 |

---

## 1. Introduction

People rarely know where their money went. A bank statement lists transactions but does not group
them by purpose, and a spreadsheet has to be maintained by hand. The goal of this project was to
build a small web application that answers one question in a few seconds: *what did I spend this
month, and on what?*

The application lets a user record an expense (amount, category, date, optional note), browse and
edit them, and see a dashboard with the month's total, the share of each category, the last six
months, and daily spending. Every user has a private account: nothing they record is visible to
anybody else.

This report describes what was built, how it was built, the code that carries the important ideas,
and the problems that came up along the way.

---

## 2. Overview

### 2.1 What the application does

- **Accounts.** Register or sign in. Passwords are hashed, and the session is a token that is
  invalidated on sign-out.
- **Categories.** Six categories are created automatically for every new account (Food, Groceries,
  Transport, Rent, Entertainment, Health). They can be renamed, recoloured, given an emoji, or
  deleted — but not while they still contain expenses.
- **Expenses.** Create, edit and delete. The list can be filtered by month, by category and by text,
  and is paginated.
- **Dashboard.** Month total, number of entries, average, share by category (donut), six-month trend
  (bars) and daily spending (bars).
- **Admin.** Django's admin site exposes both tables for inspection.

### 2.2 Screens

![Dashboard](screenshots/dashboard.png)

![Expenses](screenshots/expenses.png)

![Categories](screenshots/categories.png)

### 2.3 Architecture

The application is split into two processes:

- a **Django REST API** that owns the database and every rule about who may see what;
- a **Next.js React front end** that is a pure client: it never talks to the database and holds no
  business logic. It asks the API for JSON and draws it.

Requests are authenticated with a token sent in the `Authorization` header. Because the two
processes run on different ports, the API explicitly allows the front-end origin (CORS).

The important consequence of this split is that the browser cannot be trusted with anything: every
permission decision happens on the server, and the front end simply renders what it is given.

### 2.4 Technology choices

**Django 5.2 + Django REST Framework.** Django provides the ORM, migrations, authentication,
password hashing, CSRF protection and an admin site out of the box. Compared with writing the same
things by hand in PHP, that removed a large amount of insecure boilerplate. Django REST Framework
adds serializers (validation), viewsets (CRUD) and token authentication.

**SQLite.** A single file, no server to install, and more than enough for a course project. The ORM
means the code would not change if the database were swapped for PostgreSQL.

**Next.js 16 + React 19.** The assignment asks for a React front end. Next.js was chosen because it
was already familiar, and it is used strictly in client-side mode: every page is a client component
calling the API. No Next.js API routes are used, so Django remains the only backend.

**Tailwind CSS 4** for styling and **Recharts** for the charts. Both keep the rendering code short
and readable.

### 2.5 Data model

Two tables plus Django's built-in user table.

**Category**: `user`, `name`, `color` (hex), `icon` (emoji), `created_at`.
Rules enforced by the database:

- `UNIQUE (LOWER(name), user)` — one user cannot have "Food" and "food"; different users can both
  have their own "Food".
- Deleting a category is blocked at the model level (`on_delete=PROTECT`) while expenses reference
  it.

**Expense**: `user`, `category`, `amount` (decimal, 2 places), `date`, `note`, `created_at`,
`updated_at`.
Rules:

- an index on `(user, date DESC)` because every list request is "this user, newest first";
- the amount must be positive (validator), and is stored as a decimal, never a float.

### 2.6 API surface

All routes live under `/api/`. Everything requires `Authorization: Token <key>` except register and
login.

- `POST /auth/register/` — create an account, returns a token
- `POST /auth/login/` — username + password → token
- `POST /auth/logout/` — delete the caller's token
- `GET /auth/me/` — the current user
- `GET|POST /categories/`, `GET|PATCH|DELETE /categories/<id>/`
- `GET|POST /expenses/`, `GET|PUT|PATCH|DELETE /expenses/<id>/` with `?month=YYYY-MM`, `?category=<id>`, `?search=<text>`
- `GET /summary/?month=YYYY-MM` — every number the dashboard needs, in one response

---

## 3. Steps

These are the steps that produced the project, in the order they were taken.

1. **Create the environment.** A virtual environment and three dependencies
   (`django`, `djangorestframework`, `django-cors-headers`), pinned in `backend/requirements.txt`.
2. **Create the Django project and app.** Configuration in `backend/config/`, the domain logic in
   `backend/expenses/`.
3. **Write the models** (`expenses/models.py`): `Category` and `Expense`, with the constraints and
   the index described above.
4. **Generate and apply migrations.** `manage.py makemigrations` turns the models into a migration
   file, `manage.py migrate` applies it to the database. The migration is committed like code.
5. **Register the models in the admin** (`expenses/admin.py`), giving a working CRUD interface for
   free.
6. **Write the serializers** (`expenses/serializers.py`): field validation, ownership checks, and
   password hashing on registration.
7. **Write the API views** (`expenses/views.py`): viewsets for CRUD, hand-written views for
   registration, logout, "who am I" and the summary aggregation.
8. **Wire the URLs** (`expenses/urls.py`) with a DRF router plus explicit auth routes.
9. **Write tests** (`expenses/tests.py`) for permissions, validation, filtering and aggregation.
10. **Write a seed command** (`management/commands/seed_demo.py`) that creates a demo account with
    six months of sample data — deterministic once the date is pinned with `--today`, so the dashboard
    and the videos always show the same figures.
11. **Create the Next.js application** in `frontend/` (App Router, TypeScript, Tailwind).
12. **Write the API client** (`lib/api.ts`): one `request()` function that attaches the token,
    handles timeouts, and converts error responses into a typed `ApiError`.
13. **Build the auth screens and the route guard** (`app/login`, `app/register`,
    `components/RequireAuth.tsx`).
14. **Build the dashboard** (`app/dashboard/page.tsx`, `components/charts/*`).
15. **Build the expenses screen** (`app/expenses/page.tsx`, `components/ExpenseForm.tsx`) with
    filters, pagination and a delete confirmation.
16. **Build the categories screen** (`app/categories/page.tsx`, `components/CategoryForm.tsx`).
17. **Add a screenshot pipeline** (`tools/screenshots/`) with Playwright, used to verify every screen
    and to produce the images in this report.
18. **Run pre-release audits**, fix what they found (section 6), add a CI workflow, and tag `v0.1`.

---

## 4. Code highlights

### 4.1 Ownership is enforced by the queryset, not by the URL

```python
class ExpenseViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        queryset = Expense.objects.filter(user=self.request.user).select_related("category")
        ...
```

Every list, detail, update and delete request starts from the caller's own rows. If the client asks
for somebody else's expense id, the row is not in the queryset, so the API answers 404. It is not
possible to forget a permission check on one endpoint, because the permission is the starting point
of the data.

### 4.2 The database computes the dashboard

```python
by_category = (
    expenses.values("category_id", "category__name", "category__color", "category__icon")
    .annotate(total=Sum("amount"))
    .order_by("-total")
)
```

The summary endpoint returns the total, the average, the per-category share, the per-day series and
a six-month trend. All of that is `SUM`/`GROUP BY` work done by SQLite. The browser receives three
arrays and three numbers, and draws them; it never downloads a list of expenses to add up in
JavaScript.

### 4.3 A validation rule that is also a database rule

```python
constraints = [
    models.UniqueConstraint(
        Lower("name"),
        "user",
        name="unique_category_name_per_user",
    )
]
```

Categories must be unique per user, ignoring case. This is enforced in the database as well as in
the serializer, because the API is not the only way to write: the Django admin and any future
script also go through the ORM. A check that exists only in application code is a check that will
eventually be bypassed.

### 4.4 One place that talks HTTP

```ts
const token = getToken();
if (token) headers.set("Authorization", `Token ${token}`);

const response = await fetch(`${BASE_URL}${path}`, {
  ...init,
  headers,
  signal: AbortSignal.timeout(15_000),
});
```

All front-end requests go through `lib/api.ts`. That single function attaches the token, turns a
network failure or a timeout into a readable message, converts DRF error bodies into per-field
messages the forms can display, and clears the session when the token is rejected. Components never
call `fetch` themselves, so the API contract lives in one file.

---

## 5. Testing and quality

The backend has **28 automated tests**. They are not only happy-path tests; the interesting ones
prove the security and the maths:

- a second user cannot read, edit or delete another user's expenses or categories (404);
- an expense cannot be filed under another user's category (400 on POST *and* on PATCH);
- a category that still has expenses cannot be deleted (400, and the row survives);
- the month filter excludes the first day of the next month; the six-month trend always has six
  buckets, including empty ones;
- weak and common passwords are rejected; a duplicate email is rejected;
- logging out invalidates the token, and reusing it returns 401.

The front end is verified by building it (`npm run build` type-checks every route), by linting, and
by a headless Playwright script that logs in and screenshots each screen, failing the run if the
browser console reports an error.

A continuous integration workflow runs all of this on GitHub on every push to `main` or `dev`, and on
every pull request.

---

## 6. Problems encountered, and what they taught

**Truncation crashed the database.** Grouping expenses by day with Django's `TruncDate()` produced
`user-defined function raised exception` on SQLite. The cause: the column is a `DateField`, so the
value is a date, and Django's SQLite helper tried to call `date.replace(tzinfo=...)`, which dates do
not have. The fix was to group by the date column itself — it is already a day. *Lesson: know what
your data is; do not apply a datetime function to a date.*

**A security control that did nothing.** Django's password validators were configured in settings,
but registration used `create_user()`, which hashes the password without validating it. The string
`password` was accepted with a 201. The fix was an explicit `validate_password()` call in the
serializer. *Lesson: configuration is not enforcement, and a test is what proves the difference.*

**The page that no longer existed.** After deleting the last row of page 2, the screen refreshed
page 2, which the API answered with `404 Invalid page` — and the pagination controls disappeared,
leaving the user stuck. Fixed by stepping back a page before refreshing. *Lesson: pagination has
edges that only appear with real data.*

**Dialogs that closed while saving.** Clicking the backdrop during a save hid the dialog but let the
request finish, so a "cancelled" delete still deleted. Fixed by ignoring the backdrop while a
request is in flight. *Lesson: a cancel button that does not cancel is worse than no cancel button.*

**An outage that logged everyone out.** The route guard treated *any* failure of "who am I" as an
expired session, so stopping the API deleted the token and sent the user to the login screen. Fixed
by signing out only on 401/403 and showing a retry card otherwise. *Lesson: distinguish "you are not
allowed" from "I could not ask".*

Several of these were found by three independent audits performed before the release — one on the
backend, one on the front end, one on the repository itself. Their findings and fixes are recorded
in `docs/audit-log.md`. That habit (audit before shipping, not after) is the most transferable thing
this project produced.

---

## 7. Limitations and future work

- **No client-side test runner.** The front end is covered by build, lint and screenshots, not by
  automated interaction tests.
- **SQLite.** Perfectly adequate here, but a real deployment would use PostgreSQL.
- **No deployment.** Everything runs locally; the settings support a production mode
  (`DEBUG=0` requires a real `SECRET_KEY` and enables HTTPS/HSTS), but no host is configured.
- **Categories cannot be merged.** Deleting one requires moving its expenses first, which is correct
  but inconvenient at scale.
- **No recurring expenses or budgets** — natural next features.

---

## 8. Conclusion

The project delivers what the assignment asks for: categories, monthly totals and charts, exposed
through a REST API and consumed by a React front end. Beyond the feature list, it produced three
things worth more than the code: an understanding of why authorization belongs in the query rather
than in the view, a habit of proving security claims with tests, and a release process that caught
real defects before a grader could.

---

## 9. How to run it

```bash
# get the code
git clone https://github.com/yousefelsawy/cs305-expense-tracker.git
cd cs305-expense-tracker

# backend (from the repository root; needs Python 3.12 or newer)
py -m venv .venv
.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
cd backend
../.venv/Scripts/python.exe manage.py migrate
../.venv/Scripts/python.exe manage.py seed_demo --admin --today 2026-12-10
../.venv/Scripts/python.exe manage.py runserver 127.0.0.1:8000
```

```bash
# front end (second terminal, from the repository root)
cd frontend
npm install
npm run dev
```

Open <http://localhost:3000> and sign in with **demo / demo12345**.
