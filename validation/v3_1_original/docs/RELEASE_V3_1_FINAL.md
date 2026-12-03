# JalRakshak Resolve v3.1 — Final cumulative local release

Version label **FINAL** means a delivered, tested source release for the agreed **simulated** application. It does *not* mean real Gemini audio or real utility operations have been verified. Keep the final package for your Windows installation and validation.

## Cumulative release history

| Version | Scope | Status |
|---|---|---|
| v1.0 | Initial simulated water network, incident state machine, inventory work orders, approvals and recovery | Superseded; tests 28/28 in matching older environment |
| v2.0 | Demo server sessions, two-phase correction, recovery authorization, held operations and grounded reasoning path | Superseded; 55/55 local tests with available dependencies |
| v3.0 checkpoint | One-time read-back code, model-only recommendation gating, session/host/origin checks, direct package pins | Archived milestone; local 70/70 tests, HTTP scenarios pass; optional Hypothesis property test not executed |
| **v3.1 final** | Honest test skips, safe paid Gemini POST, lifecycle cleanup, measured token counters, unified console review flow, preflight checks, detailed Windows guide and test matrix | **Delivered local source release**; 73 passed / 1 skipped offline, 2 HTTP scenarios passed before final documentation; browser localhost blocked, real Gemini not tested |

## Changes from v3.0

- Paid reasoning is only invoked through authenticated explicit `POST /api/incidents/{id}/reasoning` (request `{ "gemini": true }`). `GET /api/incidents/{id}/reasoning` is always an offline preview and cannot incur a model charge.
- Real Gemini reasoning usage metadata is recorded when available. Input and output token totals are shown; **no cost/ROI is invented**.
- Deprecated `@app.on_event` lifecycle moved to FastAPI lifespan. Watchdog errors are logged instead of silently swallowed.
- Frontend proposal form now attaches a fresh analysis and requests a written human override if it recommends inspection rather than reservation.
- Hypothesis test is **skipped explicitly**, not counted as a pass when its dependency is missing.
- Windows setup strictly selects Python 3.12/3.13 and pins direct dependencies. `scripts/verify_environment.py` checks actual installed package versions, and `data/installed_versions.txt` is generated during setup.
- Preserves all original workspaces. Main incident console remains default; the Simulated Data banner is permanent.

## Actual local verification scope

- Python syntax / import compilation: pass.
- JS syntax with Node.js: pass.
- Automated pytest: **73 passed, 1 skipped, 4 warnings** on Python 3.13. Skip was the optional Hypothesis-based randomized state test; deterministic reference-model sequences *did* run.
- Two real HTTP servers (not in-process only): signature correction and slow late-success compensation scenarios passed with the v3 confirmation challenge.
- Complete browser visual navigation: **not tested**, because sandbox browser blocks localhost.
- Real Gemini Live audio / separate Gemini reasoning: **not tested**, no account credentials or internet package installation available in build environment.
- Clean Windows install: **not tested** in this Linux build environment; run provided preflight and tests on Windows.

## Risk boundary

This application uses fixed local demo identities and simulated stock. A randomly generated, server-issued code verifies explicit browser interaction, but does **not prove** the person listened to or comprehended the read-back. Do not deploy the service to the internet, replace true IAM with demo PINs, or use it to control physical water equipment. All public claims must distinguish proposed behavior, local tests and field measurements.
