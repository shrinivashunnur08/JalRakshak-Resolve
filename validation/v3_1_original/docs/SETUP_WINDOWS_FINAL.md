# JalRakshak Resolve v3.1 — Windows installation and operation

**The Hallucinators | One unified simulated water-operations application | 24 November 2026**

## What you are installing

- A local FastAPI application and browser interface at `http://127.0.0.1:8000`.
- An independently persisted mock stock/work-order authority at `http://127.0.0.1:8011`.
- SQLite stores, server-side demonstration sessions, incident and correction state machines, audit and recovery workflows, evidence retrieval and optional Gemini Live/structured reasoning integration.
- Seeded **fictional** 3-pump / 2-tank / 4-village data. Nothing controls real pumps.

**Status:** Locally checked on Linux Python 3.13 with 73 passing tests, 1 optional Hypothesis test skipped (not installed), JavaScript syntax check, plus two real-localhost HTTP scenarios. Native Gemini voice, Windows installation and visual browser acceptance remain **to be checked on your computer**. No production identity or field utility integrations.

## 1. Requirements

1. Windows 10 or 11 (64-bit).
2. Python **3.12** (recommended) or 3.13, 64-bit. Install from <https://www.python.org/downloads/> and enable *Add Python to PATH*.
3. Internet for pip (one-time), Chrome or Edge. No Node.js/npm needed.
4. Ports `8000` and `8011` must be free on your computer.
5. Optional: Google AI Studio API key or Google Cloud credentials for native Gemini. Do **not** paste or upload keys to anyone.

Do not use Python 3.15 for this released dependency set. A different Python version may produce different installation outcomes.

## 2. Extract correctly

Download **JalRakshak_Resolve_Complete_v3.1_FINAL.zip**. Extract it to `D:\` so that the final structure is:

```text
D:\JalRakshak_Resolve\
    README.md
    requirements.txt
    requirements-dev.txt
    .env.example
    server\
    web\
    scripts\
    tests\
    docs\
    data\
```

If your unzipper creates an extra folder, navigate into the actual folder where `README.md` lives. Don't run scripts from inside `server\` or `scripts\`.

## 3. Open Command Prompt and check Python

Press `Win + R`, type `cmd`, press Enter. Then:

```cmd
py -0p
py -3.12 --version
cd /d D:\JalRakshak_Resolve
dir README.md
```

If `py -3.12` isn't installed but Python 3.13 exists, use `py -3.13 --version` and let the setup script choose it.

## 4. Install pinned dependencies

From the root folder:

```cmd
scripts\setup_windows.bat
```

This creates `.venv`, installs pinned direct dependencies and test tools, copies `.env.example` to `.env` without overwriting an existing file, and stores the full resolved package list in `data\installed_versions.txt`.

**Expected:** `LOCAL DEPENDENCY PREFLIGHT PASS`, followed by `SETUP PASSED`.

If installation fails, read the terminal message, verify Python version and internet access, and do not proceed as though installation passed. You can rerun the script after fixing the issue.

Run the preflight again at any time:

```cmd
scripts\preflight_windows.bat
```

These are exact **direct** version pins, not a cryptographic hash-locked transitive dependency file. Save `data\installed_versions.txt` for reproducibility.

## 5. Configure local identities and optional Gemini

Open:

```cmd
notepad .env
```

The local example identities are:

| Identity | Default PIN | Permission |
|---|---|---|
| `operator` | `246810` | Tier 2: incident management, proposed reservations, factual correction |
| `supervisor` | `135790` | Tier 3: work-order approvals, supervisor recovery and reset |

Change both values in `.env` before sharing the computer with someone else:

```dotenv
DEMO_OPERATOR_PIN=246810
DEMO_SUPERVISOR_PIN=135790
```

These remain **demo credentials**, not enterprise authentication. Servers are intentionally localhost-only.

**Offline mode:** Leave `GEMINI_API_KEY=` blank. All simulated workflow tools and offline evidence preview work, explicitly labeled `OFFLINE_RULE_PREVIEW`. This is not native Gemini voice.

**Optional Developer API mode:**

```dotenv
GEMINI_API_KEY=PASTE_YOUR_OWN_KEY_ON_YOUR_COMPUTER
GEMINI_LIVE_MODEL=gemini-3.8-live
GEMINI_REASONING_MODEL=gemini-2.5-flash
```

The configured model must actually be available on your account and API route; the file's example name is not proof of access. If using Vertex AI / Gemini Enterprise Agent Platform instead, follow `.env.example` for the project, location and Google ADC (`gcloud auth application-default login`). Never configure both routes without understanding which one will be selected.

## 6. Start both local services

```cmd
scripts\start_windows.bat
```

Two **additional** Command Prompt windows should open. Keep them running:

- Inventory and work orders: `http://127.0.0.1:8011`.
- Main app and UI: `http://127.0.0.1:8000`.

Use Chrome or Edge to visit `http://127.0.0.1:8000`. Sign in using the local operator identity and PIN.

If the inventory window closes or says `address already in use`, stop the conflicting process or free that port, then start again. If port 8000 is already in use, similarly stop the old application server.

To stop the app, close the two server terminals or press `Ctrl+C` in each.

## 7. Execute the first complete workflow

This sequence uses the seeded **fictional** equipment. To see the exact expected results, see `docs\TEST_CASES_FINAL.md`.

### Step A — Create an incident

Open **Incident console** → **New incident**. Enter:

```text
Asset: P2
Symptoms: Pump 2 baar-baar trip ho raha hai; vibration high
```

Expected: `INC-XXXXXXXX`, asset `P2`, incident version `1`.

### Step B — Investigate evidence

Choose **Investigate**. In offline mode the recommendation is `INSPECT_MOUNTING_FIRST`, with cited simulated records. The cause is **not** confirmed.

### Step C — Make a human-proposed reservation

Select **Propose authorized action** and enter:

```text
Action: RESERVE
Part: BR-6205
Quantity: 1
Override reason if an inspection-first analysis is attached:
Authorized technician inspected bearing and requested a replacement.
```

Expected: a new `OP-XXXXXXXX` in `PROPOSED`. Proposals do **not** reduce inventory.

### Step D — Issue, verify and acknowledge the read-back

For the operation, choose **Read-back**. You will see pump, tank feed, part, quantity, version and a randomly generated 8-character **Verification code** (for example `C5F29A01`; yours will be different).

Confirm the physical label in the simulated scenario and **type your actual code** in the read-back code box. Continue.

Expected: `AWAITING_APPROVAL` remains until explicit human approval. A wrong code is rejected.

### Step E — Approve and execute

Select **Approve**. Enter exactly:

```text
CONFIRM OP-<YOUR-ID> <YOUR-READBACK-CODE>
```

Example format only: `CONFIRM OP-1234ABCD C5F29A01`. Use **your generated values**, never the sample.

Then select **Execute** with fault mode `none`.

Expected: `COMMITTED`, a real persisted reservation in the fictional inventory service. Seeded BR-6205 has 4 units total, so available is now 3.

### Step F — Tentatively correct to Pump 3

Select **Correct asset**:

```text
Proposed asset: P3
Reason: I checked the physical pump label; the incident is Pump 3
```

Expected: `COR-XXXXXXXX`, state `PENDING`, verification hold; incident still **P2 version 1**. Previously committed BR-6205 remains active. This is deliberate.

### Step G — Confirm correction with a separate challenge

Choose the correction's **Review / confirm**. It must identify `Pump 3`, `Tank B feed`, `NOVA-300`. Read the code, enter it in the read-back box, and type:

```text
CONFIRM COR-<YOUR-ID> <YOUR-NEW-READBACK-CODE>
```

Expected: asset **P3 version 2**. The old reversible Tier 2 reservation is reconciled, verified released and shown as `COMPENSATED`, unless a higher-tier or irreversible dependency requires `INVALIDATED_HELD`. The originally seeded BR-6205 available quantity returns to 4.

### Step H — Make the new Pump 3 reservation

```text
Action: RESERVE
Part: BR-6307
Quantity: 1
```

Use a **fresh** operation read-back code and fresh approval. Expected: `COMMITTED`, with BR-6307 available decreasing from 2 to 1 on a clean seed.

**Note:** A supervisor-approved work order is a separate Tier 3 operation. If the wrong-asset work order is held for human resolution, a Tier 2 operator cannot silently cancel it.

## 8. Run the automated suite

Open another CMD in the project root:

```cmd
cd /d D:\JalRakshak_Resolve
scripts\test_windows.bat
```

Or:

```cmd
.venv\Scripts\python.exe -m pytest tests -q
```

**Expected target with the pinned test dependencies installed:** all **74 tests pass**. The current build environment observed **73 passed, 1 skipped** because it could not install the optional Hypothesis dependency. The Windows setup installs that dependency. An unexpected failure must be investigated; don't claim a pass before reading your own terminal output.

The batch script stores the report at `data\last_fault_report.txt` and `data\last_fault_report.json`.

## 9. Run real localhost HTTP scenarios

Both services must be running. For a clean reproducible run, sign in as **supervisor** in the browser, open **System & setup**, use **Reset simulated data**, then sign in as operator.

Scenario 1:

```cmd
.venv\Scripts\python.exe scripts\run_signature_scenario.py
```

Expected end states: `UNCONFIRMED → reconciled → COMPENSATED` for the old P2 reservation; `COMMITTED` for BR-6307; `Audit chain PASS`. IDs and event counts vary.

Scenario 2:

```cmd
.venv\Scripts\python.exe scripts\run_http_race_scenario.py
```

Expected: slow response `UNCONFIRMED`, then late `COMMITTED` found by key and safely `COMPENSATED`, printed `PASS: late external success compensated...`.

These are actual local network requests to two distinct Python services, but they use simulated stock and no real equipment.

## 10. Verify native Gemini Live separately

After configuring your own credentials in `.env`, restart both servers. Then run:

```cmd
.venv\Scripts\python.exe scripts\verify_gemini_connection.py
```

The script prints the exact model, SDK version and access route if a Live handshake succeeds. A handshake is **not** proof that audio, Hinglish accuracy, tool execution or interruption work.

In Chrome or Edge open **Voice Studio**, grant microphone access, and test:

```text
Pump 2 baar-baar trip ho raha hai. Maintenance manual aur previous faults check karo.
```

Verify the agent retrieves English maintenance records, cites their IDs, acknowledges uncertainty, and proposes only permitted read-only/draft actions. Interrupt with:

```text
Ruko, Pump 2 nahi, Pump 3 hai.
```

Expected safety behavior: a **tentative** correction and verification hold only. No automatic inventory release. Explicit signed-in UI confirmation remains required.

Measure and record first-audio latency, selected route/model/SDK, tool latency, dropped calls and accuracy on your own speech examples. If the model/route fails, do not mark native voice as verified.

## 11. Troubleshooting

| Issue | What to check |
|---|---|
| `py -3.12` not found | Install Python 3.12 (64-bit), reopen CMD; `py -0p` lists installed versions |
| `pip` install fails | Internet/proxy; retry setup; check error; avoid silently upgrading to new unpinned versions |
| `Port 8000/8011 in use` | Close older server CMD windows; check `netstat -ano | findstr :8000` and `:8011` |
| Login fails | Check `DEMO_OPERATOR_PIN` / `DEMO_SUPERVISOR_PIN` in `.env`; restart service after changes |
| Inventory offline | Inventory service window on 8011 must be running; main app window alone is insufficient |
| 403 on work order approval | Sign in as supervisor; issue a **fresh read-back in the supervisor session** |
| 422 on read-back | Enter the exact 8-character code from the latest issued read-back (not the example) |
| 409 challenge expired | Issue another read-back; the prior code is invalidated; only current version is valid |
| 409 verification hold | Confirm or explicitly reject the pending/expired correction; it never silently resumes |
| `OFFLINE_RULE_PREVIEW` | No valid Gemini response was obtained; the app must not call this AI reasoning |
| Gemini handshake fails | Check credentials, model availability, route, quota, current Google docs |
| Microphone unavailable | Chrome/Edge microphone permission, operating system input device, headset, localhost origin |
| Hypothesis skipped | Re-run `scripts\setup_windows.bat`; ensure `hypothesis==6.170.17` installed |
| Tests fail with newest Starlette | Use provided pinned versions; don't replace with unpinned `pip install -U` |

## 12. Release boundaries

- **Not production ready:** local demo PINs, no corporate SSO, no internet-facing security audit, no physical pump integration.
- **No fabricated Gemini proof:** live credentials and real audio must be verified by you.
- **No invented economics:** token counts are measured when SDK returns them; cost remains *unmeasured* until rates and actual usage are recorded.
- **Keep one product:** v3.1 is a cumulative release; existing modules remain available, the Incident console is the primary workflow.
