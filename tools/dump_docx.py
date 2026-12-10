"""Dump all text and tables from a .docx file, in document order."""
import sys
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


def iter_block_items(parent):
    from docx.document import Document as _Document
    from docx.oxml.ns import qn

    if isinstance(parent, _Document):
        parent_elm = parent.element.body
    else:
        parent_elm = parent._tc
    for child in parent_elm.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, parent)
        elif child.tag == qn("w:tbl"):
            yield Table(child, parent)


def main(path):
    doc = Document(path)
    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            text = block.text.strip()
            if text:
                print(f"[{block.style.name}] {text}")
        else:
            print("--- TABLE ---")
            for row in block.rows:
                cells = []
                seen = set()
                for cell in row.cells:
                    if id(cell._tc) in seen:
                        continue
                    seen.add(id(cell._tc))
                    cells.append(cell.text.replace("\n", " / ").strip())
                print(" | ".join(cells))
            print("--- END TABLE ---")


if __name__ == "__main__":
    main(sys.argv[1])
