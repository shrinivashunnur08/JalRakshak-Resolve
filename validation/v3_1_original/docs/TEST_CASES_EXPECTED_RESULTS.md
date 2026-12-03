# JalRakshak Resolve v2.0 — Test cases with exact values and expected results

**Scope:** Local simulated system; Python 3.12; two services (gateway `127.0.0.1:8000`, mock inventory `127.0.0.1:8011`). Log in as `operator` with PIN `246810`, or supervisor with PIN `135790` (unless changed in `.env`). All example asset/part numbers are fictional. Generated IDs vary.

**Core seeded values**

| Parameter | Value |
|---|---|
| Pump 2 | `P2`, model `AQUA-200`, `Tank A feed` |
| Pump 3 | `P3`, model `NOVA-300`, `Tank B feed` |
| Pump 2 compatible bearing | `BR-6205` (seed stock **4**) |
| Pump 3 compatible bearing | `BR-6307` (seed stock **2**) |
| Relevant historic P3 ticket | `WO-184` (loose mounting observed in past) |
| P3 manual | `MAN-P03-4.2` (multiple possible causes) |
| P3 sensor | `SENSOR-P03` (illustrative time 14:08) |
| Distractor | `WO-037` unrelated record, must not be treated as decisive diagnosis |

**Reset before manual stock-count assertions:** sign in as supervisor → System & Setup → Export if needed → Reset simulated data; sign back in as operator. This resets the fictional local service records. Running tests also uses isolated database fixtures rather than your main demo data.

## A. Manual UI cases

| Case | Steps / values to enter | Expected outcome |
|---|---|---|
| **T01 — Login** | username `operator`, PIN `246810` | Authenticated UI; role shown `operator`; SIMULATED DATA banner visible. Wrong PIN returns rejection (401 through API). |
| **T02 — Create fault** | Incident → asset `P2`, symptoms `Pump 2 baar-baar trip ho raha hai; vibration high` | New `INC-...`, asset P2, incident version **1**, no reservation yet. |
| **T03 — Evidence** | Investigate the P2 incident | In no-key mode, **OFFLINE_RULE_PREVIEW** with `INSPECT_MOUNTING_FIRST`; links to actual seeded source IDs; no invented verified diagnosis. With key, Gemini evidence must be labeled Gemini and sources checked. |
| **T04 — Valid spare** | Proposal `RESERVE`, part `BR-6205`, quantity `1`; read back, acknowledge, type exact `CONFIRM OP-...`, Execute fault `none` | Original `PROPOSED` → approved → `COMMITTED`, reservation persisted in separate mock service; stock available drops from **4 to 3** if this is the first reservation. |
| **T05 — Wrong-model part** | For P2 attempt `BR-6307`, qty `1` | Proposal or execution rejected due to model incompatibility; no inventory mutation. |
| **T06 — Inadequate stock** | For P3 attempt `BR-6307`, qty `3` (seed stock 2) | No successful reservation; no negative available stock; rejected or correctly escalated per inventory error. |
| **T07 — Tentative correction** | On P2 v1 with an existing reservation, Correct asset → `P3` | New `COR-...` in `PENDING` with **verification hold**. Incident stays **P2 v1** and the existing reservation stays untouched. Conflicting new submits blocked. |
| **T08 — Exact correction read-back** | Open that `COR-...` and read aloud the backend text | Must identify **Pump 3, Tank B feed, NOVA-300** and original incident. Model transcript alone cannot authorize correction. |
| **T09 — Confirm correction** | Acknowledge uninterrupted read-back; type `CONFIRM COR-...` using displayed ID | **P3 v2**; wrong P2 dependent reversible operations released only after verified authoritative recovery; old reservation becomes `COMPENSATED` when lookup succeeds. A new action requires a fresh approval. |
| **T10 — Replacement reservation** | New proposal for P3, `BR-6307` qty `1`; fresh readback and `CONFIRM OP-...` | New valid `COMMITTED` reservation; P3 stock available drops from **2 to 1** if no earlier reservation; old P2 `COMPENSATED` is distinctly marked. |
| **T11 — Reject correction** | Begin another P2→P3 correction then choose Reject correction | Incident remains P2 at original version; old committed reservation stays `COMMITTED`, no compensation; verification hold cleared. Before further execute, actual premises rechecked. |
| **T12 — Voice model isolation** | Ask Live tool to approve/compensate/confirm | These tools are **not in the allowlist**. Only read-only/proposal/correction-proposal tools exposed. No model-triggered compensation. |
| **T13 — Tier-3 permissions** | As operator propose `WORKORDER`, then try to approve | Operator receives **403**; switch to supervisor and complete correct read-back/approval; supervisor may approve. |
| **T14 — Held operation** | Supervisor-approved work order dependent on old P2 context; operator confirms factual correction P3 | Tier-3 recovery without supervisor authority produces `INVALIDATED_HELD`; dependent execution/dispatch is **blocked** pending supervisor resolution with explanation. |
| **T15 — Audit** | After T04 and T09, inspect Audit/trace | Version, operation states and verified reversal visible; hash-chain verification `valid: true`. |
| **T16 — Reset** | Sign in as supervisor → Export if wanted → Reset | Local simulated incidents/reservations reset and seeded stock restored P2 bearing 4, P3 bearing 2; operator is not permitted to reset. |

**About voice confirmation:** This release deliberately requires **typed human `CONFIRM COR-...` for consequential correction**. Standalone spoken "haan" is not accepted as confirmation. Native Live voice is supported for interaction and proposed corrections, not as an independent source of authorization.

## B. Fault and security scenarios

| Case | Given values / trigger | Expected outcome |
|---|---|---|
| **F01 — Response dropped** | Approved P2 `BR-6205` qty 1; execute with fault `drop` | `UNCONFIRMED`, **not CANCELLED**, same idempotency key retained. Reconcile finds actual backend status once available; no double reservation. |
| **F02 — Confirm after lost response** | F01 then P2→P3 confirmation | Original late/unknown P2 reservation is looked up and, if committed, verified released → `COMPENSATED`. New P3 action needs separate approval. |
| **F03 — Reject after lost response** | F01 then P2→P3 proposed but rejected | Incident stays P2; reconciled old reservation remains `COMMITTED`, **not** compensated solely because a correction was proposed. |
| **F04 — Slow request race** | Approved P2 qty 1; fault `slow`; 0.2s later confirmed P3 | In-flight result can be `UNCONFIRMED`, late backend success eventually reconciles to `COMPENSATED`; audit valid. Run supplied network race script. |
| **F05 — Interrupted read-back** | P2→P3; readback ACK `interrupted=true`, then attempt `CONFIRM COR-...` | Correction not confirmed; incident still P2 v1, hold remains and no release. |
| **F06 — Negated confirmation** | `haan nahi`, `haan`, or `CONFIRM COR-WRONGID` | Rejected; only exact human-typed confirmation bound to correction and session is accepted. |
| **F07 — Expired correction** | Let pending correction time out, or use expiry fixture | State `EXPIRED`; hold remains until explicitly resolved; late `CONFIRM COR-...` rejected. Never silently resumed or authorized. |
| **F08 — Stale evidence** | Obtain an `analysis_id`; change incident version or stock snapshot; submit proposal using old analysis ID | Proposal rejects stale analysis; can't create current executable action from old evidence. |
| **F09 — Other user's confirmation** | Operator A starts/readbacks; operator B/session attempts confirmation | Rejected (wrong session) even if the typed ID is correct. |
| **F10 — Tier-3 work-order recovery** | Supervisor-approved work order, operator tries compensation | Operator 403 / held; supervisor may authorize allowed recovery with validated evidence and dependencies. |
| **F11 — Irreversible dependent action** | Simulated NOTIFY/dispatch downstream of old reservation | Parent may be held `INVALIDATED_HELD`; never claim reversal of irreversible event; block unsafe new dispatch. |
| **F12 — Duplicate key** | Send same authorized operation twice, or repeated tool calls | Stable idempotency means at most one live external reservation for same operation. |
| **F13 — Concurrent last unit** | Two independent requests compete for remaining quantity 1 | At most one wins; authoritative service cannot commit two reservations consuming the same last unit. |
| **F14 — No login** | `POST /api/incidents` or `POST /api/operations/OP-ANY/compensate` without session | **401 Unauthorized**. |
| **F15 — Role spoofing** | Operator cookie plus JSON body `{"role":"supervisor"}` on approval | Ignored; operator remains tier 2; tier-3 action is denied **403**. |
| **F16 — Bypass inventory** | `GET http://127.0.0.1:8011/state` directly without server secret | **403**. Inventory is not a public interface. |
| **F17 — Gemini tool abuse** | Attempt model tool `approve`, `confirm_correction`, `compensate`, `resolve_held` | Not exposed; tool allowlist equality test detects regressions. |
| **F18 — Session expires** | Use expired cookie or sign out then POST state change | **401**, operation unchanged. |

## C. Exact commands and reports

From project root after setup:

```cmd
.venv\Scripts\python.exe -m pytest tests -q
```

**Verified build result:** `55 passed`. Tests cover engine, local ASGI requests, security route checks, graph/approval policies and the new correction/reasoning regressions. They do not prove native Gemini Live, field speech accuracy or production-grade authentication.

With **both servers running** in two other terminal windows:

```cmd
.venv\Scripts\python.exe scripts\run_signature_scenario.py
.venv\Scripts\python.exe scripts\run_http_race_scenario.py
```

Check `data\last_fault_report.json` after running `scripts\test_windows.bat`. `tests_passed` should read **55** if the same version succeeds on your computer. Random incident IDs and cumulative audit counts will vary.

For optional actual Gemini account handshake:

```cmd
.venv\Scripts\python.exe scripts\verify_gemini_connection.py
```

A passed handshake prints model ID, exact route and SDK version. **No live Gemini handshake or microphone/browser render test was performed successfully in the build environment.** This is a test step for the user, not a claimed result.

## D. Expected UI state vocabulary

- `PROPOSED`: request is drafted, no backend commitment.
- `AWAITING_APPROVAL` / `APPROVED`: server read-back and authorization process in progress or complete.
- `SUBMITTING`: external write in flight; cannot assume safe cancellation.
- `UNCONFIRMED`: request may have committed; authoritative lookup required.
- `COMMITTED`: actual successful backend commitment exists.
- `COMPENSATED`: original commit was reversed and the reversal verified.
- `CANCELLED`: no external submission occurred.
- `ESCALATED`: human verification or recovery required.
- `INVALIDATED_HELD`: invalidated but dependent/privileged/irreversible state prevents automatic reversal or progression.

Never treat `COMPENSATED`, `UNCONFIRMED`, `INVALIDATED_HELD` and `COMMITTED` as equivalent successes.
