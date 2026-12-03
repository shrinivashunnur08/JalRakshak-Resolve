# Safety architecture, threat boundaries and operational semantics

## System diagram

```text
Chrome/Edge/React (local 127.0.0.1:5173)
  ├─ Login / Account / Incident Desk / Registry
  ├─ Correction & recovery / Work orders / Audit
  ├─ Evidence / Deterministic specialists / Sensor screening
  ├─ Gemini Live optional microphone (PCM16 16kHz)
  └─ Field draft notes and optional QR label camera
          │ HTTPS or local Vite proxy /api
          ▼
FastAPI (local 127.0.0.1:8000)
  ├─ Argon2 + opaque HttpOnly session cookie + CSRF
  ├─ permission checks for every protected route
  ├─ deterministic workflow.py state changes
  │    ├─ SQLite BEGIN IMMEDIATE transaction
  │    ├─ incident version compare-and-swap
  │    ├─ proposal/approval binding and hash
  │    ├─ one active local reservation per incident
  │    ├─ idempotent operation log
  │    ├─ verified release on correction
  │    └─ block commitments during UNCONFIRMED
  ├─ work orders with independent human signoff
  ├─ evidence, local knowledge, sensor data
  ├─ optional Gemini text critique (read-only)
  └─ optional websocket to Vertex/Developer Gemini Live (read-only)
          │
          ▼
SQLite (local demo only). No real pumps, vendors or remote inventory.
```

## Identity security implemented

- Role permissions mapped to `admin`, `supervisor`, `operator`, `technician`. Always check on backend; frontend button state is secondary.
- Argon2 hashes and hidden-password CLI entry; no seeded default credentials.
- 256-bit opaque session token cookie, SHA-256 of token in DB, `HttpOnly`, `SameSite=Strict`, `secure=true` only when configured for HTTPS.
- Non-GET state changes require CSRF; origin verified on writes. WebSocket requires trusted origin, login cookie, CSRF and consent handshake.
- Login failure counter with temporary lockout; audit log of all material operations. Dedicated recovery utility only for local trusted access.
- `JR_DATABASE_PATH` isolates pytest databases. All migrations additive; no destructive bootstrap.

**Not yet production-security certified:** Use proper HTTPS reverse proxy, secure cookies, CSRF/session revocation review, rate limiting across nodes, centralized secrets, MFA/SSO, code scanning, logs/privacy review, authenticated web socket load management, penetration testing and durable hosted database before real deployment.

## Correction invariant

Example fictional setup: P-02 in North Works/Tank A with bearing BR-6205. P-03 in East Works/Tank B with BR-6307.

1. Operator records incident. Version 1. Nothing actioned.
2. Qualified user proposes local part. Proposal binds asset, part and base version.
3. Supervisor/Administrator approves. Transaction checks site/asset data, stock, expected version, uniqueness and idempotency. Inserts approval hash, reservation, operation and audit; version increments.
4. If later operator corrects Pump 2 → Pump 3: correction performs an atomic release and read-back of old LOCAL reservation, marks old operation `COMPENSATED`, marks pending old proposals `STALE`, increments version and logs correction. Old approval cannot commit the replacement.
5. New proposal/approval for P-03/BR-6307 required. Audio transcript alone is insufficient to authorize mutation.
6. Unknown response injection: `UNCONFIRMED` blocks committing approval; read-only planning continues. Reconciliation utility only cancels a **simulated no-request-sent** operation after checking local DB. Actual distributed HTTP timeout / late-success recovery remains to be implemented for the real vendor adapter.

**Database specifics:** SQLite serializes concurrent writers through `BEGIN IMMEDIATE` and compares incident version in `UPDATE ... WHERE version=?`; uniqueness index allows only one ACTIVE reservation per incident. Physical suppliers would need their own idempotency and uniqueness constraints too. A transaction on SQLite is *not* an atomic transaction across a remote provider.

## Source assurance, model governance

- Seeded knowledge is labeled `SIMULATED`, not manufacturer-issued.
- Uploaded PDF text gets filename and page provenance; users must verify licensing, correct edition and source quality. PDF extraction is text-only; OCR and scanned images not supported.
- Gemini critique is optional, explicitly consented, and output source IDs are constrained to supplied source IDs; model is NOT permitted write APIs.
- Gemini Live is read-only with no operational tool definitions. Voice reports/corrections must be confirmed through deterministic backend UI.
- Sensor z-score is descriptive and not a calibrated risk probability or safety threshold.
- Field local drafts are browser storage only; do not store real confidential operational data or use them for guaranteed offline synchronization.

## What must be built before real utility pilots

Organization/site membership enforcement; supplier adapter with idempotent lookup and reconciliation-first late-success tests; immutable evidence custody; manual-citation evaluation; privacy/consent/legal review for voice, audio retention policy, noise/language benchmarks, production identity, encrypted backups, logging, Cloud SQL durable storage, monitoring and field staff sign-off.
