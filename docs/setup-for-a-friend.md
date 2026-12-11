# Running this project on another computer

Written for someone who has **VS Code** but has never run a Django + Next.js project. Windows
PowerShell commands; macOS/Linux notes at the end.

You need three things installed, then about six commands.

---

## 1. Install the three tools

Open **PowerShell** (press `Win`, type `powershell`, Enter) and run:

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.12 -e
winget install --id OpenJS.NodeJS.LTS -e
```

**Close PowerShell and open it again** afterwards — the PATH only changes for new windows.
Check all three:

```powershell
git --version
py --version        # must be 3.12 or newer
node --version      # must be 20.9 or newer
```

> If `py` is not found, try `python --version`. If `python` opens the Microsoft Store, install
> Python from python.org instead and tick **"Add python.exe to PATH"** during setup.

You also need **VS Code extensions**: open VS Code → Extensions (`Ctrl+Shift+X`) → install
**Python** (Microsoft) and **ESLint**. Nothing else is required.

---

## 2. Get the code

Pick a folder for your projects (e.g. `Documents\Projects`), then:

```powershell
cd $HOME\Documents\Projects
git clone https://github.com/yousefelsawy/cs305-expense-tracker.git
cd cs305-expense-tracker
code .
```

`code .` opens the folder in VS Code. Everything below runs in VS Code's terminal:
`Ctrl+`` ` `` (the backtick key, under Esc).

> No Git? On the GitHub page press **Code → Download ZIP**, unzip it, and open that folder in VS
> Code instead. You can still run everything; you just cannot pull updates.

---

## 3. Install the backend

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

If activation is blocked ("running scripts is disabled"), allow it for this window only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

You should see `(.venv)` at the start of the prompt.

---

## 4. Create the database and demo data

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py seed_demo --admin --today 2026-12-10
```

- `migrate` creates `backend\db.sqlite3` — the database file. It is not in the repo; you are
  creating it now.
- `seed_demo` fills it with the demo account and six months of sample expenses. `--today` pins the
  dates so the totals match the screenshots; `--admin` lets the account open `/admin/`.

---

## 5. Run both servers (two terminals)

**Terminal 1 — the API:**

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Leave it running. It should print `Starting development server at http://127.0.0.1:8000/`.

**Terminal 2 — the web app** (`Ctrl+Shift+`` ` to open a second one):

```powershell
cd frontend
npm install
npm run dev
```

Wait for `Ready in …`, then open **http://localhost:3000** and sign in with
**demo / demo12345**.

You can also browse the raw API at **http://127.0.0.1:8000/admin/** with the same account.

---

## If something goes wrong

| Symptom | Cause and fix |
|---|---|
| `python` opens the Microsoft Store | Use `py` instead of `python`, or reinstall Python with "Add to PATH" |
| `Activate.ps1 cannot be loaded` | Run the `Set-ExecutionPolicy` line above, then activate again |
| `Port 8000 is already in use` | Something else is on that port: `manage.py runserver 127.0.0.1:8001`, then set `NEXT_PUBLIC_API_URL=http://127.0.0.1:8001/api` in `frontend\.env.local` |
| Page loads but shows "Can't reach the server" | The API terminal is not running, or it crashed — check terminal 1 |
| Login says invalid credentials | You skipped `seed_demo`, or ran it without `--today 2026-12-10`; re-run step 4 |
| `npm install` fails | Check `node --version` is 20.9+; delete `frontend\node_modules` and try again |
| `no such table` | You did not run `migrate` — do step 4 again |

## What is *not* in the repo, and why

`.venv`, `node_modules`, `db.sqlite3` and the videos are deliberately excluded — they are generated
or large. Steps 3–4 create them on your machine. The demo data is reproducible, so nothing is lost.

## macOS / Linux

Same steps, with these differences:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend && python manage.py migrate && python manage.py seed_demo --admin --today 2026-12-10
python manage.py runserver 127.0.0.1:8000
# second terminal
cd frontend && npm install && npm run dev
```
