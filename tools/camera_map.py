"""Regenerate the camera-map table from the markers in the code.

The markers are the single source of truth: each one carries its timestamp, and
the text after "point at:" is what the table should say. So the table can never
drift from the code again — run this after adding, moving or removing a marker:

    python tools/camera_map.py

It rewrites only the table under "## The map, in recording order", leaving the
rest of the document (setup notes, ordering caveats) untouched.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "video-camera-map.md"
CLAP = "\U0001f3ac"
PATTERN = re.compile(rf"{CLAP} (\d+):(\d{{2}}) · (.*)")
SKIP = {".venv", "node_modules", ".next", ".tmp"}

HEADER = "## The map, in recording order\n"
TABLE_HEAD = "| Time | File | Line | Point at |\n|---|---|---|---|\n"


def markers() -> list[tuple[int, int, str, str, int]]:
    found = []
    for path in sorted(ROOT.glob("backend/**/*.py")) + sorted(ROOT.glob("frontend/**/*.ts*")):
        if any(part in SKIP for part in path.relative_to(ROOT).parts):
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            match = PATTERN.search(line)
            if not match:
                continue
            minutes, seconds, rest = match.groups()
            text = rest.split("point at:", 1)[-1].strip()
            # Strip the comment delimiters that follow a JSX marker: "{/* … */}".
            text = text.rstrip("*/}").rstrip()
            text = text.replace("|", r"\|")
            found.append(
                (
                    int(minutes),
                    int(seconds),
                    path.relative_to(ROOT).as_posix(),
                    text,
                    number,
                )
            )
    found.sort(key=lambda row: (row[0], row[1]))
    return found


def main() -> None:
    rows = markers()
    table = TABLE_HEAD + "".join(
        f"| {minutes}:{seconds:02d} | `{path}` | {number} | {text} |\n"
        for minutes, seconds, path, text, number in rows
    )

    document = DOC.read_text(encoding="utf-8")
    head_index = document.index(HEADER) + len(HEADER)
    # The table ends at the first blank line after the header.
    tail_index = document.index("\n\n", head_index)
    updated = document[:head_index] + "\n" + table + document[tail_index:]
    while "\n\n\n" in updated:
        updated = updated.replace("\n\n\n", "\n\n")

    DOC.write_text(updated, encoding="utf-8")
    print(f"rewrote {len(rows)} rows in {DOC.relative_to(ROOT)}")
    for minutes, seconds, path, _, number in rows:
        print(f"  {minutes:>2}:{seconds:02d}  {path}:{number}")


if __name__ == "__main__":
    main()
