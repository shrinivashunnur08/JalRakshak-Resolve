# LOCKED JalRakshak Resolve advanced roadmap — v3.1 to v6.0

**Binding project ambition:** A single cumulative, commercially credible, voice-first water-maintenance operations and decision-integrity platform. **Core flow:** Understand → Coordinate → Recover. **Product UI:** Field Dossier — warm stone, deep mineral green, restrained copper, meaningful case history and controlled action surfaces.

**Inclusion is not implementation proof.** Nothing below is removed as an optional vague future enhancement. Every remaining capability is an explicit product requirement, to be implemented and validated in dependency order.

## Release milestones

- **v3.1 — Decision-integrity baseline:** Incident/version records; asset master data and physical identity read-back; proposals; signed or bound approvals; deterministic tool boundaries; idempotency; transactions; duplicate-concurrency rejection; inventory reservation; compensation; reconcile-first for unknown/late network results; durable audit; dependency-aware recovery and external HTTP fault-injection regression.
- **v3.2 — Intelligent core:** Actual Gemini Live audio (not fake transcripts), bidirectional speech, turn interruption, Hindi/Hinglish correction, safe model/tool interactions, evidence-grounded diagnosis, explicit uncertainty, source IDs, correction invalidation and re-authorization; measured latency, text ASR errors and noisy-room tests.
- **v4.0 — Maintenance operations:** Corrective and preventive work orders, assignment, checklists, shifts/handovers, priorities, overdue escalations, servicing history, repair evidence, supervised verification, verified closure and follow-on schedules.
- **v4.5 — Field operations:** Phone-first responsive experience, Hindi/Marathi/local languages, audio notes, QR equipment identity, installable PWA, encrypted offline draft capture, versioned sync, conflict review, authenticated local access, backups, restoring and accessibility tests.
- **v5.0 — Organizational platform:** Multiple organizations and sites, enforced tenant/site isolation, configurable RBAC and approval chains, supervisor dashboards, lifecycle and fleet analysis, CMMS/inventory integrations, signed webhooks, messaging adapters, sensor connectors, operating costs, real permissions and audit privacy.
- **v6.0 — Advanced intelligence:** Specialized voice/diagnosis/evidence/planning/recovery agents coordinated and compared, semantic retrieval and retrieval quality metrics, calibrated anomaly and condition-based maintenance, trained historical failure/RUL models only with genuine data, drift monitoring, human feedback and error bounds.

## 15 ordered engineering chunks (none omitted)

| Chunk | Release | Development & acceptance gate |
|---|---|---|
| **C01** | v3.2 foundation | Establish and back up original v3.1 tests; verify schema, operational safety and Gemini route/model diagnostics; retain Field Dossier design |
| **C02** | v3.2 | Real Gemini Live audio mic/response, English and Hindi/Hinglish, session handshakes and reconnect testing |
| **C03** | v3.2 | Evidence-linked, structured Gemini reasoning; citations, uncertainty, low-confidence handling, hallucination and prompt-injection tests |
| **C04** | v3.2 | Bounded AI tool proposals, physical asset read-back, operator correction, compensating external actions, deterministic authorization and late-success faults |
| **C05** | v4.0 | Corrective work order lifecycle, assignments, checklists, safety approvals and durable evidence |
| **C06** | v4.0 | Preventive schedules, shifts, repair history, priority, escalations, independent verification and closure |
| **C07** | v4.5 | Phone-first screens, Hindi/Marathi intake, audio notes, asset QR checks, outdoor/noisy environment evaluation |
| **C08** | v4.5 | Offline PWA, encrypted field cache, conflict resolution, retries, authenticated sync, tested backup/restore |
| **C09** | v5.0 | Organizations, sites, supervisors, technician groups, configurable roles, authorization boundaries and audit isolation |
| **C10** | v5.0 | External CMMS/inventory/messaging/sensor adapters, idempotent webhooks, compensation and delayed-response integration tests |
| **C11** | v6.0 | Real specialist Gemini/ADK agent orchestration with budgets, provenance, evaluations and tool-free risk gates |
| **C12** | v6.0 | Licensed manuals and historical records, semantic/RAG retrieval, citation validity, multilingual knowledge search, benchmark sets |
| **C13** | v6.0 | Historical equipment telemetry, sensor calibration, trends, anomaly benchmarking and condition health scores |
| **C14** | v6.0 | Train/test prediction with chronology, calibrated uncertainty, baseline comparisons, field-value and drift checks; NOT invented accuracy |
| **C15** | all releases | Security/pentest, race & chaos, SLO latency, cloud deployment, observability, secrets/IAM, back-up restore drills, costs, real field pilot, measurable ROI and commercial validation |

## Non-negotiable safety invariants

1. LLM and browser text are **untrusted input**. Only deterministic services commit state.
2. Version-bound approval/read-back, payload hash, idempotency, atomic CAS and audit logs for state mutation.
3. One current reservation per incident and part; services enforce it independently; reconciliation before repeating network calls.
4. Late success, lost cancellation, duplicate calls, stale version, concurrent actions, disconnect during commit and retry are all tested.
5. Correction requires verified release/compensation and new approval. Uncertain operations block new conflicting commits but not safe read-only planning.
6. A verified closure requires real-world evidence and site authorization, not a model assurance.
7. Distinguish **fictional**, **test measured**, **founder reported**, **third-party sourced** and **field verified** data in every demo and document.
8. No real pump actuation or automated customer/provider notification without explicit approved integration and safety validation.
9. Work toward real Google Gemini Enterprise/Vertex integration with exact service/model IDs documented; evaluate quality, latency and operating cost.
10. Commercial fit and predicted reliability need measured evidence from actual operators, sites and equipment.

## Cumulative implementation rule

This repository includes an integrated demo runtime under `backend/` + `frontend/` and the tested original v3.1 code under `validation/v3_1_original/` as a **safety reference**. The original core's external service/advanced recovery behavior has not been fully ported into the new runtime. Its 82 tests are preserved as a regression target rather than falsely claiming equivalence. Reconcile and integrate that engine before any production or fully cumulative v3.1 parity claim. Preserve every working function while doing so.
