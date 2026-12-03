# START HERE — NEW-DRIVE INSTALL (Windows 11 / Windows 10)

**This is a fresh install. You do not need your old E: folder to run this application.**

The letter `F:` below is an EXAMPLE of your **new** drive. If Windows shows your target drive as `D:`, `G:` or any other letter, replace every `F:` in the commands with that drive letter. The included `.cmd` scripts themselves locate the installation folder automatically.

## 1. Prepare the computer

Install once using the official installers:

1. **Python 3.12, 64-bit** — https://www.python.org/downloads/ . Enable `py` launcher during installation.
2. **Node.js 22 LTS or supported newer LTS** — https://nodejs.org/en/download . This provides `node` and `npm`.
3. **VS Code** — https://code.visualstudio.com/download .
4. **Git for Windows** (optional but recommended) — https://git-scm.com/downloads/win .
5. **Chrome or Edge** for microphone and browser testing.

Open **Command Prompt (CMD)**, NOT the Python `>>>` console, and check one command at a time:

```bat
py -3.12 --version
node --version
npm --version
git --version
```

If `py -3.12` does not work, install Python 3.12 before proceeding. Do not guess at executable paths.

## 2. Extract the ZIP to a NEW drive

1. Download `JalRakshak_Resolve_Master_Final.zip`.
2. In File Explorer, locate your new drive and ensure it has enough free space for Python/Node packages (allow approximately 2 GB of working room).
3. Right-click the ZIP → **Extract All** → choose the **root of your new drive**, here `F:\`.
4. You should see **`F:\JalRakshak_Resolve_Master\`**, containing `frontend`, `backend`, `docs`, `validation`, `setup-windows.cmd`, etc.
5. Do not extract its individual files over the old E: directory. Do not accidentally create a second nested folder named `JalRakshak_Resolve_Master`.

To confirm:

```bat
cd /d F:\JalRakshak_Resolve_Master
dir
```

You should see `setup-windows.cmd`, `run-backend.cmd`, `run-frontend.cmd`.

## 3. Install dependencies

```bat
cd /d F:\JalRakshak_Resolve_Master
setup-windows.cmd
```

The script creates `backend\.venv` and downloads Python and npm packages. **Internet is required the first time**. Expected: a successful setup-complete message. If npm reports `EAI_AGAIN`, that is a DNS/network error: check your connection/proxy, then rerun setup; do not delete source files.

To see the code in VS Code:

```bat
code .
```

If `code` isn't recognized, use **VS Code → File → Open Folder → F:\JalRakshak_Resolve_Master**.

## 4. Verify the new database and create accounts

```bat
cd /d F:\JalRakshak_Resolve_Master\backend
.venv\Scripts\python.exe scripts\check_schema.py
.venv\Scripts\python.exe scripts\create_user.py --username admin01 --role admin
.venv\Scripts\python.exe scripts\create_user.py --username supervisor01 --role supervisor
.venv\Scripts\python.exe scripts\create_user.py --username operator01 --role operator
.venv\Scripts\python.exe scripts\create_user.py --username technician01 --role technician
```

The user scripts ask you to type and confirm a password **privately** (minimum 12 characters). Nothing appears while typing; this is expected. Choose unique passwords. The roles are **lowercase**. Do not post passwords in ChatGPT.

The database is created automatically at `backend\data\jalrakshak.db` and starts with four **fictional** asset records. The ZIP intentionally contains NO existing private database and NO default passwords.

## 5. Start both servers in different CMD windows

Window A:

```bat
cd /d F:\JalRakshak_Resolve_Master
run-backend.cmd
```

Keep it open. The backend address is **http://127.0.0.1:8000**. Check **http://127.0.0.1:8000/api/health** or **/docs**.

Window B:

```bat
cd /d F:\JalRakshak_Resolve_Master
run-frontend.cmd
```

Keep it open. Open **http://127.0.0.1:5173** and sign in as `supervisor01` using the password you personally created. If Vite reports an existing process on 5173, use the running copy, not `--bypass-lock`.

## 6. Run automated verification in a THIRD CMD window

```bat
cd /d F:\JalRakshak_Resolve_Master
test-all-windows.cmd
```

This runs the **main integrated backend**, **the untouched v3.1 safety-reference regression suite**, and **the React production build**. See `docs/COMPLETE_WINDOWS_TEST_MATRIX.md` for exact manual test cases and what to do if one fails.

**Important interpretation:** The v3.1 engine is retained as a regression/reference source under `validation/v3_1_original` but has NOT been falsely claimed to be fully ported into the current React runtime. It is not another publicly exposed application. See `docs/RECONCILIATION_AND_PARITY.md`.

## 7. Test the actual UI before adding Google credentials

Use the manual sequence in `docs/COMPLETE_WINDOWS_TEST_MATRIX.md`: login, incident, propose/approve, correction/compensate, fresh approval, fault lab, work order, preventive maintenance, evidence, audit, roles and logout.

**Do not use real people or real pump data** without permissions; all supplied records are deliberately fictional.

## 8. Enable Google Gemini only when local tests pass

Read **`docs/GOOGLE_CLOUD_CREDITS.md`**. Use your private Hack2Skill email redemption link to activate the $100 coupon in your own Google Cloud Billing account, check its **scope/expiry**, set alerts, create project, enable Vertex AI, and configure `backend\.env`. The coupon is NOT an API key. Never share it.

In a new CMD with Google Cloud CLI installed:

```bat
gcloud init
gcloud config set project YOUR_ACTUAL_PROJECT_ID
gcloud auth application-default login
gcloud services enable aiplatform.googleapis.com
```

Then install the optional Google SDK and test text reasoning:

```bat
cd /d F:\JalRakshak_Resolve_Master\backend
.venv\Scripts\python.exe -m pip install -r requirements-gemini.txt
copy .env.example .env
notepad .env
.venv\Scripts\python.exe scripts\verify_gemini.py
```

Edit `.env` before executing the verification script. Then restart the backend and test real microphone capture in the **Gemini Live** screen. See credit guide for complete steps and safe spending limits.

## 9. Backups, development and future work

Before changing the data, execute:

```bat
cd /d F:\JalRakshak_Resolve_Master\backend
.venv\Scripts\python.exe scripts\backup_db.py
```

This writes a verified backup under `backend\backups\` (private; do not upload publicly).

The fixed, locked roadmap is in **`docs/LOCKED_ROADMAP_V31_TO_V60_15_CHUNKS.md`**. The truthful completion matrix is **`docs/FINAL_ACCEPTANCE_MATRIX.md`**. Source included does not mean all production integrations or live Gemini tests are finished. Those depend on your accounts, site data, vendor access and measured results.

## 10. Local Git checkpoint after tests pass (optional)

```bat
cd /d F:\JalRakshak_Resolve_Master
git init
git add -A
git status
git commit -m "JalRakshak master baseline - integrated demo and preserved v3.1 reference"
```

Check that the `git add` output did NOT add `node_modules`, `backend/.venv`, `.env`, `backups`, `.db` or Google credentials. Our root `.gitignore` excludes these. Never push anything to a public repository until you personally review its contents.
