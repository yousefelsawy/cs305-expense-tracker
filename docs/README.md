# Documentation and submission kit

Everything needed to hand the project in, in one place.

| Deliverable | File | Notes |
|---|---|---|
| **Written part** (title, introduction, overview, steps, code) | [`report.md`](report.md) · `report.docx` | The `.docx` is generated locally with `python tools/report_to_docx.py` and is intentionally **not committed** (it is a build artefact, and `.docx` is gitignored alongside the course handouts) |
| **1-minute demo video** | [`video-1min-script.md`](video-1min-script.md) | Shot list, captions, recording setup |
| **10-minute explanation** | [`presentation-10min.md`](presentation-10min.md) | Five-block split, speaker notes per person, Q&A bank |
| **Release notes** | [`release-v0.1.md`](release-v0.1.md) | Also published on GitHub |
| **Audit log** (problems found and fixed) | [`audit-log.md`](audit-log.md) | Raw material for the report's section 6 |
| **Screenshots** | [`screenshots/`](screenshots/) | Committed; used in the report, the video and the GitHub README |

## Suggested order of work

1. Read [`report.md`](report.md) end to end and correct anything that does not match your memory of
   the project — it is your name on it.
2. Assign the five blocks in [`presentation-10min.md`](presentation-10min.md) to the five people.
   Each person reads only their block, plus the file it points at.
3. Record the 1-minute video following [`video-1min-script.md`](video-1min-script.md).
4. Rehearse the 10-minute presentation twice, with a timer.
5. Export `report.docx` to PDF if the course requires PDF.

## Before you submit — checklist

- [ ] Report has the title page information your course requires (names, IDs, section, date)
- [ ] Every screenshot in the report is from **your** run, not an old one
- [ ] The repository link in the report opens in a private window (public, not 404)
- [ ] The 1-minute video plays without sound (captions carry it) and is under 60 seconds
- [ ] Every team member can explain their block without reading
- [ ] `manage.py test` still passes on the machine you will demo from
- [ ] `.venv` and `db.sqlite3` are **not** in the repository
