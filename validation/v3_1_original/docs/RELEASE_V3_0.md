# JalRakshak Resolve v3.0 checkpoint (24 November 2026)

**Cumulative upgrade from v2.0.** Retains the operator console, network model, simulated inventory, Gemini Live integration code, evidence lab, correction/reconciliation engine and local scripts.

## Added
- Exact top-level dependency pins to prevent automatic FastAPI/Starlette major-version drift (not a full transitive hash lock).
- One-time 8-character read-back challenge, 180-second validity, tied to authenticated demo session and operation/correction ID. Code is SHA-256 hashed at rest; challenge is removed from audit/event display. The challenge confirms deliberate browser interaction, not that the operator actually heard audio.
- Backend verifies explicit `CONFIRM <ID> <CODE>` before approval or correction. A missing, rotated, expired, interrupted, reused, or cross-session challenge cannot authorize action.
- Gemini model-generated reservation proposal requires a current Gemini reasoning snapshot with `PREPARE_RESERVATION`; inspection-first decisions block that model proposal. Humans may override a referenced recommendation only with a recorded 20+ character reason, then normal approvals apply.
- Gemini's direct model-callable `get_readback` tool removed; issuance is reserved to the authenticated UI/API.
- HTTP Host allowlist and WebSocket Origin check for local demonstration.

## Locally verified
- Automated regression suite: **70 passed** on Linux Python 3.13 using FastAPI 0.128.2, Starlette 0.50.0, HTTPX 0.28.1, pytest 9.0.2.
- Two independent localhost HTTP-server scenarios: dropped-response correction, and slow late-success compensation (both passed).
- JavaScript syntax checked with Node.js.

## Not verified
- Installing these package pins from the internet on a clean Windows computer (pip network unavailable in the build environment).
- Real `google-genai==3.6.1` native audio / Gemini API sessions, Hindi/Hinglish quality, browser rendering, production authentication or field operations.

For Windows use the **final v3.1 package**, which contains updated full setup and manual test guides. This checkpoint is retained for reproducibility and comparison.
