"""Build the live-presentation slide deck (docs/presentation-live.pptx).

Design goals: dark ink background matching the app, one idea per slide, no code
on screen — the code was covered in the recorded video. Convert to PDF with
LibreOffice/Word after running this.

    python tools/make_slides.py
"""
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
FG = RGBColor(0xE2, 0xE8, 0xF0)
MUTED = RGBColor(0x94, 0xA3, 0xB8)
CYAN = RGBColor(0x22, 0xD3, 0xEE)
VIOLET = RGBColor(0xA7, 0x8B, 0xFA)
MINT = RGBColor(0x34, 0xD3, 0x99)

W = Inches(13.333)
H = Inches(7.5)
FONT = "Segoe UI"

prs = Presentation()
prs.slide_width = W
prs.slide_height = H
blank = prs.slide_layouts[6]


def new_slide():
    slide = prs.slides.add_slide(blank)
    background = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
    background.fill.solid()
    background.fill.fore_color.rgb = BG
    background.line.fill.background()
    background.shadow.inherit = False

    # Slide number, so the script can say "slide 6" and everyone finds it.
    number = len(prs.slides)
    if number > 1:
        textbox(slide, Inches(12.15), Inches(6.95), Inches(0.8), Inches(0.35),
                str(number), size=11, color=MUTED, align=PP_ALIGN.RIGHT)
    return slide


def textbox(slide, left, top, width, height, text, size=24, bold=False,
            color=FG, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = FONT
    return box


def accent(slide, left, top, width=Inches(0.9), height=Inches(0.09), color=CYAN):
    bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    bar.line.fill.background()
    bar.shadow.inherit = False
    return bar


def bullets(slide, left, top, width, items, size=22, gap=None):
    """One paragraph per item; the first word(s) before ' — ' are emphasised.

    Vertical spacing is computed from the estimated line count, so a wrapped item
    does not collide with the next one and a short item does not leave a hole.
    """
    offset = 0
    chars_per_line = max(20, int(width / 914400 * (6.9 if size >= 21 else 7.6)))

    for item in items:
        box = slide.shapes.add_textbox(left, top + offset, width, Inches(0.7))
        frame = box.text_frame
        frame.word_wrap = True
        paragraph = frame.paragraphs[0]

        # Hanging indent so a wrapped line aligns under the text, not the bullet.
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
        offset += Inches(0.36 * lines + 0.22)


def header(slide, kicker, title):
    accent(slide, Inches(0.9), Inches(0.85))
    textbox(slide, Inches(0.9), Inches(1.0), Inches(11.5), Inches(0.5),
            kicker.upper(), size=14, bold=True, color=CYAN)
    textbox(slide, Inches(0.9), Inches(1.35), Inches(11.5), Inches(1.0),
            title, size=40, bold=True)


def card(slide, left, top, width, height, title, body, colour=CYAN):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    box.fill.solid()
    box.fill.fore_color.rgb = CARD
    box.line.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    box.line.width = Pt(1)
    box.shadow.inherit = False
    accent(slide, left + Inches(0.35), top + Inches(0.35), Inches(0.6), Inches(0.07), colour)
    textbox(slide, left + Inches(0.35), top + Inches(0.5), width - Inches(0.7), Inches(0.5),
            title, size=20, bold=True)
    textbox(slide, left + Inches(0.35), top + Inches(1.05), width - Inches(0.7),
            height - Inches(1.2), body, size=15, color=MUTED)


# ------------------------------------------------------------------ 1. title
slide = new_slide()
accent(slide, Inches(1.0), Inches(2.35), Inches(1.4), Inches(0.11), CYAN)
textbox(slide, Inches(1.0), Inches(2.6), Inches(11), Inches(1.2), "Expense Tracker",
        size=64, bold=True)
textbox(slide, Inches(1.0), Inches(3.75), Inches(11), Inches(0.5),
        "CS305 — Web Programming · Fall 2026 · Project #22", size=22, color=CYAN)
textbox(slide, Inches(1.0), Inches(4.45), Inches(11), Inches(1.0),
        "Youssef Elsawy  ·  Mohamed Elsayed  ·  Marwan Yehia\n"
        "Abd el Rahman Mahmoud  ·  Omar Saeed",
        size=17, color=MUTED)
textbox(slide, Inches(1.0), Inches(6.2), Inches(11), Inches(0.4),
        "github.com/yousefelsawy/cs305-expense-tracker", size=15, color=VIOLET)

# ------------------------------------------------------------ 2. what it does
slide = new_slide()
header(slide, "What it does", "Know where the money went")
bullets(slide, Inches(0.95), Inches(2.6), Inches(7.2), [
    "Record an expense — amount, category, date, optional note",
    "See the month — total, average, and the share of each category",
    "Look back — six months of history, and spending per day",
    "Private — every account sees only its own numbers",
])
textbox(slide, Inches(8.6), Inches(2.6), Inches(3.9), Inches(3.4),
        "4 fields\nto record\n\n1 screen\nto understand\n\n0 spreadsheets",
        size=20, color=MUTED)

# -------------------------------------------------------------- 3. the demo
slide = new_slide()
header(slide, "Live demo", "Three steps")
steps = [
    ("1", "Sign in", "demo / demo12345"),
    ("2", "Dashboard", "totals, donut, six-month trend"),
    ("3", "Add an expense", "and watch the numbers move"),
]
for index, (number, title, body) in enumerate(steps):
    left = Inches(0.95 + index * 4.05)
    card(slide, left, Inches(2.7), Inches(3.7), Inches(3.2), f"{number}. {title}", body)

# ---------------------------------------------------------- 4. architecture
slide = new_slide()
header(slide, "How it is built", "Two processes, one contract")
card(slide, Inches(0.95), Inches(2.9), Inches(3.4), Inches(2.6), "React front end",
     "Draws what it is given.\nHolds no business rules.", CYAN)
card(slide, Inches(4.95), Inches(2.9), Inches(3.4), Inches(2.6), "Django REST API",
     "Owns the data, the rules\nand every permission.", VIOLET)
card(slide, Inches(8.95), Inches(2.9), Inches(3.4), Inches(2.6), "SQLite",
     "One file. Swappable for\nPostgreSQL without code changes.", MINT)
textbox(slide, Inches(0.95), Inches(5.9), Inches(11.4), Inches(0.6),
        "JSON over HTTP, authenticated with a token — the browser is never trusted.",
        size=17, color=MUTED)

# ------------------------------------------------------------ 5. data model
slide = new_slide()
header(slide, "Data model", "Two tables, two rules")
card(slide, Inches(0.95), Inches(2.8), Inches(5.3), Inches(3.4), "Category",
     "name · colour · emoji · owner\n\nSix defaults are created for every new account.",
     CYAN)
card(slide, Inches(6.75), Inches(2.8), Inches(5.6), Inches(3.4), "Expense",
     "amount · date · note · category · owner\n\nMoney is stored as a decimal, never a float.",
     VIOLET)
textbox(slide, Inches(0.95), Inches(6.45), Inches(11.4), Inches(0.5),
        "Rules live in the database: one “Food” per user, and no deleting a category that still has expenses.",
        size=16, color=MUTED)

# -------------------------------------------------------------- 6. security
slide = new_slide()
header(slide, "Accounts and privacy", "You cannot ask for what is not yours")
bullets(slide, Inches(0.95), Inches(2.7), Inches(7.4), [
    "Every query starts from you — the data you may see is the query itself",
    "Someone else’s id — simply not found: 404, not “forbidden”",
    "Signing out deletes the token on the server",
    "Passwords are hashed, and the validators actually run",
])
textbox(slide, Inches(8.7), Inches(2.7), Inches(3.8), Inches(2.0),
        "“Permission is\nthe query.”", size=20, color=CYAN)

# --------------------------------------------------------------- 7. charts
slide = new_slide()
header(slide, "The dashboard", "One request, computed in SQL")
bullets(slide, Inches(0.95), Inches(2.6), Inches(5.6), [
    "One endpoint — /api/summary/",
    "The database does the sums",
    "Three arrays and three numbers reach the browser",
], size=20, gap=Inches(0.9))
picture = ROOT / "docs" / "screenshots" / "dashboard.png"
if picture.exists():
    slide.shapes.add_picture(str(picture), Inches(7.0), Inches(2.35), width=Inches(5.5))

# --------------------------------------------------------------- 8. quality
slide = new_slide()
header(slide, "Proof", "Proven, not assumed")
bullets(slide, Inches(0.95), Inches(2.7), Inches(7.6), [
    "28 automated tests — isolation, validation, aggregation",
    "CI on every push to main or dev — tests, lint, build",
    "Three pre-release audits — they found real bugs",
], size=21)
textbox(slide, Inches(8.9), Inches(2.7), Inches(3.5), Inches(3.0),
        "Password validators\nwere configured\nbut never called.\n\nA test now\nproves the difference.",
        size=16, color=MUTED)

# ----------------------------------------------------------------- 9. close
slide = new_slide()
accent(slide, Inches(1.0), Inches(2.5), Inches(1.4), Inches(0.11), CYAN)
textbox(slide, Inches(1.0), Inches(2.8), Inches(11), Inches(1.0), "Thank you",
        size=56, bold=True)
textbox(slide, Inches(1.0), Inches(4.0), Inches(11), Inches(0.6),
        "Questions welcome — and the code is public.", size=20, color=MUTED)
textbox(slide, Inches(1.0), Inches(5.2), Inches(11), Inches(0.5),
        "github.com/yousefelsawy/cs305-expense-tracker", size=17, color=VIOLET)

prs.save(OUT)
print(f"wrote {OUT.relative_to(ROOT)} with {len(prs.slides.__iter__.__self__._sldIdLst)} slides")
