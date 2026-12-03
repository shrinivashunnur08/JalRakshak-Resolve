> **CUMULATIVE CHUNK C01 (26 Nov 2026):** This archive preserves v3.1 and adds explicit Gemini API route configuration, a disconnect safety cleanup, 9 new tests, and a unified build/design plan. Start with [Chunk 01 Windows Guide](docs/CHUNK_01_WINDOWS_GUIDE.md). **A live Gemini connection is not yet verified.** Original v3.1 documentation remains available; the Chunk 01 guide takes precedence for Gemini routing.

> **FINAL v3.1 RELEASE (24 November 2026):** Use [Windows install & operation](docs/SETUP_WINDOWS_FINAL.md), [manual test cases](docs/TEST_CASES_FINAL.md), and [release verification boundaries](docs/RELEASE_V3_1_FINAL.md). The v3.0 checkpoint remains separately available for comparison.

# JalRakshak Resolve — Integrated Application v3.1 (final local release)

**The Hallucinators · PS 02 — Voice-Driven Agentic Workflow Automation**

An integrated, local-first **simulated** water-operations incident agent with a formal responsive operator console, Hindi/Hinglish text and optional native Gemini Live audio, English-source evidence investigation, asset validation, dependency-aware recovery, independently persisted mock inventory/work-order actions, policy-driven approvals, and an auditable transaction ledger. No real pump, tank or village is operated or connected.

**v3.1 status (24 November 2026):** 73 local automated regression tests passed, one Hypothesis randomized-state test explicitly skipped because the dependency was unavailable in this build environment; two scenarios passed over **two actual localhost HTTP servers** with the new one-time code; JavaScript syntax checked. **Not verified:** a real Gemini Live account/audio session (no credentials), user-browser visual rendering (the build environment blocked Chromium from navigating to localhost), Hindi/Hinglish field accuracy, actual economics, production identity, real utility integration, hosted deployment. State changes are persisted in fictional SQLite databases. The positive tests are bounded evidence, not a production reliability claim.

## Get started (Windows 10/11, CMD)

1. Extract the ZIP to `D:\JalRakshak_Resolve` or any ordinary folder. Navigate into the folder containing `README.md`, `server` and `scripts`.
2. Install **Python 3.12 (64-bit)** from https://www.python.org/downloads/ (tick **Add Python to PATH**). Python 3.13 may also work; Python 3.15 was not evaluated.
3. Open **Command Prompt**:

   ```cmd
   cd /d D:\JalRakshak_Resolve
   scripts\setup_windows.bat
   ```

   This creates `.venv`, installs packages, and copies `.env.example` to `.env`. You need internet for pip.
4. Optional: edit `notepad .env` for the Gemini key/project and change the demo PINs. Without a Gemini key, all simulated backend/UI features and local tests work and reasoning is explicitly labeled **OFFLINE_RULE_PREVIEW**.
5. Start **both** separate localhost services:

   ```cmd
   scripts\start_windows.bat
   ```

   Open `http://127.0.0.1:8000` in Chrome or Edge. Keep both terminal windows open. Port **8000** hosts the UI and transaction engine, port **8011** hosts the independently authenticated mock inventory/work-order authority.
6. Sign in using local demo credentials: **operator / 246810** (tier 2) or **supervisor / 135790** (tier 3). Both are configurable in `.env`. Sessions and roles are derived server-side, not from browser-supplied role strings. **These PINs are demonstrations, not enterprise authentication.**
7. Use the integrated **Incident console** to report Pump 2, investigate evidence, propose a `BR-6205` reservation, read back the full asset + Tank A feed, acknowledge it, type `CONFIRM OP-... <VERIFICATION-CODE>`, execute against the mock backend, then start a **tentative** correction to Pump 3. Read back Pump 3 / Tank B feed / NOVA-300; explicitly type `CONFIRM COR-... <VERIFICATION-CODE>`. After verified recovery, create a new Pump 3 `BR-6307` reservation with a new approval.
8. Test locally:

   ```cmd
   scripts\test_windows.bat
   .venv\Scripts\python.exe scripts\run_signature_scenario.py
   .venv\Scripts\python.exe scripts\run_http_race_scenario.py
   ```

   The last two scripts require both running local services and create new simulated incidents. The offline build suite observed **73 passed, 1 skipped**; the pinned Windows install includes Hypothesis for the full 74-test target.
9. With valid Gemini credentials, optionally run `.venv\Scripts\python.exe scripts\verify_gemini_connection.py` and test the Voice Studio's native audio in Chrome or Edge. A model handshake must be verified on your account; a text-only fallback **is not** native voice.

**Detailed instructions:** [Final Windows setup & troubleshooting](docs/SETUP_WINDOWS_FINAL.md) and [final test cases with exact values / expected outcomes](docs/TEST_CASES_FINAL.md).

## Implemented modules and behaviors

| Area | Implemented | Verification boundary |
|---|---|---|
| Primary operator incident console | Voice status and transcript, evidence known/suggested/uncertain, proposals, action trace, recovery hold, simple dependency visualization, inline approvals | Syntax and HTTP tests; visual browser QA on user's computer still needed |
| Overview / Impact Planner | Fictional 3-pump, 2-tank, 4-village network; deterministic tank buffers, assumptions and ranges | Local computation, not real-world hydrological validation |
| Voice Studio | Live PCM WebSocket relay, interruption/playback handling, audio turn controls, multilingual prompt, proposal-only function tools | Code present; real Gemini audio **not** tested in this environment |
| Evidence Lab | English manuals, prior tickets, sensor snapshots, distractor, citation validation, structured Gemini recommendation, offline fallback | Offline tests pass; paid Gemini reasoning not account-tested |
| Inventory / Work Orders | Separate HTTP service and SQLite authority, atomic stock allocation, idempotent keys, data isolation token | Verified in local and real localhost HTTP tests |
| Correction & Recovery | PENDING→CONFIRMED/REJECTED/EXPIRED correction record, verification hold, version-bound approval, confirmed-authority recovery, reconciliation, compensation, INVALIDATED_HELD | Tested on simulated backend; not production safety certified |
| Identity and policy | Local server sessions, role-derived `Principal`, tier 2/3 permissions, policy table, unauthorized route/tool tests | Demo PIN/session security only, no SSO/TLS/product security audit |
| Reliability & Audit | Immutable-payload hash, append-only hash-linked trail, error/uncertainty states, fault injection, metrics/export, repeatable scenario scripts | 73 passed, 1 property test skipped locally; not exhaustive real-world F1–F18 proof |
| Supplemental workspaces | Operations/stock, Reliability Lab, System & Setup, evidence and operator feedback | Functionality retained cumulatively; not replaced by separate demo |

## Safety invariants

- A Gemini tool can **investigate, resolve an asset, open an incident, propose an operation, or propose a tentative correction**; it cannot directly approve, confirm a correction, compensate, or dispatch.
- **Live incident reasoning uses the actual Gemini reasoning path when configured** (`use_ai=True`); if a model fails, the result is explicitly flagged offline fallback, not passed off as Gemini.
- Each Gemini reasoning output is associated with an incident version **and** evidence snapshot hash. Stale analysis cannot be attached to a new action proposal.
- Asset correction is **tentative** until a server-issued uninterrupted read-back and an exact **human-typed** confirmation in the same authenticated demo session. Generic voice replies such as `haan` or `haan nahi` do not authorize release.
- An active or expired tentative correction holds conflicting new commitments. Expiry never silently authorizes or resumes; rejection requires explicit action.
- Factual correction is separate from authorization to reverse related operations. Example policy: `RESERVE` creation/recovery tier 2; `WORKORDER` tier 3; `NOTIFY` tier 3 and irreversible. An operator can correct the asset, but a supervisor-owned work order may remain `INVALIDATED_HELD` until a supervisor resolves it.
- Stock is owned by the independent inventory service. Unknown responses remain `UNCONFIRMED`, undergo idempotency-key lookup, and are safely compensated only after confirmed correction and permissible recovery. No blind retry. An irreversible downstream action prevents silent rollback.
- `COMPENSATED` means a reversal was verified; it is not a new success. `INVALIDATED_HELD` is enforced by the engine; it blocks unsafe progress, not just a colored UI label.
- No physical pump actuation, no real maintenance advice asserted as validated diagnosis, no fabricated impact, accuracy or ROI metrics.

## Real Gemini setup

**A. Google AI Studio / Gemini Developer API** — optional `.env` values:

```dotenv
GEMINI_API_KEY=YOUR_OWN_KEY
GEMINI_LIVE_MODEL=gemini-3.8-live
GEMINI_REASONING_MODEL=gemini-2.5-flash
```

**B. Google Cloud / Gemini Enterprise Agent Platform** — see `.env.example` and official SDK documentation for project, region, ADC and model access. The default model is a documented Live model but may not be offered by every account and API route. Use the verifier to record actual selected model, route and `google-genai` SDK version. Check exact event rules separately; no enterprise deployment/registration is claimed.

Keep `.env`, local session tokens, API keys, and `data/.inventory_service_token` private. The last token is created on first run and is **not included in the ZIP**.

## Project structure

```text
JalRakshak_Resolve/
  server/
    app.py            Authenticated UI, REST API and Live WebSocket
    auth.py           Server-derived local demo Principal and sessions
    policy.py         Centralized action creation/recovery policy
    engine.py         Versioned decisions, approvals, correction, recovery
    internal_auth.py  Private mock-service token
    external.py       Independent inventory / work-order HTTP service
    live.py           Native Gemini Live relay, proposal-only tool allowlist
    reasoning.py      English evidence, Gemini JSON and stale-hash guards
    seed.py           Fictional assets, stock, manuals, history, sensors
    common.py         Database and audit helpers
  web/                 Responsive operator dashboard HTML/CSS/JS
  tests/               55 automated engine/security/correction/reasoning tests
  scripts/             Windows setup/run/test, HTTP scenarios, live verifier
  docs/
    SETUP_WINDOWS_V2.md
    TEST_CASES_EXPECTED_RESULTS.md
    [earlier reference/architecture documents]
  data/                Empty at ZIP creation; SQLite files generated locally
  .env.example         Safe sample, no live credentials
  requirements.txt
  requirements-dev.txt
```

## Limits and responsibility

This is a substantial integrated **local simulated application**, not production software. Real Google credentials, paid Live usage, native Hindi/Hinglish accuracy, microphone audio and tool interruption behavior, third-party utility systems, secure identity provider, cloud deployment and actual purchaser ROI need independent verification. The field-inspection suggestions are not permission to operate machinery; site procedures and qualified human supervision govern physical operations. No specific commercial impact or zero real-world error rate is claimed.

The original v1 reference documents remain under `docs/` for context but may contain outdated assumptions. For v2, this README, `SETUP_WINDOWS_V2.md`, and `TEST_CASES_EXPECTED_RESULTS.md` take precedence.
