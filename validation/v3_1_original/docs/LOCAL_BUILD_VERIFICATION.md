> **Historical v1 reference document.** Some statuses, architecture claims and commands below predate v2.0. For current verified behavior and Windows instructions, use `../README.md`, `SETUP_WINDOWS_V2.md`, and `TEST_CASES_EXPECTED_RESULTS.md`.

# Build verification — 23 November 2026

**Version:** JalRakshak Resolve v1.0 (local simulated prototype)

**Passed:**

- Python module compilation: PASS.
- JavaScript `node --check web/app.js`: PASS.
- 28 local automated tests: PASS (10 FastAPI on-event deprecation warnings, no test failures).
- Local API `/api/health`, `/api/bootstrap`, `/api/incidents`, `/api/incidents/{id}/reasoning`, `/api/incidents/{id}/proposals`, read-back/approval/execute/correct/reconcile and `/api/audit`: PASS.
- Real localhost HTTP signature scenario: PASS, with independent uvicorn servers and separate SQLite files. P2 BR-6205 reservation → dropped response → asset corrected to P3 → original key lookup → verified release → fresh BR-6307 commitment. Audit chain PASS.
- Real localhost HTTP race: PASS; slow remote reserve still in flight while operator correction arrives; final original operation COMPENSATED, audit chain PASS.
- Shared-tank demand: test confirmed one Tank A buffer for both villages, not a duplicated buffer per village.

**Not verified in this build environment:**

- Google GenAI client library cannot be installed in the build sandbox (network DNS for PyPI unavailable). Code follows Google's public examples, but no real SDK runtime handshake was executed.
- No Gemini API key / Google Cloud identity provided: no native voice, multilingual/audio accuracy or Gemini text reasoning test was possible.
- Browser policy blocked Chromium from navigating to localhost and file://, so full visual UI acceptance testing remains to be done on user's Windows computer. HTML served correctly, static JS and CSS returned, JS passed syntax validation.
- No Cloud Run deployment, operator interviews, real equipment integration or measured unit economics.

**Claim scope:** Tests support the local simulated transaction logic only. They do not establish production reliability, global correctness or real-world O&M savings. See `data/last_fault_report.json` and `docs/TESTING_AND_EVALUATION.md`.
