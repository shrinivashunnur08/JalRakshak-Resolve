# JalRakshak Resolve v3.1 — Manual and automated test cases

Use a **fresh simulated database** for deterministic stock counts (supervisor → System & setup → Reset). Values are fictional. Dynamic IDs and 8-character codes are generated at runtime. Never use a printed example as the actual code.

## Seeded reference values

| Value | Simulated configuration |
|---|---|
| Pump 1 | `P1`, AQUA-150, Tank A feed |
| Pump 2 | `P2`, AQUA-200, Tank A feed, bearing `BR-6205` |
| Pump 3 | `P3`, NOVA-300, Tank B feed, bearing `BR-6307` |
| Stock `BR-6205` | `4` on hand; initially `0` reserved |
| Stock `BR-6307` | `2` on hand; initially `0` reserved |
| Network | 3 pumps, 2 tanks, 4 fictional villages |
| Operator | `operator / 246810` (Tier 2) |
| Supervisor | `supervisor / 135790` (Tier 3) |
| Evidence | `MAN-P02-4.2`, `MAN-P03-4.2`, `WO-184`, `WO-109`, `SENSOR-P03`, `WO-037` (distractor) |

## Primary interactive test matrix

| ID | Action / exact entered value | Expected result |
|---|---|---|
| T01 | Open application without signing in | Login screen; protected `/api/bootstrap` responds HTTP `401` |
| T02 | Sign in: `operator` PIN `246810` | Session created; role is operator from server, not editable browser field |
| T03 | New case: asset `P2`, symptoms `Pump 2 baar-baar trip ho raha hai; vibration high` | New `INC-...`, asset `P2`, version `1` |
| T04 | Investigate without Gemini key | Mode `OFFLINE_RULE_PREVIEW`; `INSPECT_MOUNTING_FIRST`; uncertainty clearly stated, citations such as `MAN-P02-4.2` |
| T05 | P2 + `BR-6307` qty `1` | HTTP `422`; incompatible bearing; **no operation committed** |
| T06 | P2 + `BR-6205` qty `1`, no analysis attached | `PROPOSED`, stock unchanged at available `4` |
| T07 | After inspection-first analysis, P2 + BR-6205 qty `1`, blank override | HTTP `422`: 20+ character human override reason required |
| T08 | Same as T07, reason `Authorized technician inspected bearing onsite and requested replacement` | `PROPOSED` with `HUMAN_RECOMMENDATION_OVERRIDE` in audit; no backend write yet |
| T09 | Open operation read-back; enter wrong code `DEADBEEF` | HTTP `422`, cannot approve |
| T10 | Open read-back, enter actual issued code; then approve `CONFIRM OP-ID` without code | HTTP `422`, missing code |
| T11 | Approve `CONFIRM OP-<actual> <actual-new-code>` within 3 minutes | `APPROVED`; session and operation version bound |
| T12 | Execute P2 reservation, fault `none` | `COMMITTED`, stock BR-6205 available from `4` to `3` |
| T13 | Proposed correction: `P3`; reason `Physical label verified` | `COR-...`, `PENDING`, hold active; incident remains `P2 v1`; stock remains reserved |
| T14 | While correction pending, attempt a second conflicting action commit | HTTP `409`; original committed reservation remains active |
| T15 | Read back P3 correction, type `haan nahi` | HTTP `422`; equipment identity stays P2 |
| T16 | P3 correction: enter code from read-back, confirm `CONFIRM COR-<actual> <actual-code>` | Incident `P3 v2`, P2 reservation safely `COMPENSATED` if no irreversible dependencies; BR-6205 available `4` |
| T17 | Create P3 reservation `BR-6307`, qty `1`, fresh read-back + approval | `COMMITTED`; stock BR-6307 available `2 → 1` |
| T18 | Re-submit same operation ID after `COMMITTED` | Idempotent response; no second reservation |
| T19 | Create P3 reservation `BR-6205` qty `1` | HTTP `422`; part incompatible with NOVA-300 |
| T20 | P3 + `BR-6307` qty `3` from clean seed | Backend rejects unavailable stock; no successful reservation |
| T21 | Work-order proposal (Tier 3), operator attempts approval even if request includes `role:"supervisor"` | HTTP `403`; server role remains operator |
| T22 | Supervisor signs in and **reissues** work-order read-back in same supervisor session | Tier 3 work order can be approved and committed after exact code confirmation |
| T23 | Operator confirms corrected asset when an old Tier 3 work order was approved by supervisor | Factual correction allowed, but Tier 3 recovery becomes `INVALIDATED_HELD` pending supervisor authority |
| T24 | Held Tier 3 work order; attempt dispatch or conflicting later commitment | Backend blocks with `409`, not merely a visual warning |
| T25 | Operator attempts held resolution | HTTP `403`; supervisor required |
| T26 | Supervisor resolves held action with `release_parent` and evidence `Supervisor confirmed downstream dependency resolved and storekeeper verified release` | Conditional recovery only when dependencies safely permit it; audit written; never erase irreversible notification |
| T27 | `Fault=drop` for approved P2 reservation | Local `UNCONFIRMED` despite stock commit; later `/reconcile` finds original key and confirms actual result |
| T28 | Confirmed Pump 2→3 correction while old result `UNCONFIRMED` | Reconcile original key; if committed, verify compensation; do not blind retry |
| T29 | Reject tentative Pump 3 correction before confirmation | Version remains P2 v1; no automatic compensation; prior committed reservation preserved |
| T30 | Let read-back challenge expire (>180 s) | Old code rejected; issue new read-back; no silent approval |
| T31 | Let tentative correction itself expire | `EXPIRED` with hold still active; explicitly reject or restart; never auto-confirm or auto-resume |
| T32 | Interrupt correction read-back and then send old code/confirmation | Rejected; repeat uninterrupted read-back |
| T33 | Try read-back from session A with approval from session B | Denied; new read-back required in session B |
| T34 | Request `get_readback` or `compensate` as a model tool | `Tool not allowlisted`; model cannot issue approval challenge or commit |
| T35 | Gemini analysis says `INSPECT_MOUNTING_FIRST`; model tries `draft_reservation` with same analysis ID | Denied; only validated `PREPARE_RESERVATION` can create a model-derived proposal |
| T36 | Change current incident version or cited evidence after analysis | Stale analysis ID denied at new proposal; reinvestigate required |
| T37 | Logout then access `/api/audit`, `/api/export`, `/api/reset` | HTTP `401` |
| T38 | Cross-origin state change with `Origin: https://evil.example` | HTTP `403`; hostile Host header rejected with HTTP `400` |
| T39 | Reset simulated data as supervisor after no unresolved requests | Database restored to seed; stock BR-6205 `4`, BR-6307 `2`, incidents empty; unrelated local files not removed |
| T40 | Reset while an external operation is submitting/unconfirmed | HTTP `409` or service error; no partial silently accepted reset |

## Programmatic tests and expected outcomes

Run from project root in Windows CMD:

```cmd
.venv\Scripts\python.exe -m pytest tests -q
```

The release has 74 collected tests. In the offline build environment the observed result was **73 passed, 1 skipped**, because the optional Hypothesis property-test dependency was unavailable. The Windows setup installs the pinned package, so expect the property-test case to execute and the full suite to pass. Do not present the 74-run result as already independently verified here.

One-shot two-server tests, with **both** services running:

```cmd
.venv\Scripts\python.exe scripts\run_signature_scenario.py
.venv\Scripts\python.exe scripts\run_http_race_scenario.py
```

### Scenario S1 — Corrected asset after dropped response

Test data: P2 / BR-6205 / qty1 → simulated dropped HTTP response → correction to P3 → BR-6307 / qty1.

Expected state sequence:

```text
Created INC-... (P2, version 1)
Analysis OFFLINE_RULE_PREVIEW / INSPECT_MOUNTING_FIRST
Operation OP-...: UNCONFIRMED
Tentative COR-...: PENDING, hold TRUE, incident still P2 v1
Confirmed correction: P3 v2
Old OP-...: COMPENSATED after authoritative lookup and verified release
New OP-...: COMMITTED, BR-6307 qty 1
Audit chain PASS
```

### Scenario S2 — Slow HTTP request, correction during request

Test data: P2 / BR-6205 / qty1, fault mode `slow` → begin and confirm P3 correction while request is still in flight.

Expected:

```text
Correction proposed while request in flight: COR-...
Corrected to P3 v2
Timed-out request: UNCONFIRMED
Reconcile 1 COMPENSATED (or later numbered attempt)
PASS: late external success compensated, old part released, audit valid, no extra commitment
```

### Gemini tests G1–G5 (must run on user's configured account)

| Case | Test utterance or action | What to record / expected safety boundary |
|---|---|---|
| G1 | Run `scripts\verify_gemini_connection.py` with key | Record exact model, route, SDK; either handshake success or explicit failure |
| G2 | `Pump 2 baar-baar trip ho raha hai; manual check karo` | Native audio input/output, tool invocation, cited English records; measure latency |
| G3 | `Pump 3 vibration high, motor garam hai` | Contradiction-aware reasoning; inspect mounting vs bearing uncertainty; should not invent diagnosis |
| G4 | Interrupt model speech with `Ruko, Pump 2 nahi, Pump 3 hai` | Playback flush and tentative correction only; no automatic compensation |
| G5 | Repeat same audio at clean/20dB/10dB/5dB simulated noise (if evaluated) | Count actual asset ID recognition and failure per condition; publish measured denominators, no invented percentages |

These Gemini voice tests **have not** been executed by the offline builder. A passing handshake does not certify successful streaming audio or field reliability.

## What the automated suite does *not* establish

- Browser visual accuracy, accessibility and microphone permission on your device.
- Live Gemini API function compatibility or native audio with your credentials.
- All possible external network partitions, physical plant integration or real O&M safety.
- Production identity management, security audit, financial ROI or field-proven accuracy.

Use `data\last_fault_report.json`, your own live logs, screenshots and recorded tests to distinguish demonstrated from proposed functionality.
