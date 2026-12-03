# JalRakshak Resolve — Chunk 01 Windows installation and verification

**What this chunk genuinely delivers:** Full v3.1 baseline preserved, central Gemini route configuration, explicit Developer `v1beta` and Cloud `v1` options, a safer Live disconnect cleanup, a connection verifier, route-config tests, and complete chunk/UI plans. It does **not** assert that Gemini Live works before you test with your account.

## Prerequisites
- Windows 10/11, VS Code (or another editor), CMD, Python 3.12 (recommended) or 3.13. A Python 3.15 interpreter is not a supported baseline for these pinned dependencies.
- Ports 8000 and 8011 free. Internet access for first-time pip install. Google API access optional for offline tests.
- Keep old v3.1 folder untouched for rollback. Never copy old `.env` or local DB until a safe backup is made.

## 1. Extract and open
1. Save the new Chunk 01 ZIP on your PC.
2. Use Windows **Extract All** and set the extraction destination to `D:\JalRakshak_Chunk01`. The ZIP includes one folder named `JalRakshak_Resolve`; the final project path should be **`D:\JalRakshak_Chunk01\JalRakshak_Resolve`**. Keep your old v3.1 project in a different directory—do **not overwrite** it.
3. Open CMD and run:

```cmd
py -0p
cd /d D:\JalRakshak_Chunk01\JalRakshak_Resolve
if exist README.md echo ROOT FOUND
scripts\setup_windows.bat
```

The setup creates `.venv`, installs requirements and copies `.env.example` to `.env` if absent. Successful final message: `SETUP PASSED`.

## 2. Offline baseline tests

```cmd
.venv\Scripts\python.exe -m pytest tests -q
```

Expected local author result at packaging time: 82 passed and 1 skipped (or 83 passed when Hypothesis is installed), if matching packages are installed. The added routing/disconnect tests must pass. On a complete Windows dependency setup, expect the optional Hypothesis test to run as well. Any failure is a **stop**; report its exact traceback with secrets removed.

## 3. Start local services

```cmd
scripts\start_windows.bat
```

In Chrome/Edge, browse to `http://127.0.0.1:8000`. Sign in using the **demo credentials from your own local `.env`**. All equipment is fictional. Optional OpenAPI: `http://127.0.0.1:8000/docs`.

**Visual concept:** open `http://127.0.0.1:8000/assets/design_preview.html` to inspect the Field Dossier direction. It is a **static design reference only**, not the currently connected, functional incident console. The existing homepage stays functional and unchanged in this safety-first chunk.

Run the app's incident, correction and reconciliation workflows from `docs\SETUP_WINDOWS_FINAL.md` and `docs\TEST_CASES_FINAL.md`.

## 4. Gemini Developer API diagnostic (optional paid/network calls)
Open `.env` locally:

```cmd
notepad .env
```

Set these lines, not a real key in your chat:

```dotenv
GEMINI_PROVIDER=developer
GEMINI_API_KEY=YOUR_PRIVATE_KEY_HERE
GEMINI_DEVELOPER_API_VERSION=v1beta
GEMINI_LIVE_MODEL=gemini-3.8-live
GEMINI_REASONING_MODEL=gemini-3.8-flash
```

Then:

```cmd
.venv\Scripts\python.exe scripts\verify_gemini_connection.py --mode live
.venv\Scripts\python.exe scripts\verify_gemini_connection.py --mode reasoning
```

`LIVE HANDSHAKE PASSED` means only WebSocket setup succeeded. It does not verify real microphone/audio, Hindi, tool calls or interrupts. A paid API call can incur charges. Run as separate tests, not blindly many times.

## 5. Cloud Enterprise diagnostic (separate option)
Google's docs show `genai.Client(enterprise=True, project=..., location=...)` with ADC. Install and initialize the Google Cloud CLI; select a project with permissions, API enabled and billing. Set *only* the following alternative route in `.env`:

```dotenv
GEMINI_PROVIDER=enterprise
GOOGLE_GENAI_USE_ENTERPRISE=true
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GEMINI_CLOUD_API_VERSION=v1
```

CMD authentication (done on your PC, never in chat):

```cmd
gcloud auth application-default login
```

Rerun the two verifier commands. Do not assume Cloud credits guarantee model permissions or that this is the only event-accepted service.

## 6. If a connection fails
- Confirm the selected route and model ID, but **do not paste private `.env` or API credentials**.
- HTTP 404 can involve route version, access or model availability. A change to `v1beta` is a hypothesis-based remedy, not a guaranteed fix.
- Inspect exact exception type/status, route string, SDK version, and regional access. Record the non-secret error line.
- Developer API and Enterprise availability can differ. A successful text call does not prove Live support.

## 7. Gate before Chunk 02
1. Offline test suite passes on your Windows computer.
2. The app boots and original P2→P3 safety workflow still functions.
3. The Live verifier reports success, or a concrete route/model/access failure is isolated and documented.
4. No private credentials are shared; old version remains recoverable.
