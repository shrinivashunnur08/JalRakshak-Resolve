# Chunk 01 — actual changes and QA

Date: 26 November 2026. Source: preserved JalRakshak Resolve v3.1 final ZIP.

## Implemented now
- Added `server/gemini_config.py`: explicit offline/Developer/Enterprise/legacy-Vertex route, configurable API version.
- Applied shared SDK-client factory to `server/live.py`, `server/reasoning.py`.
- Added a conservative `finally` cleanup to invalidate earlier accepted Live correction read-back acknowledgements on session disconnect/failure.
- Updated `/api/health` non-secret route/version report.
- Updated `.env.example` to document Developer beta route and Enterprise/cloud route, and documented current candidate 3.8 Flash reasoning model.
- Replaced the verifier with explicit `--mode live` / `--mode reasoning` checks; never prints credentials.
- Added 9 deterministic unit tests (including a simulated failed handshake/disconnect test).
- Added Windows guide, master chunk plan and distinct Field Dossier UI design brief.
- Added an original, responsive Field Dossier **static preview** at `/assets/design_preview.html` with dedicated CSS. Main functional UI remains v3.1 until verified redesign parity.
- Static preview HTML and CSS both served HTTP 200 using the existing FastAPI app.

## Actual local verification
- v3.1 extracted baseline: **73 passed, 1 skipped** (offline dependencies available).
- After Chunk C01: **82 passed, 1 skipped** (offline dependencies available).
- `node --check web/app.js`: passed.
- `python -m compileall`: passed.
- Live API route: **NOT TESTED** (no user credentials in this environment).
- Enterprise project: **NOT TESTED**.
- Windows device: **NOT TESTED in this runtime**; user must run the provided Windows commands.

## Important safeguards / limitations
- Do not claim HTTP 404 is fixed until the user runs the verifier; version mismatch is one possible explanation, not proven cause.
- Existing simulated PIN login is **not production authentication**.
- Code does not operate physical water infrastructure.
- Do not publish `.env`, real database or internal service tokens.
- Existing UI is preserved in this safety-first chunk. `VISUAL_DIRECTION.md` sets the upcoming cohesive UI design; no claim of finished redesign.
