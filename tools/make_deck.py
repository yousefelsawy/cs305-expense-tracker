"""Build the live-presentation deck as HTML, then print it to PDF.

Each slide is a 1280x720 page, so the deck is dense enough to be read on its own
(the team revises from it) while still being a presentation. Typography, grid and
code panels are CSS; the code is quoted from the real files and coloured by token.

    python tools/make_deck.py            # writes docs/presentation-live.html
    node tools/deck_to_pdf.mjs           # prints docs/presentation-live.pdf
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "presentation-live.html"

TOTAL = 16
PROJECT = "Expense Tracker · CS305 · Project #22"

PY = ("class|def|return|import|from|if|elif|else|for|in|not|and|or|None|True|False|"
      "with|as|lambda|raise|yield|pass|try|except|finally|is")
TS = "const|let|async|await|function|return|new|if|else|throw|try|catch|export|import"
TOKEN = re.compile(
    rf"(#.*$|//.*$)"
    rf"|(\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`)"
    rf"|\b({PY}|{TS})\b"
    rf"|\b(\d+(?:[._]\d+)*)\b",
    re.MULTILINE,
)

CSS = """
:root {
  --bg: #05070e; --panel: #0a101c; --card: #0b1220; --line: #1b2536;
  --fg: #e6edf7; --muted: #93a2b8; --dim: #64748b;
  --cyan: #22d3ee; --violet: #a78bfa; --mint: #34d399; --amber: #fbbf24;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: var(--bg); color: var(--fg);
  font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; }
@page { size: 1280px 720px; margin: 0; }
.slide { position: relative; width: 1280px; height: 720px; padding: 46px 56px 40px;
  page-break-after: always; overflow: hidden; background: var(--bg);
  display: flex; flex-direction: column; }
.slide:last-child { page-break-after: auto; }

/* ---------- header ---------- */
.kicker { font-size: 11px; font-weight: 700; letter-spacing: .2em;
  text-transform: uppercase; color: var(--cyan); }
h1 { font-size: 33px; line-height: 1.14; font-weight: 700; letter-spacing: -.01em;
  margin-top: 8px; }
h1.sm { font-size: 28px; }
.rule { height: 3px; width: 54px; background: var(--cyan); border-radius: 2px;
  margin: 10px 0 0; }
header { margin-bottom: 18px; }

/* ---------- layout ---------- */
.body { flex: 1; display: grid; gap: 20px; align-content: start; min-height: 0; }
.two { display: grid; grid-template-columns: 1.08fr 1fr; gap: 22px; align-items: start; }
.two-even { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; align-items: start; }
.three { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; align-items: start; }
.full { display: grid; grid-template-columns: 1fr; }
.col { display: flex; flex-direction: column; gap: 14px; min-width: 0; }

/* ---------- bullets ---------- */
ul { list-style: none; display: flex; flex-direction: column; gap: 11px; }
li { position: relative; padding-left: 17px; font-size: 14.5px; line-height: 1.5;
  color: var(--muted); }
li::before { content: ""; position: absolute; left: 0; top: 8px; width: 6px; height: 6px;
  border-radius: 50%; background: var(--cyan); }
li b { color: var(--fg); font-weight: 600; }
li code, p code, .card code { font-family: Consolas, monospace; font-size: 12.8px;
  color: var(--cyan); background: rgba(34,211,238,.08); padding: 1px 5px; border-radius: 4px; }
li .sub { display: block; margin-top: 2px; font-size: 13px; color: var(--dim); }

/* ---------- cards ---------- */
.card { background: var(--card); border: 1px solid var(--line); border-radius: 12px;
  padding: 16px 18px; position: relative; }
.card::before { content: ""; position: absolute; top: 0; left: 18px; width: 34px; height: 3px;
  border-radius: 0 0 3px 3px; background: var(--cyan); }
.card.violet::before { background: var(--violet); }
.card.mint::before { background: var(--mint); }
.card.amber::before { background: var(--amber); }
.card h2 { font-size: 13px; font-weight: 700; letter-spacing: .06em; text-transform: uppercase;
  color: var(--fg); margin-bottom: 9px; }
.card p { font-size: 13.5px; line-height: 1.5; color: var(--muted); }
.card p + p { margin-top: 7px; }
.card ul { gap: 7px; }
.card li { font-size: 13px; }

/* ---------- stats ---------- */
.stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
.stat { background: var(--card); border: 1px solid var(--line); border-radius: 12px;
  padding: 12px 14px; }
.stat .n { font-size: 24px; font-weight: 700; color: var(--fg); }
.stat .l { font-size: 11.5px; color: var(--dim); margin-top: 3px; }

/* ---------- code ---------- */
.code { background: #060a12; border: 1px solid var(--line); border-radius: 12px;
  padding: 14px 16px 12px; font-family: Consolas, monospace; font-size: 12.4px;
  line-height: 1.52; overflow: hidden; }
.code .file { font-size: 10.5px; color: var(--dim); margin-bottom: 9px; letter-spacing: .04em; }
.code .ln { display: flex; gap: 12px; white-space: pre; }
.code .no { color: #334155; width: 16px; text-align: right; flex: none; user-select: none; }
.code .tx { color: var(--fg); }
.tok-c { color: #5c6b80; font-style: italic; }
.tok-s { color: var(--mint); }
.tok-k { color: var(--violet); }
.tok-n { color: var(--amber); }

/* ---------- takeaways / footer ---------- */
.take { margin-top: 14px; border-left: 3px solid var(--cyan); padding: 7px 0 7px 13px;
  font-size: 13.5px; color: var(--fg); background: rgba(34,211,238,.05);
  border-radius: 0 8px 8px 0; }
.take b { color: var(--cyan); }
.point { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; margin-top: 12px; }
.point .lead { font-size: 10.5px; letter-spacing: .16em; text-transform: uppercase; color: var(--dim);
  margin-right: 2px; }
.point b { font-family: Consolas, monospace; font-size: 11.5px; font-weight: 400;
  color: var(--cyan); background: rgba(34,211,238,.09); border: 1px solid rgba(34,211,238,.18);
  padding: 3px 8px; border-radius: 6px; }
.point b i { color: var(--dim); font-style: normal; margin-right: 5px; }
footer { display: flex; justify-content: space-between; align-items: center;
  font-size: 10.5px; color: var(--dim); margin-top: 14px; letter-spacing: .04em; }

/* ---------- title slide ---------- */
.title-slide { justify-content: center; }
.title-slide h1 { font-size: 66px; margin-top: 14px; }
.title-slide .lede { font-size: 17px; color: var(--muted); margin-top: 16px; max-width: 720px;
  line-height: 1.55; }
.title-slide .team { margin-top: 26px; font-size: 14px; color: var(--muted); line-height: 1.9; }
.title-slide .team span { color: var(--dim); }
.title-slide .repo { margin-top: 20px; font-size: 13.5px; color: var(--violet); }
.index { position: absolute; right: 56px; top: 150px; width: 340px; }
.index h2 { font-size: 11px; letter-spacing: .18em; color: var(--dim); text-transform: uppercase;
  margin-bottom: 14px; }
.index ol { list-style: none; counter-reset: i; }
.index li { position: relative; counter-increment: i; padding-left: 30px; margin-bottom: 11px;
  font-size: 13px; line-height: 1.45; color: var(--muted); }
.index li::before { content: counter(i, decimal-leading-zero); position: absolute; left: 0; top: 1px;
  font-family: Consolas, monospace; font-size: 11px; color: var(--cyan); }
.index li::after { content: none; }
"""


# --------------------------------------------------------------------------- #
def esc(text: str) -> str:
    return html.escape(text)


def inline(text: str) -> str:
    """Convert `code` and **bold** inside a line of text."""
    text = esc(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return text


def bullets(items: list[str]) -> str:
    rows = []
    for item in items:
        head, sep, rest = item.partition(" — ")
        if sep:
            rows.append(f"<li><b>{inline(head)}</b><span class='sub'>{inline(rest)}</span></li>")
        else:
            rows.append(f"<li>{inline(item)}</li>")
    return "<ul>" + "".join(rows) + "</ul>"


def card(title: str, body: str, tone: str = "") -> str:
    return (f"<div class='card {tone}'><h2>{inline(title)}</h2>"
            f"<p>{inline(body)}</p></div>")


def code(filename: str, lines, start: int = 1, small: bool = False) -> str:
    """A code panel. Entries are either strings (auto-numbered from `start`) or
    (number, text) tuples, so an excerpt can keep the real file line numbers and
    show a gap as (None, "…")."""
    size = "11.4px" if small else "12.4px"
    out = [f"<div class='code' style='font-size:{size}'>"
           f"<div class='file'>{esc(filename)}</div>"]
    for offset, entry in enumerate(lines):
        number, text = entry if isinstance(entry, tuple) else (start + offset, entry)
        pieces, cursor = [], 0
        for match in TOKEN.finditer(text):
            if match.start() > cursor:
                pieces.append(esc(text[cursor:match.start()]))
            cls = ("tok-c" if match.group(1) else "tok-s" if match.group(2)
                   else "tok-k" if match.group(3) else "tok-n")
            pieces.append(f"<span class='{cls}'>{esc(match.group(0))}</span>")
            cursor = match.end()
        if cursor < len(text):
            pieces.append(esc(text[cursor:]))
        body = "".join(pieces) or "&nbsp;"
        gutter = "" if number is None else number
        out.append(f"<div class='ln'><span class='no'>{gutter}</span>"
                   f"<span class='tx'>{body}</span></div>")
    out.append("</div>")
    return "".join(out)


def point_at(items: list[tuple[str, str]]) -> str:
    """A strip of 'line · idea' chips under a code panel."""
    chips = "".join(
        f"<b><i>{esc(line)}</i>{esc(label)}</b>" for line, label in items
    )
    return f"<div class='point'><span class='lead'>Point at</span>{chips}</div>"


def slide(number: int, kicker: str, title: str, body: str,
          take: str = "", small_title: bool = False) -> str:
    heading = f"<h1 class='sm'>{inline(title)}</h1>" if small_title else f"<h1>{inline(title)}</h1>"
    takeaway = f"<div class='take'>{inline(take)}</div>" if take else ""
    return f"""
<section class="slide">
  <header><div class="kicker">{esc(kicker)}</div>{heading}<div class="rule"></div></header>
  <div class="body">{body}</div>
  {takeaway}
  <footer><span>{PROJECT}</span><span>{number} / {TOTAL}</span></footer>
</section>"""


# --------------------------------------------------------------------------- #
slides: list[str] = []

# 1 — title
slides.append(f"""
<section class="slide title-slide">
  <div class="kicker">CS305 — Web Programming · Fall 2026 · Project #22</div>
  <h1>Expense Tracker</h1>
  <div class="lede">Record what you spend, and see where it went. A Django REST API owns the data,
  the rules and every permission; a Next.js React front end renders what it is given.</div>
  <div class="team">
    Youssef Elsawy <span>202401033 (team lead)</span> · Mohamed Elsayed <span>202401201</span><br>
    Marwan Yehia <span>202401049</span> · Abd el Rahman Mahmoud <span>202403803</span><br>
    Omar Saeed <span>202400891</span>
  </div>
  <div class="repo">github.com/yousefelsawy/cs305-expense-tracker</div>
  <div class="index">
    <h2>In this deck</h2>
    <ol>
      <li>What it does, and a live demo</li>
      <li>Architecture: two processes</li>
      <li>The data model, and the code behind its rules</li>
      <li>Accounts and privacy, and the query that enforces it</li>
      <li>The dashboard, computed in SQL</li>
      <li>Tests, CI and the audits that found real bugs</li>
      <li>How to run it · honest limits</li>
    </ol>
  </div>
  <footer><span>{PROJECT}</span><span>1 / {TOTAL}</span></footer>
</section>""")

# 2 — what it does
slides.append(slide(
    2, "What it does", "Know where the money went",
    f"""<div class="two">
      {bullets([
        "Record — amount, category, date, an optional note. Six categories (Food, Groceries, "
        "Transport, Rent, Entertainment, Health) are created for every new account.",
        "Understand — the month's total, how many entries, the average, the share of each "
        "category, six months of history and spending per day.",
        "Browse — filter by month, by category or by free text; the list is paginated twenty "
        "at a time and every row is editable.",
        "Keep private — an account sees only its own numbers. Nothing is shared, nothing is public.",
      ])}
      <div style="display:flex; flex-direction:column; gap:16px">
        {card("Why it exists", "A bank statement lists transactions but never groups them by purpose, and a spreadsheet has to be maintained by hand. This answers one question in a few seconds: what did I spend this month, and on what?", "violet")}
        {card("What it deliberately is not", "Not a budgeting app, not a bank integration, not multi-currency. One person, one currency label (EGP), one question answered well.", "mint")}
      </div>
    </div>""",
    take="**Four fields in, one screen out** — everything else in this deck exists to make that trustworthy."))

# 3 — demo
slides.append(slide(
    3, "Live demo", "Three steps, and what to watch",
    f"""<div class="three">
      {card("1. Sign in", "demo / demo12345 — a token is returned and stored; the dashboard is a protected route, so without a token it redirects.", "violet")}
      {card("2. Dashboard", "7,704.00 EGP this month · 16 entries · 481.50 average · Rent is 77.9 % of the month.", "")}
      {card("3. Add an expense", "250 · Food · today. One save, and every number above moves — without a page reload.", "mint")}
    </div>
    <div class="two-even" style="margin-top:18px">
      {bullets([
        "Watch the donut — the slices use each category's own colour, and the legend gives the exact amount under the percentage, so colour is never the only carrier of meaning.",
        "Watch the daily chart — days with no spending have no bar at all, because they have no row in the data.",
      ])}
      {card("If something goes wrong on stage", "The demo runs on seeded data: `seed_demo --admin --today 2026-12-10` reproduces these exact figures. If the page errors, the API is down, not the front end — say so and move on.", "amber")}
    </div>""",
    take="Every number on that screen came from **one** request: `/api/summary/?month=2026-12`."))

# 4 — architecture
slides.append(slide(
    4, "How it is built", "Two processes, one contract",
    f"""<div class="two-even">
      {card("Front end — Next.js 16 · React 19 · Tailwind 4", "Every page is a client component. There are no Next.js API routes, so Django is the only backend. All HTTP goes through one module, lib/api.ts, which attaches the token, applies a 15-second timeout and turns error bodies into per-field messages.", "")}
      {card("Back end — Django 5.2 · DRF 3.16 · SQLite", "Owns the database, the validation and every permission decision. Viewsets give CRUD for the two models; registration, logout, “who am I” and the summary are hand-written views.", "violet")}
    </div>
    <div class="card" style="margin-top:18px">
      <h2>A request, end to end</h2>
      <div class="stats" style="grid-template-columns:repeat(5,1fr); margin-top:4px">
        <div class="stat"><div class="n" style="font-size:14px;color:var(--cyan)">1 · browser</div><div class="l">sends the token header</div></div>
        <div class="stat"><div class="n" style="font-size:14px;color:var(--cyan)">2 · DRF</div><div class="l">resolves the user, or 401</div></div>
        <div class="stat"><div class="n" style="font-size:14px;color:var(--cyan)">3 · viewset</div><div class="l">filters to that user's rows</div></div>
        <div class="stat"><div class="n" style="font-size:14px;color:var(--cyan)">4 · serializer</div><div class="l">validates the payload</div></div>
        <div class="stat"><div class="n" style="font-size:14px;color:var(--cyan)">5 · JSON</div><div class="l">back to the browser</div></div>
      </div>
    </div>""",
    take="The browser is never trusted: it holds **no** rule, only a token and a renderer."))

# 5 — data model
slides.append(slide(
    5, "Data model", "Two tables, four rules that hold",
    f"""<div class="two-even">
      {card("Category", "`user` · `name` · `color` (hex) · `icon` (emoji) · `created_at`<br><br>Six defaults are created for every new account, so the first expense never requires setup.", "")}
      {card("Expense", "`user` · `category` · `amount` · `date` · `note` · `created_at` · `updated_at`<br><br>Money is stored as a decimal with two places, not a float: 0.1 + 0.2 must not become 0.30000000000000004. The API serialises it as a string; only the JSON summary converts to a number.", "violet")}
    </div>
    <div class="two" style="margin-top:18px">
      {bullets([
        "Unique per user, ignoring case — `UNIQUE (LOWER(name), user)`. One user cannot keep both “Food” and “food”; different users may each keep their own.",
        "A category with expenses cannot be deleted — `on_delete=PROTECT`. Deleting a label must never destroy financial records.",
      ])}
      {bullets([
        "An index on `(user, date DESC)` — every list request is “this user's rows, newest first”.",
        "The amount must be positive (`MinValueValidator(0.01)`) and is serialised as a two-decimal string.",
      ])}
    </div>""",
    take="One of these is a real database index; the other is enforced by the ORM **before** any SQL runs."))

# 6 — code: models
slides.append(slide(
    6, "Data model — code", "The rules live in the schema",
    f"""<div class="two">
      {code("backend/expenses/models.py", [
        (43, "        constraints = ["),
        (47, "            models.UniqueConstraint("),
        (48, '                Lower("name"),'),
        (49, '                "user",'),
        (50, '                name="unique_category_name_per_user",'),
        (51, "            )"),
        (52, "        ]"),
        (None, "…"),
        (70, "    category = models.ForeignKey("),
        (71, "        Category,"),
        (72, "        on_delete=models.PROTECT,"),
        (73, '        related_name="expenses",'),
        (74, "    )"),
        (76, "    amount = models.DecimalField("),
        (77, "        max_digits=10,"),
        (78, "        decimal_places=2,"),
        (79, '        validators=[MinValueValidator(Decimal("0.01"))],'),
        (80, "    )"),
      ])}
      <div style="display:flex; flex-direction:column; gap:14px">
        {card("`Lower(\"name\")` — line 48", "Without this, “Food” and “food” are two rows that look identical in a dropdown and split one budget across two slices of the donut. This one is a real database index, not only a serializer check.", "")}
        {card("`PROTECT` — line 72", "A cascade would delete your expenses along with a label you renamed. PROTECT makes the decision explicit: move the expenses first. Django's delete collector enforces it before any SQL runs.", "violet")}
        {card("`DecimalField` — line 76", "Bounds and scale live on the field, so the API and the admin both validate through them. A raw `objects.create()` skips validators — the SQLite column itself has no CHECK.", "mint")}
      </div>
    </div>{point_at([("48", 'Lower("name")'), ("72", "PROTECT"), ("76", "DecimalField")])}""",
    take="A rule that lives only in application code is a rule someone will eventually bypass."))

# 7 — privacy
slides.append(slide(
    7, "Accounts and privacy", "You cannot ask for what is not yours",
    f"""<div class="two">
      {bullets([
        "The token — 40 random hex characters, stored server-side, sent as `Authorization: Token …`. Signing out deletes the row, so a copied token stops working immediately.",
        "Where it lives — `localStorage` in the browser. The route guard calls `/auth/me/` before rendering a protected page, so a stale token never shows an empty dashboard.",
        "The query — every list, detail, update and delete starts from `request.user`, so a foreign id is simply absent from the result and the API answers 404.",
        "Why 404 and not 403 — a 403 would confirm that the row exists. “Not found” says nothing about other people's data.",
        "Passwords — hashed with PBKDF2 and validated on registration; the word “password” is rejected.",
      ])}
      <div style="display:flex; flex-direction:column; gap:14px">
        {card("Outage is not logout", "The route guard signs you out only on 401/403. A network failure shows a retry card — otherwise stopping the API would silently delete everyone's session.", "amber")}
        {card("What we do not claim", "The token has no expiry; a stolen one works until sign-out. That is a deliberate simplification for a course project, and it is listed under limits.", "")}
      </div>
    </div>""",
    take="The data you are **allowed** to see is the query itself — not a check after the fetch."))

# 8 — code: queryset
slides.append(slide(
    8, "Privacy — code", "The invariant, then the filters",
    f"""<div class="two">
      {code("backend/expenses/views.py", [
        (158, "    def get_queryset(self):"),
        (159, "        queryset = Expense.objects.filter(user=self.request.user).select_related("),
        (160, '            "category"'),
        (161, "        )"),
        (163, '        month = self.request.query_params.get("month")'),
        (164, "        if month:"),
        (165, "            start, end = parse_month(month)"),
        (166, "            queryset = queryset.filter(date__gte=start, date__lt=end)"),
        (None, "…"),
        (184, "        return queryset"),
      ], small=True)}
      <div style="display:flex; flex-direction:column; gap:14px">
        {card("Line 159 — every route", "List, detail, PATCH and DELETE all call this. There is no endpoint where a permission check could be forgotten, because ownership is where the data starts.", "")}
        {card("Lines 163–166 — filters narrow", "`?month=`, `?category=` and `?search=` add conditions to an already-scoped queryset. They cannot reach another user's rows.", "violet")}
        {card("Proven by a test", "The suite asserts GET, PATCH and DELETE on another user's **category** id all return 404. For expenses the same guarantee is checked through the list: a second user's count is 1, not 3.", "mint")}
      </div>
    </div>{point_at([("159", "the filter"), ("163", "?month"), ("184", "return")])}""",
    take="Protection by construction beats protection by discipline."))

# 9 — code: api client
slides.append(slide(
    9, "One place that talks HTTP", "The token, the timeout, the 401",
    f"""<div class="two">
      {code("frontend/lib/api.ts", [
        (89, "  const token = getToken();"),
        (91, '  if (token) headers.set("Authorization", `Token ${token}`);'),
        (95, "    response = await fetch(`${BASE_URL}${path}`, {"),
        (96, "      ...init,"),
        (97, "      headers,"),
        (98, "      // A hung server must not leave the UI spinning forever."),
        (99, "      signal: AbortSignal.timeout(15_000),"),
        (100, "    });"),
        (None, "…"),
        (120, "    if (response.status === 401 && getToken()) {"),
        (121, "      clearToken();"),
        (122, "      onUnauthorized?.();"),
        (123, "    }"),
      ], small=True)}
      <div style="display:flex; flex-direction:column; gap:14px">
        {card("Components never call fetch", "One function owns the base URL, the token header, the timeout and the error mapping — so the API contract exists in exactly one file.", "")}
        {card("Errors become fields", "DRF returns a message per field; `ApiError` carries them through, and each form prints the message under the right input.", "violet")}
        {card("401 is specific", "Only a rejected token clears the session and asks the app to navigate away. A timeout or a dead server renders a retry state.", "amber")}
      </div>
    </div>{point_at([("91", "token header"), ("99", "15 s timeout"), ("120", "the 401 branch")])}""",
    take="One client, one contract, one place to fix a bug."))

# 10 — dashboard
slides.append(slide(
    10, "The dashboard", "One request, computed in SQL",
    f"""<div class="two">
      <div style="display:flex; flex-direction:column; gap:14px">
        {card("What one request returns", "`total`, `count` and `average` — three numbers — plus `by_category`, `by_day` and `trend`, three arrays. The month is a label, not a number.", "")}
        {card("Why not in JavaScript", "Downloading every expense to add it up moves work to the weakest machine and makes the numbers depend on what the browser happened to fetch.", "violet")}
        {card("Why bars for days, not a line", "A day without spending has no row. A line would draw a slope through the gap and imply money moved when it did not.", "mint")}
      </div>
      <div style="background:var(--card); border:1px solid var(--line); border-radius:12px; padding:10px; display:flex; align-items:center; justify-content:center">
        <img src="screenshots/dashboard.png" style="width:100%; border-radius:8px" alt="dashboard">
      </div>
    </div>""",
    take="The browser receives the **answers**, never the rows."))

# 11 — code: summary
slides.append(slide(
    11, "The dashboard — code", "The database does the arithmetic",
    f"""<div class="two">
      {code("backend/expenses/views.py", [
        (209, '        total = expenses.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")'),
        (210, "        count = expenses.count()"),
        (212, "        by_category = ("),
        (213, "            expenses.values("),
        (214, '                "category_id", "category__name", "category__color", "category__icon"'),
        (215, "            )"),
        (216, '            .annotate(total=Sum("amount"))'),
        (217, '            .order_by("-total")'),
        (218, "        )"),
        (None, "…"),
        (254, '                "total": total_float,'),
        (256, '                "average": round(total_float / count, 2) if count else 0.0,'),
      ], small=True)}
      <div style="display:flex; flex-direction:column; gap:14px">
        {card("Line 216 — `values().annotate(Sum)`", "One `GROUP BY category, SUM(amount)`. The number of rows is the number of categories that had spending that month — six in the demo month, fewer in a quiet one.", "")}
        {card("Line 209 — the empty month", "`or Decimal(\"0.00\")` keeps a month with no rows at 0.00 instead of `None`.", "violet")}
        {card("The one exception", "`by_day` groups on the plain `date` column. `TruncDate()` on a `DateField` crashes SQLite — a bug we hit, wrote down, and avoided.", "amber")}
      </div>
    </div>{point_at([("216", "GROUP BY + SUM"), ("209", "empty month"), ("256", "average")])}""",
    take="Aggregation belongs where the data is: **28 rows or 28,000, the UI cost is the same.**"))

# 12 — proof
slides.append(slide(
    12, "Proof", "Proven, not assumed",
    f"""<div class="two">
      {bullets([
        "28 backend tests — isolation (another user's category id returns 404 on GET, PATCH and DELETE; the expense list returns only your own rows, checked by count and by note), validation (weak password, duplicate email, foreign category), aggregation (month boundaries, six zero-filled buckets) and auth (logout invalidates the token).",
        "CI on every push to main or dev, and on every pull request — the 28 tests, the front-end lint and a production build.",
        "CI runs on Python 3.12 with SQLite. A red run is visible on the pull request, but the branch has no protection rule — merging only when green was discipline, not enforcement.",
        "Three pre-release audits — backend, front end and repository. They were run to find defects, and they did.",
      ])}
      <div style="display:flex; flex-direction:column; gap:14px">
        {card("Bug 1 — a control that did nothing", "Password validators were configured but never called, so “password” was accepted with a 201. Fixed by validating in the serializer; a test now proves the difference.", "amber")}
        {card("Bug 2 — the page that vanished", "Deleting the last row of page 2 refreshed a page that no longer existed, and the pagination controls disappeared. Fixed by stepping back first.", "violet")}
        {card("Bug 3 — an outage that logged everyone out", "Any failure of “who am I” was treated as an expired session. Fixed by signing out only on 401/403.", "mint")}
      </div>
    </div>""",
    take="Configuration is not enforcement. A test is what proves the difference."))

# 13 — code: test
slides.append(slide(
    13, "Proof — code", "What a security test looks like",
    f"""<div class="two">
      {code("backend/expenses/tests.py", [
        (88, "    def test_user_only_sees_their_own_expenses(self):"),
        (89, "        Expense.objects.create("),
        (90, '            user=self.alice, category=self.alice_food, amount=Decimal("10.00"),'),
        (91, '            date="2026-12-01", note="lunch",'),
        (92, "        )"),
        (93, "        Expense.objects.create("),
        (94, '            user=self.bob, category=self.bob_food, amount=Decimal("99.00"),'),
        (95, "            date=\"2026-12-01\", note=\"bob's lunch\","),
        (96, "        )"),
        (97, ""),
        (98, "        self.login_as(self.alice)"),
        (99, '        response = self.client.get(reverse("expense-list"))'),
        (100, ""),
        (101, "        self.assertEqual(response.status_code, 200)"),
        (102, '        self.assertEqual(response.data["count"], 1)'),
        (103, '        self.assertEqual(response.data["results"][0]["note"], "lunch")'),
      ], small=True)}
      <div style="display:flex; flex-direction:column; gap:14px">
        {card("What it asserts", "Two users, two expenses, one API call — and Alice sees a count of one. Not “it returned 200”, but the number that proves isolation.", "")}
        {card("Line 103 — the sneaky assertion", "It also checks the one row is *her* note. A count of one would pass even if the wrong row leaked.", "violet")}
        {card("The pattern repeats", "The same shape covers categories, PATCH and DELETE — that is why 28 tests exist rather than 5.", "mint")}
      </div>
    </div>{point_at([("98", "act as Alice"), ("99", "one API call"), ("102", "count == 1")])}""",
    take="If a permission claim has no test, it is a **wish**, not a guarantee."))

# 14 — run
slides.append(slide(
    14, "Run it yourself", "Four commands and a seed",
    f"""<div class="two">
      {code("terminal", [
        "git clone https://github.com/yousefelsawy/cs305-expense-tracker.git",
        "cd cs305-expense-tracker",
        "",
        "# backend — Python 3.12+",
        "py -m venv .venv",
        ".venv/Scripts/python.exe -m pip install -r backend/requirements.txt",
        "cd backend",
        "../.venv/Scripts/python.exe manage.py migrate",
        "../.venv/Scripts/python.exe manage.py seed_demo --admin --today 2026-12-10",
        "../.venv/Scripts/python.exe manage.py runserver 127.0.0.1:8000",
        "",
        "# front end — second terminal, Node 20.9+",
        "cd frontend && npm install && npm run dev",
      ], start=1)}
      <div style="display:flex; flex-direction:column; gap:14px">
        {card("Open localhost:3000", "Sign in with demo / demo12345. `/admin/` also works with the same account because the seed used `--admin`.", "")}
        {card("Why `--today` matters", "Sample dates are generated relative to today, so the totals drift with the calendar. Pinning 2026-12-10 reproduces the figures in this deck exactly.", "violet")}
        {card("Three dependencies", "Django 5.2, Django REST Framework 3.16, django-cors-headers 4.7 — pinned in backend/requirements.txt.", "mint")}
      </div>
    </div>""",
    take="If it does not run in four commands, nobody will run it."))

# 15 — limits
slides.append(slide(
    15, "Honest limits", "What is not there, and what we would do next",
    f"""<div class="two">
      {bullets([
        "No deployment — production settings exist (`DEBUG=0` requires a real secret key and enables HTTPS/HSTS) but no host is configured.",
        "No client-side tests — the front end is covered by the type-checking build, lint and screenshots, not by interaction tests.",
        "No budgets or recurring expenses — the two features users ask for first.",
        "SQLite — right for this project; a real deployment would move to PostgreSQL without touching the ORM code.",
        "One currency label — amounts are plain decimals with EGP in the UI, not a currency-aware type.",
      ])}
      <div style="display:flex; flex-direction:column; gap:14px">
        {card("If we had one more week", "Budget per category with an alert at 80 %, recurring expenses, and a client test runner (Playwright) around the three main flows.", "violet")}
        {card("What we would keep", "The ownership-in-the-queryset pattern and the audit habit: three reviews found three real bugs before a grader could.", "mint")}
      </div>
    </div>""",
    take="Naming the gaps is part of the work, not a confession."))

# 16 — close
slides.append(f"""
<section class="slide title-slide">
  <div class="kicker">Thank you</div>
  <h1>Four things worth remembering</h1>
  <div class="lede">
    Permission belongs in the query, not in the view.<br>
    Rules that must always hold live in the database.<br>
    Aggregation belongs where the data is.<br>
    A claim without a test is a wish.
  </div>
  <div class="repo" style="margin-top:34px">github.com/yousefelsawy/cs305-expense-tracker</div>
  <div class="team" style="margin-top:14px">Questions welcome — the code, the report and the audit log are all public.</div>
  <footer><span>{PROJECT}</span><span>16 / {TOTAL}</span></footer>
</section>""")

document = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Expense Tracker — CS305</title>
<style>{CSS}</style>
</head>
<body>
{''.join(slides)}
</body>
</html>"""

OUT.write_text(document, encoding="utf-8")
print(f"wrote {OUT.relative_to(ROOT)} with {len(slides)} slides")
