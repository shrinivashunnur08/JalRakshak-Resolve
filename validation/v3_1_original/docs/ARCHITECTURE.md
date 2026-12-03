> **Historical v1 reference document.** Some statuses, architecture claims and commands below predate v2.0. For current verified behavior and Windows instructions, use `../README.md`, `SETUP_WINDOWS_V2.md`, and `TEST_CASES_EXPECTED_RESULTS.md`.

# Architecture and transaction design

## Components

```mermaid
flowchart LR
    U["Operator · Hindi / Hinglish"] --> B["Browser console\nMic · transcript · trace"]
    B <-->|"PCM 16k in · 24k out\nWebSocket"| G["FastAPI gateway"]
    G <--> L["Gemini Live API\nNative voice · proposals only"]
    G --> R["Gemini text reasoning\nOptional · citations checked"]
    G --> P["Deterministic engine\nPremises · approvals · state"]
    P --> A[("App SQLite\nIncident · ops · audit")]
    P <-->|"real HTTP\nidempotency key"| M["Separate mock service"]
    M --> S[("Inventory SQLite\nAuthority · work orders")]
    P --> V["Reconciler\nTimeout · late result · compensation"]
    V --> M
```

All infrastructure records are *simulated*. This diagram is a description of the code in the project, not proof of a real utility deployment.

## Key entities

| Table | Role |
|---|---|
| `incident` | Authoritative current incident version and asset |
| `incident_version` | Immutable historical fact snapshots |
| `operation` | Immutable payload/hash and stable intent/epoch idempotency key |
| `approval` | Role, explicit confirmation, incident version |
| `premise` | Facts an operation depends on, e.g. `ASSET_IS`, `PART_FITS` |
| `dependency` | Directed relationship between actions |
| `audit` | Hash-chained append-only transition log (tamper-evident locally, not production-grade immutability) |
| `stock` | Inventory authority's on-hand quantity |
| `reservation` | Authoritative active/released stock reservations with partial unique index |
| `request_log` | Separate backend key lookup: `PENDING` / `COMMITTED` / `REJECTED` |
| `knowledge` | Simulated manual, tickets, policies, telemetry and scheme graph |
| `metric` | Measured timestamps and outcomes only |

## Commit state sequence

```mermaid
stateDiagram-v2
    [*] --> PROPOSED
    PROPOSED --> AWAITING_APPROVAL: Read-back issued
    AWAITING_APPROVAL --> APPROVED: Human confirms + authorized role
    APPROVED --> SUBMITTING: Atomic incident/approval check
    SUBMITTING --> COMMITTED: External confirmed
    SUBMITTING --> UNCONFIRMED: Timeout/response loss
    SUBMITTING --> REJECTED: Authoritative refusal
    UNCONFIRMED --> COMMITTED: Reconcile success (current)
    UNCONFIRMED --> INVALIDATED: Reconcile success (stale)
    UNCONFIRMED --> NOT_COMMITTED: Authoritative not found
    NOT_COMMITTED --> SUBMITTING: Same-key manual retry, current approval
    UNCONFIRMED --> ESCALATED: Deadline exceeded, still unknown
    COMMITTED --> INVALIDATED: Premises no longer hold
    INVALIDATED --> COMPENSATING: No irreversible child
    INVALIDATED --> INVALIDATED_HELD: Irreversible child present
    COMPENSATING --> COMPENSATED: Verified reversal
    COMPENSATING --> ESCALATED: Cannot verify
    PROPOSED --> CANCELLED: Correction
    AWAITING_APPROVAL --> CANCELLED: Correction
    APPROVED --> CANCELLED: Correction
```

`INVALIDATED_HELD` does not mean reversal succeeded. Human revalidation/resolution is needed. `ESCALATED` uncertain operations remain eligible for later **lookup**, but never blind reserve retries.

## Crucial failure window

Local DB and external inventory DB cannot share an atomic transaction. Therefore:

1. Within one **local BEGIN IMMEDIATE** transaction, validate incident version, premises and approval, and write `SUBMITTING` plus audit event.
2. Outside the local transaction, send HTTP to the authoritative mock service with the stable operation key and payload hash. **Do not hold the local lock during a network call.**
3. If HTTP succeeds, compare current version and premises again; if corrected, mark invalidated and compensate.
4. If the response is lost, mark `UNCONFIRMED`, never `FAILED`; the backend's `request_log` supports authoritative lookup. The watchdog attempts read-only reconciliation.
5. If compensation succeeds, verify **both** the compensation key result and the original reservation's released status before marking `COMPENSATED`.
6. If compensation cannot be proven or a child action is irreversible, block conflicting new commits and escalate/hold.

## Idempotency / epochs

A key is `sha256({incident_id,kind,target,epoch})`. The canonical full payload and its SHA-256 hash are immutable and stored separately. The backend rejects the same key with a different payload. A new epoch for the same action/target can only be proposed after the previous attempt was **CANCELLED, COMPENSATED or REJECTED**. `ESCALATED`, `UNCONFIRMED`, `SUBMITTING`, `COMMITTED`, `INVALIDATED_HELD` and `COMPENSATING` are never bypassed by version bumps. Incompatible quantity amendments explicitly compensate and reapprove rather than mutating an existing request.

**Safety caution:** `REJECTED` may be terminal for an individual request, but do not use it as authority to make an unsafe external retry without verifying the service's rejection semantics. This mock service has a durable request journal.

## Corrections and cascading dependencies

```mermaid
flowchart TD
 A["Pump 2 reported"] --> B["Part BR-6205 reserved"]
 B --> C["Work-order draft prepared"]
 C --> D["Optional notification dispatched"]
 X["Correction: Pump 3"] --> Y{"Which premises changed?"}
 Y --> B
 Y --> C
 Y --> D
 B --> E{"Irreversible child exists?"}
 E -->|No| F["Release by key and verify → COMPENSATED"]
 E -->|Yes| H["INVALIDATED_HELD → human resolution"]
 F --> P["New Pump 3 proposal BR-6307"]
 P --> Q["Fresh read-back and approval"]
```

Read-only planning can occur during compensation, but conflicting commits cannot. A second correction back to Pump 2 does not cancel an ongoing release; once verified, a new epoch and fresh approval are required.

## Impact model

For **each shared tank**, not each village, compute:

`aggregate_demand_klh = sum(demand_klh of all villages served by that tank)`

`remaining_supply_klh = sum(available connected pump flows excluding faulted asset)`

`net_drawdown_klh = max(0, aggregate_demand - remaining_supply)`

`shared_buffer_h = current_tank_level_kl / net_drawdown_klh` if drawdown > 0; otherwise no deficit under this scenario.

`shortfall_hours_range = max(0, assumed_repair_hours_bounds - shared_buffer_h)`.

Households are summed only once for the shared tank, not once per village with a separately assigned full tank. Every datum is **simulated**; this is not a hydraulic or operationally calibrated prediction. Missing real inputs must lead to an unknown impact, not invented precision.

## Human authorization

- Tier 0: read-only automatic queries.
- Tier 1: draft incident data only.
- Tier 2: reserve spare only after exact read-back of pump + feed + part + quantity + current version and explicit authenticated-in-principle human approval (demo role selector is not secure identity verification).
- Tier 3: work order or notification requires supervisor role in local demonstration.
- Physical pump actuation: **not supported**.

Model tool declarations contain **no `approve`, `execute`, `reserve`, `switch_pump` or `dispatch` action**. Only human-directed deterministic APIs can commit.

## Scope warning

Code includes a prototype relay for the Google GenAI Python SDK, but a live session was not verified in the build environment. Live model behavior must be tested with your own credentials. No claim of end-to-end Gemini reliability is implied by local backend tests.
