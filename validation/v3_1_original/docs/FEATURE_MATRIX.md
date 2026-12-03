> **Historical v1 reference document.** Some statuses, architecture claims and commands below predate v2.0. For current verified behavior and Windows instructions, use `../README.md`, `SETUP_WINDOWS_V2.md`, and `TEST_CASES_EXPECTED_RESULTS.md`.

# Feature-by-feature fulfillment and evidence status

Status vocabulary: **I** = locally implemented; **T** = locally tested; **C** = code exists but external credentials/conditions needed; **P** = planned/future. Passing local tests does not verify live model behavior.

| Agreed capability | Status | Implementation evidence / limitation |
|---|---|---|
| Hindi/Hinglish-first real-time voice-to-voice Gemini | C | `server/live.py`, `web/app.js`; requires supported Live model and credentials; no live account verification |
| Natural turn-taking and barge-in | C | Received `interrupted` event clears queued playback; server assumes external calls continue |
| Optional browser TTS for offline read-back | I | Clearly labelled local preview, not Gemini native audio |
| Speech transcript vs model-requested asset comparison | I/C | Code compares when Live transcript exists; both are correlated model outputs |
| Authoritative asset identity + distinctive feed read-back | I/T | `resolve_asset`, `issue_readback` and tiered approval; sample test for vernacular labels |
| Two independent speech recognizers | P | Intentionally deferred pending real accuracy/cost evidence |
| Multiple simulated sources | I | English maintenance manuals, prior tickets, sensor observations, policy and graph |
| Cross-language Gemini evidence synthesis | C | `reasoning.py` optional real text Gemini call; offline mode is explicitly rules preview |
| Source-ID validation | I | Rejects unknown model citation IDs; outputs source IDs in UI |
| Numeric claim guard | I | Rejects model output with numerical claims absent from supplied evidence |
| Conflicting-hypothesis analysis | I/C | Offline baseline & Gemini implementation; diagnosis remains uncertain |
| Pump/tank/village dependency graph | I/T | Three pumps, two shared tanks, four villages; graph UI |
| Tank-level counterfactual ranges | I/T | Shared tank drawdown model, hand-checked unit test; never claimed field forecast |
| Reserving inventory via separate HTTP service | I/T | Real POST to separate localhost service with own SQLite; tested |
| Creating mock maintenance work orders | I/T | Supervisor-approved work-order API; tested |
| Tiered human approvals | I/T | UI read-back ack and explicit typed confirmation; demo role selector NOT production auth |
| Autonomous physical pump control | Excluded | Not present, by design |
| Immutable canonical action payload + hash | I/T | Operation hash and same-key payload conflict rejection |
| Idempotency epoch for amendment | I/T | Epoch advances after safe terminal operation; tests quantity amendment and correction back |
| Duplicate Gemini call handling | I/T | Stable identity independent of tool ID; tests replay |
| One live reservation per incident/part | I/T | Partial unique index in separate inventory service, plus local blocking |
| Concurrency last-unit contention | I/T | Two incident concurrent reservation test, one accepted |
| Incident-version conditional approval | I/T | Atomic `BEGIN IMMEDIATE` guard before external commit |
| Lost external response (`UNCONFIRMED`) | I/T | Fault injection `drop`; actual external HTTP service persists result |
| Reconciliation lookup by original idempotency key | I/T | Backend request journal, manual API and automated read-only watchdog |
| Escalation after reconciliation timeout | I | Watchdog; configurable values in code; timeout scenario not exercised against running daemon in this build |
| Late success after spoken correction | I/T | Reconciliation invalidates and verifies compensation; tested |
| Correction during compensation | I/T | New planning allowed; old compensation not cancelled; tested |
| Irreversible dependent child | I/T | `INVALIDATED_HELD` stops unsafe parent compensation; tested |
| Full event sourcing | Excluded | Append-only audit plus state tables chosen deliberately; reference-model replay only |
| Audit hash chain and tamper detection | I/T | Test changes past event and asserts verification fails |
| Live blast-radius action view | I | Incident desk dynamic dependency/operation states; not a full generic graph visualization library |
| Audio waveform and professional dashboard | I | Native HTML/CSS/JS design; UI screenshot not verified in this build environment |
| Fault suite and seeded reference-model tests | I/T | 28 passing local tests; count may increase after extensions |
| Separate 16 kHz PCM browser input / 24 kHz output | C | Coded WebSocket audio pipeline; must verify in Chrome/Edge and against real Live model |
| Initial operator feedback capture | I | Stores as unverified observation for human review, not auto-published knowledge |
| Latency measurements | I/C | First-audio timestamp recorded on actual model output; until Live session, no samples |
| Cost-per-incident measurement | P | Needs real usage metadata and verified current price list; hypothesis calculator provided |
| Live Gemini Enterprise Agent Platform deployment | P | Optional Docker staging; eligibility, access, persistent storage need verification |
| Multi-site real-world governance and SCADA integration | Future | Intentionally excluded from hackathon prototype |

## Implementation truthfulness

Only **local deterministic and HTTP simulated functions** have been exercised here. The Gemini client relay, external account permissions and natural voice must be independently tested with user's credential. The reference model and 28 local tests provide **bounded evidence**, not proof of absence of race conditions in production.
