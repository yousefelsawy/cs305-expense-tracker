"""Convert docs/report.md into docs/report.docx.

A deliberately small Markdown subset is supported — exactly the constructs the
report uses: ATX headings, paragraphs (wrapped or not), bullet and numbered
lists, fenced code blocks, images, blockquotes, and **bold** / *italic* spans.

Paragraphs are assembled the way Markdown defines them: consecutive non-blank
lines belong to one paragraph until a blank line or another block starts.
Anything unrecognised is emitted as plain text, so nothing is lost silently.
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

DOCS = Path(__file__).resolve().parent.parent / "docs"
SOURCE = DOCS / "report.md"
TARGET = DOCS / "report.docx"

INLINE = re.compile(
    r"\*\*(.+?)\*\*"          # 1: bold
    r"|\*(.+?)\*"             # 2: italic
    r"|\[([^\]]+)\]\(([^)]+)\)"  # 3, 4: [text](url)
    r"|`([^`]+)`"             # 5: inline code
    r"|<((?:https?://|mailto:)[^>]+)>"  # 6: <autolink>
)
IMAGE = re.compile(r"!\[(.*?)\]\((.+?)\)")
NUMBERED = re.compile(r"^\d+\.\s+")


def add_hyperlink(paragraph, url: str, text: str) -> None:
    """Append a real Word hyperlink (clickable in Word and in the exported PDF)."""
    relationship_id = paragraph.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)

    run = OxmlElement("w:r")
    properties = OxmlElement("w:rPr")
    colour = OxmlElement("w:color")
    colour.set(qn("w:val"), "0563C1")
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    properties.append(colour)
    properties.append(underline)
    run.append(properties)

    payload = OxmlElement("w:t")
    payload.text = text
    payload.set(qn("xml:space"), "preserve")
    run.append(payload)

    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_runs(paragraph, text: str) -> None:
    """Write text into a paragraph, honouring bold, italic, links and inline code."""
    position = 0
    for match in INLINE.finditer(text):
        if match.start() > position:
            paragraph.add_run(text[position : match.start()])
        if match.group(1) is not None:
            paragraph.add_run(match.group(1)).bold = True
        elif match.group(2) is not None:
            paragraph.add_run(match.group(2)).italic = True
        elif match.group(3) is not None:
            add_hyperlink(paragraph, match.group(4), match.group(3))
        elif match.group(5) is not None:
            run = paragraph.add_run(match.group(5))
            run.font.name = "Consolas"
            run.font.size = Pt(10)
        else:
            add_hyperlink(paragraph, match.group(6), match.group(6))
        position = match.end()
    if position < len(text):
        paragraph.add_run(text[position:])


def style_code(paragraph) -> None:
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(8)
    paragraph.paragraph_format.left_indent = Inches(0.2)
    for run in paragraph.runs:
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)


def main() -> None:
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    document = Document()

    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)

    # Neutral headings read better in a submitted document than Word's blue.
    for style_name in ("Heading 1", "Heading 2", "Heading 3"):
        style = document.styles[style_name]
        style.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

    buffer: list[str] = []
    last_list_paragraph = None  # a wrapped list item continues its paragraph

    def flush() -> None:
        if buffer:
            add_runs(document.add_paragraph(), " ".join(part.strip() for part in buffer))
            buffer.clear()

    index = 0
    while index < len(lines):
        line = lines[index]

        # Fenced code block: consume until the closing fence.
        if line.startswith("```"):
            flush()
            index += 1
            block: list[str] = []
            while index < len(lines) and not lines[index].startswith("```"):
                block.append(lines[index])
                index += 1
            style_code(document.add_paragraph("\n".join(block)))
            index += 1
            continue

        image = IMAGE.fullmatch(line.strip())
        if image:
            flush()
            alt, relative = image.groups()
            picture = (DOCS / relative).resolve()
            if picture.exists():
                document.add_picture(str(picture), width=Inches(6.0))
                document.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                caption = document.add_paragraph(alt)
                caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                caption.runs[0].italic = True
                caption.runs[0].font.size = Pt(9)
                caption.runs[0].font.color.rgb = RGBColor(0x55, 0x5F, 0x6D)
            else:
                document.add_paragraph(f"[missing image: {relative}]")
            index += 1
            continue

        # Pipe table: a header row, a separator row, then body rows.
        if line.strip().startswith("|") and index + 1 < len(lines) and set(
            lines[index + 1].strip()
        ) <= set("|-: "):
            flush()
            rows = [line]
            index += 1  # separator
            while index + 1 < len(lines) and lines[index + 1].strip().startswith("|"):
                index += 1
                rows.append(lines[index])

            def cells(row: str) -> list[str]:
                return [cell.strip() for cell in row.strip().strip("|").split("|")]

            table = document.add_table(rows=len(rows), cols=len(cells(rows[0])))
            table.style = "Table Grid"
            for row_number, row in enumerate(rows):
                for column_number, value in enumerate(cells(row)):
                    paragraph = table.cell(row_number, column_number).paragraphs[0]
                    add_runs(paragraph, value)
                    if row_number == 0:
                        for run in paragraph.runs:
                            run.bold = True
            index += 1
            continue

        stripped = line.strip()

        if stripped.startswith("### "):
            flush()
            document.add_heading(stripped[4:], level=3)
        elif stripped.startswith("## "):
            flush()
            document.add_heading(stripped[3:], level=2)
        elif stripped.startswith("# "):
            flush()
            document.add_heading(stripped[2:], level=1)
        elif stripped == "---":
            flush()
        elif stripped.startswith("- "):
            flush()
            paragraph = document.add_paragraph(style="List Bullet")
            add_runs(paragraph, stripped[2:])
            last_list_paragraph = paragraph
        elif NUMBERED.match(stripped):
            flush()
            paragraph = document.add_paragraph(style="List Number")
            add_runs(paragraph, NUMBERED.sub("", stripped))
            last_list_paragraph = paragraph
        elif stripped.startswith("> "):
            flush()
            paragraph = document.add_paragraph()
            add_runs(paragraph, stripped[2:])
            paragraph.paragraph_format.left_indent = Inches(0.4)
            paragraph.paragraph_format.right_indent = Inches(0.4)
            for run in paragraph.runs:
                run.italic = True
            last_list_paragraph = None
        elif stripped and last_list_paragraph is not None:
            # A wrapped continuation line of the bullet above it.
            last_list_paragraph.add_run(" ")
            add_runs(last_list_paragraph, stripped)
        elif stripped:
            buffer.append(stripped)  # continues the current paragraph
        else:
            flush()  # blank line ends it
            last_list_paragraph = None

        index += 1

    flush()
    document.save(TARGET)
    print(f"wrote {TARGET.relative_to(TARGET.parents[1])}")


if __name__ == "__main__":
    main()
