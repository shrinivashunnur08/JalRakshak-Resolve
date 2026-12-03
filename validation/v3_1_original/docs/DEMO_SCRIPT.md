> **Historical v1 reference document.** Some statuses, architecture claims and commands below predate v2.0. For current verified behavior and Windows instructions, use `../README.md`, `SETUP_WINDOWS_V2.md`, and `TEST_CASES_EXPECTED_RESULTS.md`.

# 120-second hackathon demonstration — planned recording

This is a **recommended live-recording script**, not a recording that has been made or a claim about measured performance. A functional Gemini Live connection and real microphone must be verified by you before filming. On-screen overlay must continuously say **SIMULATED OPERATIONAL DATA**.

## Before recording

- Run both services using `scripts\start_windows.bat`, confirm `/api/health` indicates inventory online.
- Set your actual Gemini credentials; run `scripts\verify_gemini_connection.py` and test native audio manually.
- Have a **fresh** case (or start with Create incident), stock with BR-6205 and BR-6307, no unknown operations.
- Use a headset to avoid echo. Prepare a reliable noise source at a mild, realistic volume. Do **not** falsely present synthetic sounds as actual plant recordings.
- Open a browser at 1280×720 or larger; zoom 90–100%. Show browser/agent/tool trace during the demonstration.
- Prepare a documented manual excerpt/incident record and real execution trace.

## Suggested timing

| Time | On screen | Voice/dialogue | Proof |
|---|---|---|---|
| 0–17 s | Live voice console, simulated data banner | Operator: "Pump 2 baar-baar trip ho raha hai, vibration bhi high hai." | Native microphone input; Hinglish recognition |
| 17–38 s | Evidence lab and short spoken reply | Gemini mentions previous incident, manual, uncertain diagnosis and useful next check; no unsupported certainty | Cited simulated knowledge IDs, short response |
| 38–60 s | Incident desk / proposal | Agent drafts part BR-6205. Backend read-back: "Pump 2, Tank A feed, bearing BR-6205, quantity one." Operator confirms | Explicit approval then separate HTTP reservation; `RES-...` ID |
| 60–88 s | Model speech interrupted | "Ruko, Pump 2 nahi, Pump 3 hai." | Visible interruption and version bump |
| 88–108 s | Dependency and action trace | System invalidates old spare, verifies release, updates Tank B impact and part BR-6307 | `RELEASED`, `COMPENSATED`, changed source/asset premises |
| 108–120 s | Fresh proposal, trace panel, metrics | Short recap: "Old reservation released and verified; Pump 3 requires fresh approval." | Current action not silently approved; response latency shown |

If the 120-second recording cannot reliably include both human approvals, favor the **verified correction** and show the fresh approval requirement as the final state. Do not fake API results with scripted text.

## Fault-injection evidence (outside the short video)

Run the script below against two HTTP services and capture its terminal output separately:

```cmd
.venv\Scripts\python.exe scripts\run_signature_scenario.py
```

For recorded no-response faults, go to Reliability lab → `Commit at backend, drop HTTP response`, execute, correct, reconcile. The original external operation remains queryable under its stable idempotency key.

## What not to claim

- Do not claim a sub-second audio latency before recording and measuring it.
- Do not claim support for all regional languages based on English or one Hinglish example.
- Do not claim manual 2024 JJM statistics represent product impact.
- Do not claim the simulated site is a real commissioned utility.
- Do not call a UI-preview browser speech synthesizer "Gemini native voice".
- Do not call a proposal an actual reservation unless the mock authority returned a committed record.
- Do not call a cancelled read-back authorization valid.
- Do not claim zero failures in N runs proves production reliability; report N and the rule-of-three uncertainty bound where applicable.

## Minimal fallback if Live API access is unavailable

The deterministic Incident Desk is still fully usable, and it can demonstrate correction, approval and compensation. Label that footage **OFFLINE TEXT + LOCAL MOCK BACKEND**, not native Gemini Live compliance. This fallback alone does **not** meet the event's mandatory live voice requirement.
