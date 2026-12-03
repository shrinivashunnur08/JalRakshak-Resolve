# Original v3.1 safety baseline vs. React application — parity ledger

## What is preserved

The complete supplied v3.1 FINAL source and test tree is present under `validation/v3_1_original/`. Its `server/engine.py`, `server/external.py`, `server/live.py`, `server/readback.py`, source fixture documents, role gate and 73+ regression assertions remain available. In this builder's environment the exact source passed **82 tests with 1 skipped**. The original safety engine has been deliberately kept **non-routable** from the React app, because that older application had a separate development identity, independent database, and simulated inventory HTTP service. Mounting it without reconciling identity and storage would create two unprotected islands, not one safe product.

## What the integrated app currently performs

The `backend/app/workflow.py` path handles real local SQLite transactions: proposal → supervisor approval → simulated reservation, version-bound correction → verified local release → compensation and fresh approval, and blocked unknown-operation fault simulation. User sessions, audit, file evidence, maintenance planning and the UI run through one backend. **51 tests passed** for this runtime at packaging time.

## What is NOT yet equivalent

- Original v3.1 separately enforceable mock inventory HTTP service + unknown-response reconciliation and late-success verification.
- Original correction hold/acknowledgment challenge and watchdog-related timeouts for remote actions.
- Original hash-chained audit/export verification and full dependency DAG consequence analysis.
- Original signature-shaped approval, read-back challenge and race/fault-injection suite on the new application's APIs.
- A merged historical dataset and migration from *original v3.1 engine storage* into *new Field Dossier schema*.

The two runtimes do not share databases or session/security authority. **Never copy the old v3.1 SQLite file over the integrated app's database** and never silently run both engines for the same real incident.

## Required merge acceptance procedure

1. Freeze and back up both code/data formats. Run both suites as baselines.
2. Define one incident/asset/operation schema and migration strategy; keep immutable mapping of original IDs and incident versions.
3. Replace local simulated reservation with an explicit inventory adapter interface, retaining a tested HTTP fault simulator. Implement C9/C10 uniqueness on the adapter side.
4. Port correction read-back signature/challenge, holds, timeout watchdog and reconcile-first/late-success cases into authenticated main API.
5. Add end-to-end HTTP tests running the app plus mock inventory in separate processes; verify retries, duplicate calls, crash recovery and late responses.
6. Verify hash-linked event ledger and immutable evidence provenance. Run authorization and tenant-scope tests.
7. Achieve old 82-test parity scenarios **against the new runtime**, not just passing independently. Only then mark v3.1 parity FULLY COMPLETE.

**Competition messaging:** Say “Advanced local state recovery demonstrated; original HTTP failure engine preserved as a regression reference; real vendor integrations remain in validation.” Do not claim the original and new engines are fully integrated.
