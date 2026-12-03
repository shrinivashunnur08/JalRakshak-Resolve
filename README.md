# JalRakshak Resolve — MASTER source package

**Start here:** [`START_HERE_NEW_DRIVE.md`](START_HERE_NEW_DRIVE.md).

This is a **working local development system + complete v3.1–v6.0 locked engineering scope**, not a declaration that all 15 chunks are deployed, validated, or integrated. It is a serious prototype prepared for the Build with Google Gemini prototype round. All provided assets, symptoms, parts and site data are fictional. **Never control a physical pump or commit real vendor actions with this code as-is.**

## Current implementation

- **Frontend:** React/Vite Field Dossier mineral-green sidebar, warm stone surfaces, clear incident docket, correction, evidence, preventive maintenance, voice, field and monitoring screens. **Existing core visual design preserved.**
- **Identity:** Argon2 hashed passwords, HTTP-only cookie sessions, role-bound APIs, CSRF, audit, manual account creation.
- **Core:** local incidents/assets; version-bound proposals; independent supervisor approvals; one-active-reservation constraint, idempotency, local release/compensation on P-02→P-03; simulated `UNCONFIRMED` blocking/reconcile fault lab; corrective work orders and evidence verification.
- **Maintenance:** recurring preventive schedules, local visit issue, operator/technician evidence and handover notes, independent verification. No real dispatch.
- **Intelligence:** source-attributed local notes/PDF excerpts, deterministic triage, basic sensor trend/heuristic labels, inspectable five-specialist local review; read-only textual Hindi/Hinglish/Marathi pump references; *optional* four separate Gemini specialist calls if configured.
- **Voice:** experimental bidirectional PCM Live bridge; no model-generated operational commit. Must verify microphone/voice on YOUR Google account.
- **Safety reference:** complete original v3.1 source under `validation/v3_1_original/`, with its independent HTTP/fault test suite. Reference code is NOT live-routed into the React backend and full runtime parity is NOT established.

## Run on a brand-new drive

```bat
cd /d F:\JalRakshak_Resolve_Master
setup-windows.cmd
```

Create accounts using `backend/scripts/create_user.py`, then launch `run-backend.cmd` and `run-frontend.cmd` in TWO terminals. Browser: `http://127.0.0.1:5173`. `F:` is only an example; replace with your new drive letter. See START HERE for full instructions.

## Verification records

- Builder environment: **51 integrated Python tests passed**; **82 old v3.1 Python tests passed + 1 skipped**. These are separate suites and DO NOT prove 82 old safety behaviors have been ported into one app.
- TypeScript JSX parser: all bundled JS and JSX parsed successfully; CSS syntax checked.
- Full Vite/npm build: **NOT verified in builder**, because DNS lookups for `registry.npmjs.org` failed. Run `npm install && npm run build` on Windows as documented.
- Actual Google Gemini voice, model access and coupon billing: **NOT verified**, require you to authorize the account and measure results.

## Authoritative documentation

- [`START_HERE_NEW_DRIVE.md`](START_HERE_NEW_DRIVE.md): detailed fresh-drive setup and credentials actions
- [`docs/COMPLETE_WINDOWS_TEST_MATRIX.md`](docs/COMPLETE_WINDOWS_TEST_MATRIX.md): 43 manual test cases + automated commands + expected results
- [`docs/GOOGLE_CLOUD_CREDITS.md`](docs/GOOGLE_CLOUD_CREDITS.md): $100 credit terms, safe redemption, Vertex project, keys, budgets and cloud costs
- [`docs/LOCKED_ROADMAP_V31_TO_V60_15_CHUNKS.md`](docs/LOCKED_ROADMAP_V31_TO_V60_15_CHUNKS.md): all six locked releases and 15 chunks, unshortened
- [`docs/FINAL_ACCEPTANCE_MATRIX.md`](docs/FINAL_ACCEPTANCE_MATRIX.md): precisely what is built, verified, partial or missing
- [`docs/RECONCILIATION_AND_PARITY.md`](docs/RECONCILIATION_AND_PARITY.md): original v3.1 versus main runtime safety behavior gaps
- [`docs/JURY_DEMO_AND_MEASUREMENT.md`](docs/JURY_DEMO_AND_MEASUREMENT.md): real-event feedback, 120-second demo, latency/ASR/data/ROI protocol
- [`docs/MEASUREMENT_LOG.csv`](docs/MEASUREMENT_LOG.csv): blank field measurement table, no fake results

**Never put your private promotional coupon, Gemini API key, Google ADC credentials or user SQLite DB into GitHub, the demo video or support messages.**
