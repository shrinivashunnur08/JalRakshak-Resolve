# Final acceptance matrix — do not confuse roadmap with shipped product

**Legend**
- **TESTED LOCAL**: verified by automated tests in this environment.
- **CODED, NOT LIVE VERIFIED**: source exists, but needs Windows, account, real vendor or hardware access.
- **PARTIAL**: a legitimate subset exists; scope is larger.
- **PENDING**: explicit locked requirement that is not delivered yet.

| Locked scope | Current state | Implemented evidence | Still required to claim complete |
|---|---|---|---|
| Field Dossier React/Vite UI | CODED, NOT LIVE VERIFIED | Original two CSS files, incident/asset/case/evidence/voice/maintenance/monitoring/team pages; TypeScript parser accepts JS/JSX | Full npm build and browser/phone visual QA |
| Local identities, roles, CSRF, audit | TESTED LOCAL | Argon2, salted password hash, server sessions, role/CSRF checks; tests | Cloud identity, MFA/SSO, production pen test |
| Incident register and master data | TESTED LOCAL | Four fictional pumps, incident events, versioning | Real data ingestion, site audit |
| Local approval and simulated inventory correction | TESTED LOCAL | P-02→P-03, idempotency, stale version, simulated compensation and fresh approval | Real vendor API, late success, two-system coordination, full v3.1 parity |
| Original v3.1 external HTTP safety source | TESTED REFERENCE ONLY | Exact v3.1 source and 82 passing tests + 1 skip | **Port and rerun those cases against ONE authenticated application** |
| Local corrective work orders | PARTIAL, TESTED LOCAL | Evidence submission, independent verification | Assignments, priorities, operational readiness, closure and integrations |
| Preventive maintenance | PARTIAL, TESTED LOCAL | Recurring plans, local issuance, worker assignment, submitted evidence/handover and supervisor verification; tests | Calendar integration, escalation rules, full maintenance history and proof of field repair |
| English/Hindi/Hinglish/Marathi text identification | PARTIAL, TESTED LOCAL | Read-only symbolic parser requires asset read-back, handles correction ambiguity | Actual voice ASR dialect benchmarks, higher vocabulary, equipment alias registry |
| Gemini Live voice | CODED, NOT LIVE VERIFIED | Browser PCM bridge, WebSocket, explicit consent and session event UI | Live Vertex session, noisy speech, interrupt/recovery and latency verified on user's account |
| Gemini evidence critique | CODED, NOT LIVE VERIFIED | Optional structured generation with sources and consent; no tool authority | Real model outputs, prompt injection and evidence benchmark |
| Four independent Gemini specialist calls | CODED, NOT LIVE VERIFIED | Separate Diagnosis/Evidence/Planning/Recovery calls and source ID validation, tests of validators | Actual Google calls, independent orchestration/ADK, fallback and evaluation |
| Retrieval | PARTIAL | Local PDF extraction, lexical retrieval and source pointers | Licensed manuals, semantic/vector search, evaluated recall/citation accuracy |
| Field mobile/QR/offline | PARTIAL | Responsive pages, browser local draft, optional QR camera | PWA, encryption, conflict-safe offline synchronization and device fleet testing |
| Organization & multi-site isolation | PENDING | Fictional site labels and global roles ONLY | Org IDs, tenant-filtered queries, policies and attacks across tenant boundaries |
| External integrations | PENDING | Mock/local simulator and original v3.1 HTTP reference | Real inventory/CMMS/messages/IoT permissions, idempotent webhooks, compensation |
| Sensor/anomaly | PARTIAL, TESTED LOCAL | Descriptive numeric stats and heuristic deviation, explicit non-prediction label | Calibrated thresholds, actual sensor datasets and validation |
| Predictive failure/RUL models | PENDING | Data/validation protocol only | Labeled longitudinal data, chronology-aware model, calibration, drift checks |
| Cloud deployment | PENDING | Instructions and optional SDK route | PostgreSQL/Cloud SQL migration, IAM, Secret Manager, backup/restore, Cloud Run and observability |
| Commercial validation | PENDING | Organizer feedback, pilot and ROI evidence plan | Real pilot, value measurement and signed buyer evidence |

**Current runnable integrated code and the retained original v3.1 engine are in the SAME ZIP but NOT yet merged into one set of incident transactions.** A bundled reference implementation is a safeguard against loss of code, not proof of full parity. See `docs/RECONCILIATION_AND_PARITY.md`.

**Locked v3.1–v6.0 scope and all C01–C15 remain mandatory development requirements.** No feature is dropped. No result is invented or declared live merely because code exists.
