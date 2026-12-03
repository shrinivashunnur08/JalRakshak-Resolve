# HTTP routes and privileges — local prototype

Automatic interactive API docs: `http://127.0.0.1:8000/docs`.

| Method | Endpoint | Auth + effect |
|---|---|---|
| GET | `/api/health` | Public health metadata |
| GET | `/api/session` | Cookie checked; anonymous gets `{authenticated:false}` with HTTP 200 |
| POST | `/api/login` | User password → HttpOnly cookie, CSRF token |
| POST | `/api/logout` | Logged-in + CSRF; revoke session |
| POST | `/api/change-password` | Logged-in + CSRF; revoke other sessions |
| GET | `/api/bootstrap` | assets:read; assets+incidents |
| GET | `/api/incidents/{id}` | incident:read; case, proposals, events, approvals, operations, reservations, work orders |
| POST | `/api/incidents` | incident:create + CSRF; factual report |
| POST | `/api/incidents/{id}/proposals` | proposal:create + CSRF; no reservation |
| POST | `/api/incidents/{id}/approve` | proposal:approve + CSRF; version, idempotency, local part reservation |
| POST | `/api/incidents/{id}/correct` | incident:correct + CSRF; release verified, invalidate stale approvals |
| GET | `/api/inventory` | assets:read; fictional stock |
| POST | `/api/dev/incidents/{id}/inject-unknown` | supervisor/admin + CSRF; simulate unknown response, NO supplier call |
| POST | `/api/dev/incidents/{id}/reconcile/{operation_id}` | supervisor/admin + CSRF; cancel simulated unknown if local state clear |
| GET | `/api/work-orders` | incident:read; local work orders |
| POST | `/api/incidents/{id}/work-orders` | workorder:manage + CSRF; create after active reservation |
| POST | `/api/work-orders/{id}/submit` | approved logged-in role + CSRF; evidence note |
| POST | `/api/work-orders/{id}/verify` | workorder:verify + CSRF; independent verifier |
| GET | `/api/knowledge` | evidence:read; source-attributed snippets |
| POST | `/api/knowledge/upload` | evidence:upload + CSRF; licensed PDF text indexing (no OCR) |
| GET | `/api/incidents/{id}/evidence` | evidence:read; retrieved source text |
| GET | `/api/incidents/{id}/triage` | evidence:read; deterministic, not a diagnosis |
| GET | `/api/incidents/{id}/agent-review` | evidence:read; deterministic 5-specialist scaffold |
| POST | `/api/incidents/{id}/gemini-critique` | evidence:read + CSRF + consent; optional real paid read-only Gemini text |
| POST | `/api/sensors/readings` | sensor:write + CSRF; manual sensor record |
| GET | `/api/sensors/{asset_id}/insights` | sensor:read; descriptive z-score, no prediction |
| GET | `/api/audit` | audit:read; last 100 audit events |
| GET | `/api/users` | users:read; listed accounts |
| POST | `/api/users` | users:create + CSRF; hash password |
| PATCH | `/api/users/{id}` | users:manage + CSRF; activate/deactivate |
| WebSocket | `/api/voice/live` | trusted origin + cookie + first-message CSRF/consent; optional Google Live PCM only |

Error conventions: `401` no valid session, `403` unauthorized/CSRF, `404` unknown record, `409` stale version/unknown/conflict/duplicate, `422` invalid input, `502/503` external/model unavailable.

Remember: tools in `/api/dev/` are **local demo fault-injection only**. Do not deploy these routes in any production-facing service without explicit disablement or removal.


## New typed intake, preventive maintenance and Gemini specialists APIs

All `/api` operational endpoints (other than health/login/session) require an active session and the appropriate role; all POST endpoints require CSRF. `POST /api/intake/interpret` is READ-ONLY even though it accepts text.

| Endpoint | Role / permission | Action / constraints |
|---|---|---|
| `POST /api/intake/interpret` | `incident:read` + CSRF | Returns unverified text mentions and requires human pump/site read-back; NO state changes |
| `GET /api/maintenance` | `maintenance:read` | Lists simulated preventive plans/visits/eligible workers |
| `POST /api/maintenance/plans` | `maintenance:plan` | Create 1–365-day recurring local plan (max 12 checklist steps) |
| `POST /api/maintenance/plans/{id}/issue` | `maintenance:plan` | Issue a due visit once, advance plan date, no dispatch |
| `POST /api/maintenance/visits/{id}/submit` | `maintenance:submit` | Assigned operator/technician evidence and handover note |
| `POST /api/maintenance/visits/{id}/verify` | `maintenance:verify` | Independent supervisor/admin verification; repeated action blocked |
| `POST /api/incidents/{id}/gemini-specialists` | `evidence:read` + CSRF + explicit consent | Four optional **read-only** Gemini calls for Diagnosis/Evidence/Planning/Recovery; no tool calls/DB writes |

**IMPORTANT:** Previous v3.1 reference (`validation/v3_1_original`) has distinct endpoints/models/security and is **not** mounted at the same `/api` routes.
