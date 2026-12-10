# 1-minute demo video — shot list and narration

The purpose of this clip is **not** to explain the code. It is to prove the app exists, works, and
reacts to a real user. One take, no narration needed beyond a few words on screen.

Target length: **55–60 seconds**. Anything longer will be cut by whoever marks it.

---

## Before you record (5 minutes of setup)

1. Both servers running, demo data seeded:
   ```powershell
   cd backend
   ..\.venv\Scripts\python.exe manage.py seed_demo
   ..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
   # second terminal
   cd frontend
   npm run dev
   ```
2. Browser in **incognito** (no extensions, no autofill), window at a fixed size, zoom 100 %.
3. Close every other tab. Bookmarks bar off (`Ctrl+Shift+B`).
4. Sign in once to make sure the token works, then **sign out** so the recording starts at the login
   screen.
5. Record at **1080p, 30 fps**. OBS or the built-in Xbox Game Bar (`Win+G`) is fine.
6. The small **N** badge in the bottom-left is Next.js's dev indicator. It disappears in a production
   build; if it bothers you, run `npm run build && npm start` instead of `npm run dev`.

---

## Shot list

| Time | On screen | Action | Caption (burn in, or say it) |
|---|---|---|---|
| 0:00–0:05 | Login page | Type `demo`, type `demo12345`, click **Sign in** | "Expense Tracker — CS305 project" |
| 0:05–0:14 | Dashboard | Hover nothing, let it load | "Monthly total, average and category split — computed by the API" |
| 0:14–0:22 | Dashboard | Click **←** twice to show September, then **This month** | "Every month is browsable" |
| 0:22–0:32 | Expenses | Click **+ Add expense**, fill `250` / Food / today / "groceries demo", **Add expense** | "Recording an expense takes four fields" |
| 0:32–0:40 | Expenses | The new row appears at the top | "It is saved through the REST API" |
| 0:40–0:48 | Dashboard | Back to dashboard; point at the total and the Food bar | "And the charts update immediately" |
| 0:48–0:55 | Expenses | Click **Delete** on that row, **Cancel** | "Deleting asks for confirmation" |
| 0:55–1:00 | Categories | Show the six cards | "Categories are customisable" |

If a shot goes wrong, **do not fix it on camera**. Cut and re-record that segment.

---

## Recording tips

- Move the mouse **slowly** and deliberately. Fast cursor movement looks like panic.
- Do not type in real time if you are nervous: type slowly, and cut the typing in the edit.
- Keep one browser window, one tab. No DevTools, no terminal on screen.
- Record 2–3 takes and pick the one where the numbers animate cleanly.

## If you have no time to edit

Record one continuous take following the table above. It will be slightly long; trim the first and
last second. A single clean take is better than a heavily-edited clip that jumps.

## Upload

- 1080p, under 60 s, under ~50 MB.
- Name it `CS305-expense-tracker-1min.mp4`.
- If you upload to YouTube as "unlisted", check the link opens in a private window before submitting.
