# Build with Google Gemini — jury rehearsal, no fabricated claims

## Organizer feedback received 26 November 2026

Your approval email recognizes the **spoken correction as a transaction that cancels/replans dependent actions**, human approval and the fact that the AI cannot control physical pumps. Their deficiencies: working demo proof, actual Gemini service/model naming, English manual retrieval, noisy pump-house and beyond-Hinglish evaluation, latency metrics and credible payer/ROI evidence. This is not a guarantee of selection.

## Recommended 120-second core demonstration

| Timing | Demonstrate | Evidence |
|---|---|---|
| 00–15 s | Supervisor logs into Field Dossier; selects fictional Pump P-02 | Equipment master data visible, local demo labeling |
| 15–35 s | Operator report: “Pump 2 trip ho raha hai, vibration high” via genuine Live voice IF verified; otherwise clearly label text-input demo | Actual Gemini model, input output, measured latency; no fabricated voice |
| 35–55 s | Propose bearing / supervisor explicitly approves | Case version, approval payload and idempotency; locally simulated stock |
| 55–80 s | Operator corrects Pump 2 → Pump 3 | P-02 reservation release verified locally and prior commit COMPENSATED |
| 80–100 s | Attempt stale approval fails; issue fresh P-03 proposal | New version, part BR-6307, forced new approval |
| 100–120 s | Read audit and highlight unknown-response fault lab | Durable events, blocked UNCONFIRMED, no physical actuation |

## Separate 2–3 minute technical deep dive

- Show original v3.1 HTTP safety regression and explain it remains reference until ported, avoiding two inconsistent live engines.
- Show input parser ambiguity from a noisy/multiple-ID correction.
- Show licensed source excerpts and AI output that cites only recognized source IDs.
- Show four read-only Gemini specialist results if your account passed verification, with per-call timings.
- Show preventive plan → technician submit → independent supervisor verify.
- Show evidence that role permissions blocked an Operator from approving or making admin accounts.

## Capture real model evidence

Use `docs/MEASUREMENT_LOG.csv` as a blank worksheet (do not ship invented numbers). For each utterance record timestamp, model exact ID, API route, speaker language, real noise category, target pump ID, recognized pump, read-back outcome, latency observed by browser, and unexpected events. Record rejected/failed calls too.

**Latency:** Browser-reported live connect time is not speech-to-speech p95. Start/end the same event boundary for each sample. State N and environment. Use quantiles only after enough samples; for a 5-run sample, show individual durations rather than misleading precision.

**ASR/correction quality:** Compare actual transcription vs expected asset and site. Small N zero errors is a small-N observation, not “100% accurate in field.” Model voice recognition and local symbolic text normalization are separate experiments.

## Pilot and business evidence questions

1. Which buyer holds maintenance budget (rural water scheme contractor, municipal utility, district operations, private O&M operator)? Get permission before naming an agency.
2. What is typical ticket arrival, rework due to wrong asset, spare misreservation, technician travel and closure-time baseline? Record real N and observation window.
3. What would the existing ticketing/CMMS system cost? Define integration expense and operator training costs, not just LLM per-token prices.
4. Which narrow pilot has data-sharing consent? One locality, 3–5 pump assets, no automated control or customer notification initially.
5. Show recoveries and harm avoided, but never infer monetary savings without measured baseline and counterfactual evidence.

## Must not say

- “All 15 chunks are production complete” (false).
- “Actual supplier reservations are compensated” (current integrated path is a local simulation).
- “Predictive maintenance verified” (no real labeled dataset).
- “Gemini Enterprise verified” before running the actual credited Google project.
- “No errors” without specifying sample size and failure-injection coverage.
