# JalRakshak Resolve v2.0 — Windows 10/11 Setup and Usage

**Project:** JalRakshak Resolve · **Team:** The Hallucinators · **Deployment:** localhost only · **All pump, tank, inventory, site and service data: SIMULATED.**

## 1. Prerequisites

- Windows 10 or 11, administrator rights for installing Python but not for operating the app.
- Python **3.12 (64-bit)** recommended. Download at https://www.python.org/downloads/ and enable "Add Python to PATH". Python 3.13 is a fallback. Python 3.15 is not tested.
- Google Chrome or Microsoft Edge, headphones and microphone for optional Gemini Live audio. A normal browser works for the fully functioning local, text/UI simulation.
- Internet for the first `pip install`. Internet, account access, supported model and credentials for Gemini Live and Gemini reasoning.
- No Node.js required. Do **not** deploy this demo through an internet-facing port, tunnel or public cloud. Demo PINs are not enterprise authentication.

## 2. Extract ZIP and launch Command Prompt

1. Download `JalRakshak_Resolve_Complete_v2.0.zip` and use **Extract All**. Open the folder that actually contains `README.md`, `server`, `web`, `scripts`, `requirements.txt`. It may have a parent folder named `JalRakshak_Resolve`.
2. Example location: `D:\JalRakshak_Resolve`. You can use `C:\JalRakshak_Resolve` instead.
3. Press **Win + R**, enter `cmd`, then:

```cmd
cd /d D:\JalRakshak_Resolve
py -3.12 --version
scripts\setup_windows.bat
```

`setup_windows.bat` creates `.venv`, installs runtime + test packages and copies `.env.example` into `.env`. After setup you should have `.venv\Scripts\python.exe`.

**First-time troubleshooting:** If `py -3.12` is not found, install Python 3.12 and restart CMD. If pip installation fails, verify internet and retry `scripts\setup_windows.bat`. If your folder is nested, update `cd` to point to the folder with `README.md`.

## 3. Configure local demo accounts and optional Gemini

```cmd
notepad .env
```

These **local demonstration** credentials exist unless you change them in `.env`:

| Username | PIN | Allowed tiers |
|---|---|---|
| `operator` | `246810` | Tier 1–2; report, approve eligible spare reservations, confirm equipment correction |
| `supervisor` | `135790` | Tier 1–3; above plus work-order authorization, supervisor held recovery and reset |

**Change these PINs before your own testing.** Roles are derived from the server's signed-in session, not a role value supplied by the browser or Gemini. The cookie is HTTP-only and SameSite=Strict. This is still **demo-only security**; use localhost.

For an optional **Google AI Studio** key add:

```dotenv
GEMINI_API_KEY=YOUR_OWN_API_KEY
GEMINI_LIVE_MODEL=gemini-3.8-live
GEMINI_REASONING_MODEL=gemini-2.5-flash
```

The example Live model may not be accessible through every API route/account. Check the model's access route and choose a currently available native-audio Live model for that route; the software does not automatically guarantee a connection. Never put the API key into client JavaScript or upload `.env` to anyone.

For optional **Vertex AI / Gemini Enterprise Agent Platform**, omit the API key and use the documented `.env.example` project/location entries, install Google Cloud CLI, sign in, and run `gcloud auth application-default login`. Verify your project, billing, region and permissions. A working Vertex credential or a configured Gemini model does not in itself prove event compliance.

## 4. Start BOTH services

```cmd
scripts\start_windows.bat
```

Two new black command windows should remain open:

- **Inventory / work-order authority** — `http://127.0.0.1:8011` (internal authentication enforced; direct `/state` access should fail).
- **JalRakshak UI / transaction engine** — `http://127.0.0.1:8000`.

The browser should open. If not, paste `http://127.0.0.1:8000` in Chrome or Edge. Use the login screen with `operator` / `246810`. The permanent **SIMULATED DATA** notice is expected.

To stop, close both command windows. To resume later, run `scripts\start_windows.bat` again; data persists locally until supervisor reset.

**Troubleshooting:** If inventory is offline, look at the window titled `JalRakshak Inventory`, make sure no other process uses port 8011 and restart both servers. Do not open only the gateway service and expect commits to work. To inspect health without signing in, navigate to `http://127.0.0.1:8000/api/health` and verify `inventory_online: true`.

## 5. The integrated workflow in the browser

1. Sign in as **operator**, choose **Incident console / Incident desk**, create an incident for **Pump 2 (P2)** with symptoms `Pump 2 baar-baar trip ho raha hai; vibration high`.
2. Click **Investigate**. Without a key, expect clearly labeled **OFFLINE_RULE_PREVIEW**, not a Gemini-generated answer. With valid reasoning credentials, the Gemini result is optional and must include verified source IDs.
3. Create a `RESERVE` proposal for part **BR-6205**, quantity **1** (Pump 2 model `AQUA-200`, Tank A feed). Choose **Read-back**, verify the equipment and quantity, acknowledge an uninterrupted read-back, then **Approve** using exact generated code `CONFIRM OP-XXXXXXXX`. Execute with fault `none`. Expect `COMMITTED` and a mock reservation ID.
4. Click **Correct asset** and enter **Pump 3 (P3)**. Expect a pending correction ID `COR-XXXXXXXX`, **verification hold**, **no immediate incident version change** and no release of the old stock.
5. Review the exact read-back: **Pump 3, Tank B feed, model NOVA-300**. The browser requires explicit human confirmation by typing `CONFIRM COR-XXXXXXXX` after read-back acknowledgement. Voice-generated "haan" alone cannot authorize compensation in v2.0.
6. Upon confirmed correction, expect incident **P3, version 2**, original reservation **COMPENSATED** following authoritative lookup/release, or `UNCONFIRMED` pending reconciliation until verified. For any held Tier-3 work order, supervisor review is required; the hold prevents further dispatch/commitment.
7. Propose the Pump 3 compatible part **BR-6307**, quantity **1**. Read back, approve and execute to see **COMMITTED**. Do not reuse Pump 2's original approval.
8. Use **Audit / Reliability Lab** to inspect state changes and distinguish `COMPENSATED` (reversed and verified) from `COMMITTED` (new valid commitment). The other modules are retained; the incident console is the primary workflow.

**Note:** Incident, operation, correction and reservation IDs are random. Copy the exact ID displayed on YOUR screen rather than literally entering `OP-XXXXXXXX` or `COR-XXXXXXXX`.

## 6. Automated regression tests (no Gemini key required)

Open a second CMD in the project directory and run:

```cmd
cd /d D:\JalRakshak_Resolve
scripts\test_windows.bat
```

Or directly:

```cmd
.venv\Scripts\python.exe -m pytest tests -q
```

**Verified when this ZIP was built:** 55 passed, 0 failed. The test script writes `data\last_fault_report.txt` and `data\last_fault_report.json` to YOUR copy. FastAPI deprecation warnings may appear. Local tests do not establish field reliability or real Gemini accuracy.

## 7. REAL HTTP scenario — start the services first

In a second CMD:

```cmd
cd /d D:\JalRakshak_Resolve
.venv\Scripts\python.exe scripts\run_signature_scenario.py
```

Expected output contains (IDs vary):

```text
Created INC-... · P2 · v1
Evidence: OFFLINE_RULE_PREVIEW INSPECT_MOUNTING_FIRST
Simulated lost response: UNCONFIRMED
Tentative correction: COR-... · hold=TRUE · still P2 v1
Authenticated correction: P3 v2
Unknown old reservation reconciled → COMPENSATED (verified release)
New BR-6307 reservation → COMMITTED
Audit chain PASS
```

For a late-success concurrency test with a deliberately slow external request:

```cmd
.venv\Scripts\python.exe scripts\run_http_race_scenario.py
```

Expected: `UNCONFIRMED` during the simulated dropped/late response, eventual `COMPENSATED`, audit chain valid. On a heavily loaded computer, race timing may vary; rerun and inspect output rather than editing the success criteria.

These scripts create new simulated records and do not delete other incidents. If your demo inventory runs low after many repeated scripts, ask a supervisor to **Export** and **Reset simulated data**.

## 8. Test the real Gemini account connection (optional and separately labeled)

After putting valid credentials in `.env`:

```cmd
.venv\Scripts\python.exe scripts\verify_gemini_connection.py
```

Expected **only if the selected model/route works**: `LIVE HANDSHAKE PASSED`, printed **model**, **SDK version** and **route**. A handshake is not proof of microphone input, Hindi/Hinglish correctness or interruptions.

Next, use Chrome/Edge (allow microphone on localhost) → **Voice Studio → Connect Gemini Live → Start microphone**. With headphones, speak `Pump 2 baar-baar trip ho raha hai`; ask for evidence in Hinglish, then interrupt the response. Verify events and measured latency. Keep the model's tools limited to proposals and read-only investigation: commit, correction confirmation and compensation remain human/server actions.

If connection fails, record the exact error and API route. Offline text/UI mode remains operational and is clearly labeled, but must **not** be called native voice.

## 9. Security and operational notes

- **No real equipment control, real sensor feeds or utility integration.** All site and backend data is fictional; writes persist to local mock service databases only.
- Do not expose port 8000 or 8011 beyond `127.0.0.1`, including a tunnel, public Wi-Fi port forward or Cloud Run, without replacing demo authentication, transport and internal-service security.
- `data/.inventory_service_token` is generated locally. It is deliberately excluded from the distributed ZIP and should not be shared.
- Changes to a correction stay tentative until authorized human confirmation. Failed, ambiguous, interrupted and expired read-backs cannot silently release a reservation.
- Tier-3 operations and irreversible dependencies may remain `INVALIDATED_HELD`; a label does not confer permission to dispatch.
- Backup or export local test results before supervisor reset. `data/*.sqlite3` should not be shared as field evidence.
- The Gemini Live voice path is coded, **not verified with a real paid model in this build environment**.

See `docs/TEST_CASES_EXPECTED_RESULTS.md` for the complete test matrix with user input values and expected results.
