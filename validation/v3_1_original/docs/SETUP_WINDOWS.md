> **Historical v1 reference document.** Some statuses, architecture claims and commands below predate v2.0. For current verified behavior and Windows instructions, use `../README.md`, `SETUP_WINDOWS_V2.md`, and `TEST_CASES_EXPECTED_RESULTS.md`.

# Windows 10 / Windows 11 — exact CMD walkthrough

**No Node.js or npm is required.** The web UI is plain HTML/CSS/JavaScript and is served by FastAPI.

## Prerequisites

- Windows 10/11 64-bit, 4 GB free memory recommended.
- Python **3.12 64-bit** preferred; Python 3.13 also used for local build tests. Packages are not guaranteed on a new Python 3.15 interpreter.
- Google Chrome or Microsoft Edge (mic permission, audio playback).
- Internet access for one-time Python package installation. Gemini voice and reasoning require API access/billing/quotas where applicable.
- The original archive extracted to an ordinary writable folder (e.g. `D:\JalRakshak_Resolve`).

## Step 1 — Extract and locate the files

Extract the downloaded ZIP. Rename the extracted outer folder to `JalRakshak_Resolve` if you prefer. Verify that this folder contains `README.md`, `requirements.txt`, `scripts`, `server`, and `web`.

Do **not** run a `.bat` file while the ZIP is open in an archive viewer; extract first.

## Step 2 — Python

Open Command Prompt (Win + R → `cmd` → Enter):

```cmd
py -3.12 --version
```

Expected: `Python 3.12.x`. If Windows cannot find Python, download Python 3.12 from python.org and tick **Add python.exe to PATH** and **Install launcher for all users**. Then reopen CMD.

## Step 3 — Install once

```cmd
cd /d D:\JalRakshak_Resolve
scripts\setup_windows.bat
```

If your folder is somewhere else, replace `D:\JalRakshak_Resolve` accordingly.

The setup creates a private `.venv` folder and installs all packages. The final line should say **Setup complete**. It also copies `.env.example` to `.env` if needed.

To install manually if the batch file is blocked:

```cmd
cd /d D:\JalRakshak_Resolve
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
copy .env.example .env
```

## Step 4 — Add Gemini credentials (optional, but required for real voice)

```cmd
notepad .env
```

For a Google AI Studio API key, paste your key after `GEMINI_API_KEY=`. Do not quote it or add spaces around `=`. Use a supported Live model, initially `gemini-3.1-flash-live-preview`. For Vertex AI, use the alternative credentials described in README.

**Important:** The API key stays on the Python server and is never exposed to the browser. Never commit `.env` to a public repository.

If you do not have a key, leave it empty: the whole **simulated transaction application** remains operational, but the Voice studio shows **KEY REQUIRED** and Gemini reasoning falls back to an explicitly labelled offline rule preview.

## Step 5 — Run the two servers

```cmd
scripts\start_windows.bat
```

Two windows should open:

- **JalRakshak Inventory (KEEP OPEN)** — `http://127.0.0.1:8011/health`
- **JalRakshak App (KEEP OPEN)** — `http://127.0.0.1:8000/api/health`

The browser should open automatically at:

**http://127.0.0.1:8000/**

If it does not, paste that URL manually into Chrome or Edge. Do not use `https://` for these local URLs.

## Step 6 — Your first full end-to-end scenario

1. Open **Incident desk**.
2. Click **New incident**. Select **Pump 2 — Tank A feed — AQUA-200** and report high vibration/tripping.
3. The incident is created at version 1. Click **Investigate**, inspect source IDs (`MAN-P02-4.2`, `WO-109`, etc.). With no API key, the screen correctly says *OFFLINE PREVIEW*.
4. Return to **Incident desk**, click **Propose**, choose **Reserve compatible part**, select `BR-6205`, quantity `1`.
5. In the operation card, click **Read-back**. Check Pump 2, **Tank A feed**, exact part and quantity. Optional **Play local speech preview** uses your browser TTS, *not Gemini*.
6. Click **Continue** to mark the human read-back acknowledged (demo authorization gate). Click **Approve**. Choose **Operator**; type `CONFIRM OP-XXXXXXXX` matching the operation ID displayed; click Continue.
7. Click **Execute**, then Continue. This is a **real HTTP write to a separate simulated inventory database**. Observe `COMMITTED` and the `RES-...` external reservation ID.
8. Click **Correct asset**, choose **Pump 3 — Tank B feed — NOVA-300**, choose a reason and confirm.
9. The earlier `BR-6205` reservation is now invalid and the backend verifies its release. Status is `COMPENSATED`, not `COMMITTED`. The incident becomes version 2. Audit records show the causal chain.
10. Click **Propose**, choose `BR-6307` (Pump 3 compatible part), read back **Pump 3, Tank B feed**, approve again and execute. The new action has a different idempotency key and fresh approval.
11. Open **Operations & stock** to see the old `RELEASED` reservation and new `ACTIVE` reservation.
12. Open **Reliability lab** for tests and **System & setup** for export/backups/reset.

**No physical pumps, utilities, accounts or external business data are touched.**

## Step 7 — Test the lost-response recovery

1. Create a fresh Pump 2 incident and an approved `BR-6205` reservation.
2. Open **Reliability lab**. Choose **Commit at backend, drop HTTP response**.
3. Go back to Incident desk and click **Execute** on the approved action. The UI shows `UNCONFIRMED`, even though the independent service may have committed it.
4. Correct Pump 2 to Pump 3 (before reconciliation, if you want the stale outcome demonstration).
5. Click **Reconcile** on the old operation. The engine queries by its **original key**, discovers the backend result and releases the stale part if reversible. If lookup is unavailable, the safe outcome is escalation; never blind retry.

You can also run the full seven-step workflow automatically against the two real running local HTTP servers:

```cmd
.venv\Scripts\python.exe scripts\run_signature_scenario.py
```

This creates fresh **simulated records**. It does not delete your earlier incidents.

## Step 8 — Tests

```cmd
scripts\test_windows.bat
```

or:

```cmd
.venv\Scripts\python.exe -m pytest tests -v
```

Tests include concurrency, version conflicts, amendments, unknown outcomes, late success, held irreversible dependencies, a corrected asset, shared-tank arithmetic, reference-model event sequences, and audit tampering detection.

Run native Gemini handshake test after adding a key:

```cmd
.venv\Scripts\python.exe scripts\verify_gemini_connection.py
```

This only checks that the configured model can establish a session; it does not test speech quality.

## Step 9 — Voice session

1. Connect Gemini Live in **Voice studio**.
2. Click **Start microphone**. Allow access when Chrome/Edge asks.
3. Wear headphones; the microphone streams 16 kHz signed PCM16 audio and server relays 24 kHz Gemini output.
4. Speak: "Pump 2 baar-baar trip ho raha hai, vibration high hai. Check karna hai."
5. Listen for a response and view recognition transcripts.
6. Interrupt the agent naturally. The browser clears buffered audio on an interruption signal. It **does not assume external HTTP calls were cancelled**.
7. For important actions, use the explicit read-back and approval UI. Model tools are intentionally *proposal-only*.
8. Stop microphone and disconnect when finished. `GEMINI_LIVE_MODEL` and `GEMINI_REASONING_MODEL` can be changed in `.env`; restart servers after changing.

**Speech quality, cost and available models require testing in your own Google account.** Do not report them as verified until measured.

## Backup, export and reset

```cmd
.venv\Scripts\python.exe scripts\backup_databases.py
```

Exports a consistent local snapshot into `data\backups\timestamp\`.

Click **System & setup → Export demo JSON** to download incident, audit and metric information. When no operation is in flight, **Reset simulated data** clears both local databases. This is destructive; export first.

## Troubleshooting

| Symptom | Solution |
|---|---|
| `py -3.12` not recognized | Install Python 3.12, enable Windows launcher, reopen CMD |
| `ModuleNotFoundError` | Rerun `scripts\setup_windows.bat`; ensure you use `.venv\Scripts\python.exe` |
| UI reports inventory offline | Keep the **Inventory** terminal open; check `http://127.0.0.1:8011/health` |
| `Address already in use` | Stop previous processes using port 8000/8011, then relaunch. In CMD: `netstat -ano | findstr :8000` |
| Model unavailable / permission denied | Verify `.env` key, model ID, region, quota and billing; run `scripts\verify_gemini_connection.py` |
| Microphone unavailable | Use Chrome or Edge at `localhost`; allow microphone permission; disconnect other recording apps |
| `UNCONFIRMED` persists | Open incident, choose Reconcile. If backend lookup cannot verify the result, keep escalated; do not retry blindly |
| `Approval required` | Request read-back → acknowledge → type exact confirmation with correct role |
| Wrong spare part cannot be proposed | Part compatibility is deterministic; use the asset's registered model |
| Demo screenshot or fonts differ | Prefer 100% browser zoom and a desktop viewport at least 1280×720; app uses system fonts |
| A reset is rejected | An in-flight request is still pending or unknown. Reconcile before reset |
| `google-genai` package does not install | Confirm internet access, pip version and supported Python; package installation was not possible in the tool's offline build environment |

Never forward open ports to the public Internet. There is **no production authentication**.
