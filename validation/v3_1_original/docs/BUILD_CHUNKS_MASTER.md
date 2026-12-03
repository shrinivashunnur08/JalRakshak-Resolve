# JalRakshak Resolve — unified product development chunks

**One cumulative application. No modules in a separate future-enhancement category.**
This plan is the implementation breakdown of the locked master roadmap, not a guarantee of production readiness.

| Chunk | Version track | Scope | Gate to pass |
|---|---|---|---|
| C01 | v3.1 → v3.2 | Reproducible baseline; explicit Gemini routes; connection diagnostics; disconnect read-back invalidation | Backend tests pass; route config tested; live remains unverified until owner runs it |
| C02 | v3.2 | Real Live microphone/audio relay, interruption handling, safe tools, session resume | 5 repeat real Live calls and 5 safe tool interactions (smoke, not statistical proof) |
| C03 | v3.2 | Adaptive evidence reasoning, valid citations, cases with counter-evidence, agent-vs-rule comparison | Measured evaluation, no invented citations; source changes handled |
| C04 | v3.2 | Operator journey UX, readable correction cascade, trace with authoritative states, adversarial evidence | Full P2→P3 recovery, direct API/replay/late-response/disconnect tests |
| C05 | v4.0 | Asset hierarchy, work-order lifecycle, technician assignments, handovers, verified closure | Ordinary 3-day repair supported with test audit |
| C06 | v4.0 | Preventive scheduling, inspection checklists, priorities, escalations and maintenance history | Repeat schedules and overdue actions correctly tracked |
| C07 | v4.5 | Mobile-first experience, multilingual/voice-note/text intake, QR checks | Field interaction tests and asset identity guard |
| C08 | v4.5 | Safe offline drafts, synchronization conflicts, real identity, logging, backups | No unauthorized offline queued commits, restore verified |
| C09 | v5.0 | Organization and site boundaries, supervisor fleet views and configurable policies | Cross-tenant isolation and policy tests |
| C10 | v5.0 | Adapter architecture: inventory/CMMS/messaging/telemetry, real contract tests | Each claimed integration exercised against real test endpoint/credentials |
| C11 | v6.0 | Specialized diagnosis/evidence/planning/recovery agents, agent evaluation | Multi-agent baseline outperforms or justifies cost vs single agent |
| C12 | v6.0 | Ranked and semantic retrieval, source support checking, multilingual evaluation | Retrieval quality and grounded response measures |
| C13 | v6.0 | Equipment trend analysis, anomaly detection, condition-based maintenance | False-alarm/missed-alarm evaluation on labeled data |
| C14 | v6.0 | Predictive maintenance, calibration, human confirmation, monitoring | Historical evaluation plus prospective verification; no unsupported forecasts |
| C15 | all | Security reviews, user tests, operating cost, real pilot data, competition evidence | Verified claims only; production gate distinct from demo gate |

**No scope deletion:** Existing features remain. Scope sequencing is intentional: advanced modules should not conceal broken prerequisites.

## Technology boundaries
- Web frontend v3.1: existing semantic HTML/CSS/JavaScript. Restyle without resetting features; consider React/TypeScript migration only with side-by-side feature parity and tests.
- API: existing Python FastAPI + Pydantic. OpenAPI at http://127.0.0.1:8000/docs when started.
- State: SQLite for one-user local development. Revisit PostgreSQL and migrations once multi-tenant/field requirements are tested.
- External operations: independent HTTP inventory and work order service; stable idempotency and reconcile-first.
- AI: Gemini native Live + separate structured reasoning calls, with explicit provider configuration. Multi-agent later is model analysis; no agent writes commitments directly.
- UI verification: keyboard/screen-reader basics, contrast, narrow mobile viewport, loading/error/empty and disconnected states, not just a screenshot.
- Security: demo PINs never represent production authentication. No physical pump control.
