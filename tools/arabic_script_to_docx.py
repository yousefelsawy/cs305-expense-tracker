"""Render an Arabic markdown script to .docx with proper right-to-left layout.

The English converter (report_to_docx.py) assumes left-to-right text; Arabic
needs paragraph-level bidi, right alignment, an Arabic-capable font, and a
right-to-left table. Code blocks must stay left-to-right.

    python tools/arabic_script_to_docx.py docs/presentation-live.ar.md
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

FONT = "Segoe UI"        # ships with Windows and covers Arabic
MONO = "Consolas"
INLINE = re.compile(r"\*\*(.+?)\*\*|`([^`]+)`")
IMAGE = re.compile(r"!\[(.*?)\]\((.+?)\)")
NUMBERED = re.compile(r"^\d+\.\s+")
BULLET = re.compile(r"^[-*]\s+")
FENCE = "`" * 3

# A time range such as "0:00 – 1:50" is all weak characters; inside a
# right-to-left paragraph it renders reversed ("1:50 – 0:00"). Wrapping it in
# LEFT-TO-RIGHT MARKs keeps it readable, which is how times should be read.
TIME_RANGE = re.compile(r"(\d{1,2}:\d{2}\s*[–—-]\s*\d{1,2}:\d{2})")
LRM = "\u200e"


def protect_ltr(text: str) -> str:
    return TIME_RANGE.sub(lambda match: f"{LRM}{match.group(1)}{LRM}", text)


def set_rtl(paragraph, rtl: bool = True) -> None:
    """Mark a paragraph as right-to-left (or explicitly back to LTR)."""
    properties = paragraph._p.get_or_add_pPr()
    if rtl:
        if properties.find(qn("w:bidi")) is None:
            properties.append(OxmlElement("w:bidi"))
        paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    else:
        for existing in properties.findall(qn("w:bidi")):
            properties.remove(existing)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT


def add_runs(paragraph, text: str, size: int = 11, rtl: bool = True) -> None:
    """Write text honouring **bold** and `code`, with RTL runs where needed."""
    text = protect_ltr(text)
    position = 0
    for match in INLINE.finditer(text):
        if match.start() > position:
            run = paragraph.add_run(text[position : match.start()])
            run.font.size = Pt(size)
            run.font.rtl = rtl
        if match.group(1) is not None:
            run = paragraph.add_run(match.group(1))
            run.bold = True
            run.font.size = Pt(size)
            run.font.rtl = rtl
        else:
            run = paragraph.add_run(match.group(2))
            run.font.name = MONO
            run.font.size = Pt(size - 1)
            run.font.rtl = False
        position = match.end()
    if position < len(text):
        run = paragraph.add_run(text[position:])
        run.font.size = Pt(size)
        run.font.rtl = rtl


def add_quote(paragraph) -> None:
    """A left bar plus shading, the visual equivalent of a blockquote."""
    properties = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "18")
    left.set(qn("w:space"), "8")
    left.set(qn("w:color"), "22D3EE")
    borders.append(left)
    properties.append(borders)
    paragraph.paragraph_format.left_indent = Inches(0.25)
    paragraph.paragraph_format.space_after = Pt(6)


def table_from_rows(document, rows: list[list[str]]) -> None:
    table = document.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.RIGHT
    # Right-to-left column order, so the first column is on the right.
    properties = table._tbl.tblPr
    properties.append(OxmlElement("w:bidiVisual"))

    numeric = re.compile(r"[\d,\s]+")

    for row_index, row in enumerate(rows):
        for column_index, value in enumerate(row):
            cell = table.cell(row_index, column_index)
            paragraph = cell.paragraphs[0]
            set_rtl(paragraph)
            # A cell like "12, 13, 14, 15, 16" is all weak characters; in an RTL
            # paragraph the commas drag the numbers out of order. LRM marks make
            # it behave as one left-to-right unit.
            if numeric.fullmatch(value):
                value = "\u200e" + value + "\u200e"
            add_runs(paragraph, value, size=10)
            if row_index == 0:
                for run in paragraph.runs:
                    run.bold = True


def convert(source: Path, target: Path) -> None:
    document = Document()

    normal = document.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.4
    normal.paragraph_format.space_after = Pt(6)

    # Complex-script font (Arabic) is a separate slot from the Latin one.
    fonts = normal.element.get_or_add_rPr().get_or_add_rFonts()
    fonts.set(qn("w:cs"), FONT)
    fonts.set(qn("w:ascii"), FONT)
    fonts.set(qn("w:hAnsi"), FONT)

    # The markdown carries U+200F (RLM) at the start of each Arabic line to force
    # right-to-left in markdown viewers. Word gets explicit bidi instead, and the
    # marks would break structural detection (a table row starting with RLM is not
    # recognised as a table row), so drop them here.
    raw = source.read_text(encoding="utf-8").replace("\u200f", "")
    lines = raw.splitlines()
    buffer: list[str] = []
    index = 0

    def flush() -> None:
        if not buffer:
            return
        paragraph = document.add_paragraph()
        set_rtl(paragraph)
        add_runs(paragraph, " ".join(part.strip() for part in buffer))
        buffer.clear()

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()

        if stripped.startswith(FENCE):
            flush()
            index += 1
            block: list[str] = []
            while index < len(lines) and not lines[index].strip().startswith(FENCE):
                block.append(lines[index])
                index += 1
            paragraph = document.add_paragraph()
            set_rtl(paragraph, rtl=False)          # code stays left-to-right
            run = paragraph.add_run("\n".join(block))
            run.font.name = MONO
            run.font.size = Pt(9)
            run.font.rtl = False
            index += 1
            continue

        # pipe table
        if stripped.startswith("|") and index + 1 < len(lines) and set(
            lines[index + 1].strip()
        ) <= set("|-: "):
            flush()
            rows = [line]
            index += 1
            while index + 1 < len(lines) and lines[index + 1].strip().startswith("|"):
                index += 1
                rows.append(lines[index])
            cells = [[c.strip() for c in row.strip().strip("|").split("|")] for row in rows]
            table_from_rows(document, cells)
            index += 1
            continue

        if stripped.startswith("### "):
            flush()
            paragraph = document.add_heading(protect_ltr(stripped[4:]), level=3)
            set_rtl(paragraph)
        elif stripped.startswith("## "):
            flush()
            paragraph = document.add_heading(protect_ltr(stripped[3:]), level=2)
            set_rtl(paragraph)
        elif stripped.startswith("# "):
            flush()
            paragraph = document.add_heading(protect_ltr(stripped[2:]), level=1)
            set_rtl(paragraph)
        elif stripped == "---":
            flush()
        elif stripped == ">":
            # A bare ">" is the blank line between two quoted paragraphs.
            flush()
        elif stripped.startswith("> "):
            flush()
            # One quote block may span several lines; join them into one paragraph,
            # otherwise the closing quotation mark ends up alone on its own line.
            parts: list[str] = []
            while index < len(lines):
                current = lines[index].strip()
                if not current.startswith("> ") or current == ">":
                    break
                parts.append(current[2:].strip())
                index += 1
            paragraph = document.add_paragraph()
            set_rtl(paragraph)
            add_quote(paragraph)
            # The cyan bar already marks the speech, and a straight quote at the
            # edge of an RTL paragraph is a neutral character that Word likes to
            # strand on its own line, so drop the surrounding quotes.
            speech = " ".join(parts).strip().strip('"').strip()
            speech = "\u200f" + speech + "\u200f"
            add_runs(paragraph, speech, size=11.5)
            continue
        elif BULLET.match(stripped):
            flush()
            paragraph = document.add_paragraph(style="List Bullet")
            set_rtl(paragraph)
            add_runs(paragraph, BULLET.sub("", stripped))
        elif NUMBERED.match(stripped):
            flush()
            paragraph = document.add_paragraph(style="List Number")
            set_rtl(paragraph)
            add_runs(paragraph, NUMBERED.sub("", stripped))
        elif stripped:
            buffer.append(stripped)
        else:
            flush()

        index += 1

    flush()
    document.save(target)
    print(f"wrote {target}")


if __name__ == "__main__":
    source = Path(sys.argv[1])
    target = source.with_suffix(".docx")
    convert(source, target)
