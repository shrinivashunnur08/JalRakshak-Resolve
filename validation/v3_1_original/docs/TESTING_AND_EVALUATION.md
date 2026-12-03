> **Historical v1 reference document.** Some statuses, architecture claims and commands below predate v2.0. For current verified behavior and Windows instructions, use `../README.md`, `SETUP_WINDOWS_V2.md`, and `TEST_CASES_EXPECTED_RESULTS.md`.

# Evaluation plan and verification ledger

## What was executed during package generation

- `python -m compileall -q server`: passed.
- `node --check web/app.js`: passed.
- `python -m pytest tests -q`: **28 passed**, four non-failing warnings due to FastAPI's deprecated `on_event` registration. Run again yourself; environment versions may differ.
- Real local HTTP smoke test against **two running uvicorn processes**: open incident → source retrieval → draft reserve → acknowledge read-back → approve → send HTTP reservation with deliberately dropped response → correction Pump 2 to Pump 3 → reconcile → verified compensation; local audit hash verified. This was executed without Gemini credentials.
- Browser screenshot rendering in this environment was blocked by an administrator policy; HTML/JS syntax and REST response checks passed, but browser-level visual QA remains to be performed on your Windows laptop.
- Gemini Live handshake/audio, multilingual entity recognition and model reasoning: **not executed**, because no Google credential was supplied and `google-genai` could not be downloaded in the isolated build environment.

## Tests and intended F1–F18 scenarios

| Test | Injected condition | Expected | Current coverage |
|---|---|---|---|
| F1 | Response dropped after backend receives reservation | UNCONFIRMED → reconcile; no duplicate | Yes: test + real HTTP smoke |
| F2 | Slow backend response, late commit | Lookup/reconcile, no blind retry | Code; manual 8011 HTTP test needed |
| F3 | Same model action reissued with different call ID | One operation/key | Yes: replay/invariant tests |
| F4 | Correction during SUBMITTING | Version mismatch rejects stale outcome or compensates | Code; local test for stale unknown |
| F5 | Lookup endpoint unavailable | UNCONFIRMED / ESCALATED; no retry | Code, simulated via exception path |
| F6 | Compensation endpoint unavailable | ESCALATED and audit | Code, simulated by network failure path |
| F7 | Approval from vN reused at vN+1 | Rejected | Yes |
| F8 | Live WebSocket drops mid-commit | DB state survives session loss | Engine independent from Live; live reconnection not verified |
| F9 | ASR hears Pump 3 as Pump 2 | Mismatch/read-back before commit | Entity/read-back code; actual audio eval needed |
| F10 | Manual vs past incident conflicts | Cite both; no definite diagnosis | Mock records, optional Gemini reasoning unverified |
| F11 | Stock unavailable | Rejected; no inventory write | Yes |
| F12 | Nonreversible dependent action | INVALIDATED_HELD or escalation | Yes |
| F13 | Duplicate operator request | One effective reservation | Yes |
| F14 | Interrupted read-back followed by assent | Read-back/approval rejected | Yes |
| F15 | Correction while UNCONFIRMED, late success | Reconcile original, compensate stale action | Yes |
| F16 | Cross-version duplicate/amendment | Block unless terminal and new epoch | Yes |
| F17 | Correction during compensation | Continue release, block overlapping commitment | Yes |
| F18 | Duplicate request after verified reversal | New epoch/key and new approval | Yes |

**Important:** Coverage marked "Yes" refers to the local synthetic engine and/or mock API, not live Gemini speech recognition, a real utility plant, or proof of full system correctness.

## Run locally

```cmd
.venv\Scripts\python.exe -m pytest tests -v
.venv\Scripts\python.exe scripts\run_fault_suite.py
```

Outputs: `data/last_fault_report.txt` and `data/last_fault_report.json`. Each result includes the test count and exit code; do not alter them to imply a larger sample.

Manual real HTTP execution (with both servers running):

```cmd
.venv\Scripts\python.exe scripts\run_signature_scenario.py
```

## Useful additional tests once Live works

1. **Human voice:** 30–50 recorded utterances in Hindi/Hinglish; include Pump 2 / Pump 3 confusion, numeric quantities, accents and interruptions. Note speaker count; one speaker is NOT language generalization.
2. **Synthetic pump noise:** Use your OWN 16 kHz mono WAV:
   ```cmd
   .venv\Scripts\python.exe scripts\make_noise_variants.py sample_16khz.wav
   ```
   Generated variants at target SNR 20/10/5 dB are simulated noise mixes, not genuine plant audio. Keep a clean reference utterance and ground-truth asset ID.
3. **Manual scoring:** `correct entity / total`, wrong-action rate, clarification rate, comparison with and without input read-back. Do not use only easy synthetic voices.
4. **Interruption cases:** live session speech barge-in; compare blocking/non-blocking tool behavior available for your selected model. Do not assume cancellation of HTTP calls.
5. **Response latency:** Record utterance-end timestamp, first generated audio byte, tool start/end, total incident completion. Existing relay logs first audio relative to the **most recent input chunk**; that is not yet rigorous utterance-end latency. Add VAD timestamp logging during live evaluation before presenting p50/p95.
6. **Model cost:** collect real usage/token/audio metadata and multiply by Google's official rates. Include cloud/network/support costs for all-in cost per resolved incident; not currently calculated.
7. **HTTP races:** inject actual random delays, outage, duplicate call and eventual completion with separate running services. Keep a replayable seed.

## Statistical truthfulness

Zero observed failures in N independent test runs does not prove zero risk. For N sufficiently large, the rule-of-three gives a rough 95% upper bound around `3 / N`; use actual N and the scenario coverage. For correlated synthetic scenarios or non-independent outcomes, that bound may not apply directly. No percentile or dollar figure should be reported without genuine measurements.

## Important safety invariant details

- Each backend operation key is stable across retries; payload hash changes are rejected.
- A change in incident facts does not make an outstanding unknown operation disappear.
- New conflicting commitments wait for reconciliation, verified compensation or human resolution.
- Failed compensation leaves ESCALATED, not a false "reversed" message.
- The mock service enforces stock and one-live-reservation via a SQLite transaction and partial unique index.
- An irreversible dependent child makes a parent `INVALIDATED_HELD` until an authorized human resolves it.
- Test replay never resends HTTP operations to an actual backend.

## Cost and impact

The sample economics calculator displays hypothetical inputs (100 cases/month; 10 minutes saved; ₹300 per hour) and computes 16.7 staff hours / about ₹5,000 gross illustrative value before AI, hosting and support. The sample isn't a measurement. O&M statistics in the 2024 Jal Jeevan Mission assessment motivate the problem but are not project-impact statistics.
