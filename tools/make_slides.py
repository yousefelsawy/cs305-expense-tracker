"""Build the live-presentation deck (docs/presentation-live.pptx).

16 slides: the narrative plus six code panels the team can study from. Code is
quoted from the real files (marked as excerpts where lines are omitted) and
coloured by token, so it reads like an editor rather than a screenshot.

    python tools/make_slides.py
"""
from __future__ import annotations

import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "presentation-live.pptx"

BG = RGBColor(0x05, 0x07, 0x0E)
CARD = RGBColor(0x0F, 0x17, 0x2A)
PANEL = RGBColor(0x0A, 0x10, 0x1C)
FG = RGBColor(0xE2, 0xE8, 0xF0)
MUTED = RGBColor(0x94, 0xA3, 0xB8)
DIM = RGBColor(0x64, 0x74, 0x8B)
CYAN = RGBColor(0x22, 0xD3, 0xEE)
VIOLET = RGBColor(0xA7, 0x8B, 0xFA)
MINT = RGBColor(0x34, 0xD3, 0x99)
AMBER = RGBColor(0xFB, 0xBF, 0x24)

W = Inches(13.333)
H = Inches(7.5)
FONT = "Segoe UI"
MONO = "Consolas"

# token -> colour for the code panels
PY_KEYWORDS = (
    "class|def|return|import|from|if|elif|else|for|in|not|and|or|None|True|False|"
    "with|as|lambda|raise|yield|pass|try|except|finally|is"
)
TS_KEYWORDS = "const|let|async|await|function|return|new|if|else|throw|try|catch|export|import"
TOKEN = re.compile(
    rf"(#.*$|//.*$)"                       # 1 comment
    rf"|(\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`)"  # 2 string
    rf"|\b({PY_KEYWORDS}|{TS_KEYWORDS})\b"  # 3 keyword
    rf"|\b(\d+(?:[._]\d+)*)\b",            # 4 number
    re.MULTILINE,
)

prs = Presentation()
prs.slide_width = W
prs.slide_height = H
blank = prs.slide_layouts[6]


def textbox(slide, left, top, width, height, text, size=24, bold=False,
            color=FG, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font=FONT,
            line_spacing=1.1):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.line_spacing = line_spacing
    run = paragraph.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    return box


def accent(slide, left, top, width=Inches(1.1), height=Inches(0.1), color=CYAN):
    bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    bar.line.fill.background()
    bar.shadow.inherit = False


def new_slide():
    slide = prs.slides.add_slide(blank)
    background = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
    background.fill.solid()
    background.fill.fore_color.rgb = BG
    background.line.fill.background()
    background.shadow.inherit = False

    number = len(prs.slides)
    if number > 1:
        textbox(slide, Inches(12.15), Inches(6.95), Inches(0.8), Inches(0.35),
                str(number), size=11, color=DIM, align=PP_ALIGN.RIGHT)
    return slide


def header(slide, kicker, title, size=42):
    accent(slide, Inches(0.9), Inches(0.8))
    textbox(slide, Inches(0.9), Inches(0.95), Inches(11.5), Inches(0.4),
            kicker.upper(), size=13, bold=True, color=CYAN)
    textbox(slide, Inches(0.9), Inches(1.28), Inches(11.6), Inches(1.0),
            title, size=size, bold=True)


def bullets(slide, left, top, width, items, size=21):
    offset = 0
    chars_per_line = max(24, int(width / 914400 * 7.4))
    for item in items:
        box = slide.shapes.add_textbox(left, top + offset, width, Inches(0.7))
        frame = box.text_frame
        frame.word_wrap = True
        paragraph = frame.paragraphs[0]
        paragraph.line_spacing = 1.15

        properties = paragraph._p.get_or_add_pPr()
        properties.set("marL", str(int(Inches(0.42))))
        properties.set("indent", str(-int(Inches(0.42))))

        head, _, rest = item.partition(" — ")
        dot = paragraph.add_run()
        dot.text = "•  "
        dot.font.size = Pt(size)
        dot.font.color.rgb = CYAN
        dot.font.name = FONT
        first = paragraph.add_run()
        first.text = head
        first.font.size = Pt(size)
        first.font.bold = bool(rest)
        first.font.color.rgb = FG
        first.font.name = FONT
        if rest:
            tail = paragraph.add_run()
            tail.text = " — " + rest
            tail.font.size = Pt(size)
            tail.font.color.rgb = MUTED
            tail.font.name = FONT

        lines = max(1, -(-len(item) // chars_per_line))
        offset += Inches(0.33 * lines + 0.24)


def card(slide, left, top, width, height, title, body, colour=CYAN, size=15):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    box.fill.solid()
    box.fill.fore_color.rgb = CARD
    box.line.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    box.line.width = Pt(1)
    box.shadow.inherit = False
    accent(slide, left + Inches(0.35), top + Inches(0.32), Inches(0.6), Inches(0.08), colour)
    textbox(slide, left + Inches(0.35), top + Inches(0.46), width - Inches(0.7), Inches(0.5),
            title, size=20, bold=True)
    textbox(slide, left + Inches(0.35), top + Inches(1.0), width - Inches(0.7),
            height - Inches(1.15), body, size=size, color=MUTED)


def code_panel(slide, filename, lines, top=Inches(2.25), height=Inches(4.4),
               size=13.5, note=None):
    """A dark code panel with a filename label and per-token colouring."""
    left = Inches(0.9)
    width = Inches(11.55)

    panel = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    panel.fill.solid()
    panel.fill.fore_color.rgb = PANEL
    panel.line.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    panel.shadow.inherit = False

    textbox(slide, left + Inches(0.3), top + Inches(0.12), width - Inches(0.6), Inches(0.3),
            filename, size=11, color=DIM, font=MONO)

    body = slide.shapes.add_textbox(left + Inches(0.3), top + Inches(0.45),
                                    width - Inches(0.6), height - Inches(0.55))
    frame = body.text_frame
    frame.word_wrap = False

    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.line_spacing = 1.12
        paragraph.space_after = Pt(0)
        cursor = 0
        for match in TOKEN.finditer(line):
            if match.start() > cursor:
                run = paragraph.add_run()
                run.text = line[cursor : match.start()]
                run.font.size = Pt(size)
                run.font.name = MONO
                run.font.color.rgb = FG
            colour = (
                DIM if match.group(1)
                else MINT if match.group(2)
                else VIOLET if match.group(3)
                else AMBER
            )
            run = paragraph.add_run()
            run.text = match.group(0)
            run.font.size = Pt(size)
            run.font.name = MONO
            run.font.color.rgb = colour
            cursor = match.end()
        if cursor < len(line):
            run = paragraph.add_run()
            run.text = line[cursor:]
            run.font.size = Pt(size)
            run.font.name = MONO
            run.font.color.rgb = FG

    if note:
        textbox(slide, left + Inches(0.3), top + height - Inches(0.42),
                width - Inches(0.6), Inches(0.3), note, size=11, color=DIM)


# ------------------------------------------------------------------ 1. title
slide = new_slide()
accent(slide, Inches(1.0), Inches(2.3), Inches(1.6), Inches(0.12), CYAN)
textbox(slide, Inches(1.0), Inches(2.55), Inches(11), Inches(1.3), "Expense Tracker",
        size=72, bold=True)
textbox(slide, Inches(1.0), Inches(3.85), Inches(11), Inches(0.5),
        "CS305 — Web Programming · Fall 2026 · Project #22", size=23, color=CYAN)
textbox(slide, Inches(1.0), Inches(4.6), Inches(11), Inches(0.9),
        "Youssef Elsawy  ·  Mohamed Elsayed  ·  Marwan Yehia\n"
        "Abd el Rahman Mahmoud  ·  Omar Saeed",
        size=18, color=MUTED, line_spacing=1.4)
textbox(slide, Inches(1.0), Inches(6.3), Inches(11), Inches(0.4),
        "github.com/yousefelsawy/cs305-expense-tracker", size=16, color=VIOLET)

# ------------------------------------------------------------ 2. what it does
slide = new_slide()
header(slide, "What it does", "Know where the money went")
bullets(slide, Inches(0.95), Inches(2.6), Inches(7.4), [
    "Record an expense — amount, category, date, optional note",
    "See the month — total, average, and the share of each category",
    "Look back — six months of history, and spending per day",
    "Private — every account sees only its own numbers",
], size=22)
textbox(slide, Inches(8.7), Inches(2.7), Inches(3.6), Inches(3.4),
        "4 fields\nto record\n\n1 screen\nto understand\n\n0 spreadsheets",
        size=21, color=MUTED, line_spacing=1.35)

# -------------------------------------------------------------- 3. the demo
slide = new_slide()
header(slide, "Live demo", "Three steps")
steps = [
    ("1", "Sign in", "demo / demo12345"),
    ("2", "Dashboard", "totals, donut, six-month trend"),
    ("3", "Add an expense", "and watch the numbers move"),
]
for index, (number, title, body) in enumerate(steps):
    card(slide, Inches(0.95 + index * 4.05), Inches(2.6), Inches(3.7), Inches(3.0),
         f"{number}. {title}", body, size=16)

# ---------------------------------------------------------- 4. architecture
slide = new_slide()
header(slide, "How it is built", "Two processes, one contract")
card(slide, Inches(0.95), Inches(2.7), Inches(3.5), Inches(2.7), "React front end",
     "Draws what it is given.\nHolds no business rules.", CYAN, 16)
card(slide, Inches(4.9), Inches(2.7), Inches(3.5), Inches(2.7), "Django REST API",
     "Owns the data, the rules\nand every permission.", VIOLET, 16)
card(slide, Inches(8.85), Inches(2.7), Inches(3.5), Inches(2.7), "SQLite",
     "One file. Swappable for\nPostgreSQL without code changes.", MINT, 16)
textbox(slide, Inches(0.95), Inches(5.75), Inches(11.4), Inches(0.6),
        "JSON over HTTP, authenticated with a token — the browser is never trusted.",
        size=18, color=MUTED)

# ------------------------------------------------------------ 5. data model
slide = new_slide()
header(slide, "Data model", "Two tables, two rules")
card(slide, Inches(0.95), Inches(2.6), Inches(5.4), Inches(3.3), "Category",
     "name · colour · emoji · owner\n\nSix defaults are created for every new account.",
     CYAN, 16)
card(slide, Inches(6.7), Inches(2.6), Inches(5.6), Inches(3.3), "Expense",
     "amount · date · note · category · owner\n\nMoney is stored as a decimal, never a float.",
     VIOLET, 16)

# --------------------------------------------------- 6. code: models.py
slide = new_slide()
header(slide, "Data model — code", "The rules live in the database", size=38)
code_panel(
    slide,
    "backend/expenses/models.py",
    [
        'class Category(models.Model):',
        '    ...',
        '    constraints = [',
        '        models.UniqueConstraint(',
        '            Lower("name"),            # "Food" == "food"',
        '            "user",                   # but only within one user',
        '            name="unique_category_name_per_user",',
        '        )',
        '    ]',
        '',
        'class Expense(models.Model):',
        '    category = models.ForeignKey(Category, on_delete=models.PROTECT)',
        '    amount = models.DecimalField(max_digits=10, decimal_places=2)',
    ],
    height=Inches(4.5),
    note="Excerpt — PROTECT and the decimal field are the two clickable ideas.",
)

# -------------------------------------------------------------- 7. privacy
slide = new_slide()
header(slide, "Accounts and privacy", "You cannot ask for what is not yours")
bullets(slide, Inches(0.95), Inches(2.6), Inches(7.6), [
    "Every query starts from you — the data you may see is the query itself",
    "Someone else’s id — simply not found: 404, not “forbidden”",
    "Signing out deletes the token on the server",
    "Passwords are hashed, and the validators actually run",
], size=21)
textbox(slide, Inches(8.9), Inches(2.6), Inches(3.5), Inches(2.4),
        "“Permission is\nthe query.”", size=22, color=CYAN, line_spacing=1.3)

# ------------------------------------------------- 8. code: get_queryset
slide = new_slide()
header(slide, "Privacy — code", "The invariant, then the filters", size=38)
code_panel(
    slide,
    "backend/expenses/views.py  ·  ExpenseViewSet",
    [
        'class ExpenseViewSet(viewsets.ModelViewSet):',
        '',
        '    def get_queryset(self):',
        '        queryset = Expense.objects.filter(user=self.request.user)',
        '',
        '        month = self.request.query_params.get("month")',
        '        if month:',
        '            start, end = parse_month(month)',
        '            queryset = queryset.filter(date__gte=start, date__lt=end)',
        '        return queryset',
    ],
    height=Inches(3.9),
    note="Every list, detail, update and delete starts here — so a foreign id is simply absent.",
)

# ------------------------------------------------------ 9. code: api.ts
slide = new_slide()
header(slide, "One place that talks HTTP", "The token, and the timeout", size=38)
code_panel(
    slide,
    "frontend/lib/api.ts  ·  every request",
    [
        'const token = getToken();',
        'if (token) headers.set("Authorization", `Token ${token}`);',
        '',
        'const response = await fetch(`${BASE_URL}${path}`, {',
        '  ...init,',
        '  headers,',
        '  // A hung server must not leave the UI spinning forever.',
        '  signal: AbortSignal.timeout(15_000),',
        '});',
        '',
        'if (response.status === 401 && getToken()) {',
        '  clearToken();   // a real auth error, not an outage',
        '}',
    ],
    height=Inches(4.5),
    note="Components never call fetch — one file owns the contract, the token and the error mapping.",
)

# ----------------------------------------------------- 10. the dashboard
slide = new_slide()
header(slide, "The dashboard", "One request, computed in SQL")
bullets(slide, Inches(0.95), Inches(2.6), Inches(5.4), [
    "One endpoint — /api/summary/",
    "The database does the sums",
    "Three arrays and three numbers reach the browser",
], size=20)
picture = ROOT / "docs" / "screenshots" / "dashboard.png"
if picture.exists():
    slide.shapes.add_picture(str(picture), Inches(7.05), Inches(2.25), width=Inches(5.5))

# ------------------------------------------------- 11. code: the summary
slide = new_slide()
header(slide, "The dashboard — code", "The database does the arithmetic", size=38)
code_panel(
    slide,
    "backend/expenses/views.py  ·  SummaryView",
    [
        'expenses = Expense.objects.filter(user=request.user, date__gte=start, date__lt=end)',
        '',
        'by_category = (',
        '    expenses.values("category__name", "category__color", "category__icon")',
        '    .annotate(total=Sum("amount"))     # GROUP BY category, SUM(amount)',
        '    .order_by("-total")',
        ')',
        '',
        'total = expenses.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")',
        'average = round(total / count, 2) if count else 0.0',
    ],
    height=Inches(4.2),
    note="No expense list is downloaded to the browser — only the aggregates.",
)

# ------------------------------------------------------------- 12. proof
slide = new_slide()
header(slide, "Proof", "Proven, not assumed")
bullets(slide, Inches(0.95), Inches(2.6), Inches(7.8), [
    "28 automated tests — isolation, validation, aggregation",
    "CI on every push to main or dev — tests, lint, build",
    "Three pre-release audits — they found real bugs",
], size=21)
textbox(slide, Inches(9.0), Inches(2.6), Inches(3.4), Inches(3.2),
        "Password validators\nwere configured\nbut never called.\n\nA test now\nproves the difference.",
        size=16, color=MUTED, line_spacing=1.3)

# ------------------------------------------------- 13. code: one test
slide = new_slide()
header(slide, "Proof — code", "What a security test looks like", size=38)
code_panel(
    slide,
    "backend/expenses/tests.py",
    [
        'def test_user_only_sees_their_own_expenses(self):',
        '    Expense.objects.create(user=self.alice, category=self.alice_food,',
        '                           amount=Decimal("10.00"), date="2026-12-01")',
        '    Expense.objects.create(user=self.bob, category=self.bob_food,',
        '                           amount=Decimal("99.00"), date="2026-12-01")',
        '',
        '    response = self.client.get("/api/expenses/")',
        '',
        '    self.assertEqual(response.status_code, 200)',
        '    self.assertEqual(response.json()["count"], 1)   # alice sees only hers',
    ],
    height=Inches(4.3),
    note="Every permission claim in this talk has a test like this behind it.",
)

# --------------------------------------------------------- 14. how to run
slide = new_slide()
header(slide, "Run it yourself", "Four commands", size=38)
code_panel(
    slide,
    "terminal",
    [
        'git clone https://github.com/yousefelsawy/cs305-expense-tracker.git',
        'cd cs305-expense-tracker',
        '',
        '# backend (Python 3.12+)',
        'py -m venv .venv && .venv/Scripts/python.exe -m pip install -r backend/requirements.txt',
        'cd backend && ../.venv/Scripts/python.exe manage.py migrate',
        '../.venv/Scripts/python.exe manage.py seed_demo --admin --today 2026-12-10',
        '../.venv/Scripts/python.exe manage.py runserver 127.0.0.1:8000',
        '',
        '# front end (second terminal, Node 20.9+)',
        'cd frontend && npm install && npm run dev',
    ],
    height=Inches(4.3),
    size=12.5,
    note="Then open http://localhost:3000 — demo / demo12345",
)

# ------------------------------------------------------- 15. limitations
slide = new_slide()
header(slide, "Honest limits", "What is not there")
bullets(slide, Inches(0.95), Inches(2.6), Inches(11.2), [
    "No deployment — production settings exist, no host is configured",
    "No client-side tests — the front end is covered by build, lint and screenshots",
    "No budgets or recurring expenses — the natural next features",
    "SQLite — enough here, but PostgreSQL would be the production choice",
], size=21)

# ------------------------------------------------------------- 16. close
slide = new_slide()
accent(slide, Inches(1.0), Inches(2.4), Inches(1.6), Inches(0.12), CYAN)
textbox(slide, Inches(1.0), Inches(2.7), Inches(11), Inches(1.1), "Thank you",
        size=64, bold=True)
textbox(slide, Inches(1.0), Inches(3.9), Inches(11), Inches(0.6),
        "Questions welcome — and the code is public.", size=21, color=MUTED)
textbox(slide, Inches(1.0), Inches(5.1), Inches(11), Inches(0.5),
        "github.com/yousefelsawy/cs305-expense-tracker", size=18, color=VIOLET)

prs.save(OUT)
print(f"wrote {OUT.relative_to(ROOT)} with {len(prs.slides)} slides")
