# JalRakshak Resolve — Windows acceptance test matrix

**Test environment:** Use the root of the cloned repository after completing [Getting started](../README.md#getting-started-windows-cmd). Use Chrome/Edge, Python 3.12, Node LTS, two open CMD windows for servers and a third for tests. DO NOT use real customer/field data. All stock and pump operations below are a **local simulation**.

## 0. Preconditions

1. Follow [Getting started](../README.md#getting-started-windows-cmd). Confirm CMD backend `http://127.0.0.1:8000/api/health` returns `{"status":"ok", ...}`.
2. Confirm `http://127.0.0.1:5173` opens a styled **Welcome back** page, not unformatted HTML.
3. Create four accounts using `backend/scripts/create_user.py`, each with a unique private password: `admin01`, `supervisor01`, `operator01`, `technician01`. Do not test brute force (five failed logins temporarily lock an account).
4. Run the commands in [Testing](../README.md#testing). Target for this baseline: **51 integrated backend tests**, **82 original v3.1 tests + 1 skipped**, **Vite production build**. Exact counts change if you add tests; record actual results.
5. In your browser, use one tab/account at a time or separate private windows. Cookie sessions are per browser profile; switching accounts logs out the previous user in that browser session.

## A. Identity, UI and RBAC (UI-01–UI-08)

| ID | Steps | Expected / PASS gate |
|---|---|---|
| UI-01 | Open `127.0.0.1:5173` signed out | Editorial Field Dossier login with side panel, username/password; no protected records visible |
| UI-02 | Enter `supervisor01` and ONE wrong password | Login rejected; no record exposed; account still usable |
| UI-03 | Use correct supervisor password | Styled dark-green sidebar, original incident desk, username + role; no forced reload |
| UI-04 | Open Asset registry | Four fictional assets: P-01/P-02 (North Works / Tank A), P-03/P-04 (East Works / Tank B) |
| UI-05 | Open My account | Username, role, permissions, password change. Submit wrong current password; backend rejects |
| UI-06 | Refresh browser, then Sign out | Session persists on refresh; logout clears session; refresh after logout stays on login |
| UI-07 | Admin logs in → Team management → create disposable `fieldtech02` technician (private test password) | User shows in list; deactivate then login rejects; reactivate works; your admin user cannot deactivate themself |
| UI-08 | Technician logs in | Asset and case read permitted; **New field report** disabled; admin Team link hidden; cannot approve actions |

## B. Incident creation and core identity (UI-09–UI-12)

Use **operator01** for report, **supervisor01** for approval.

| ID | Steps | Expected / PASS gate |
|---|---|---|
| UI-09 | Operator → Incident desk → New field report → choose **P-02** → enter `Pump 2 repeatedly trips with high vibration during operation.` → Save | New incident in register; unique INC identifier and `REPORTED` event; no parts reserved |
| UI-10 | Select report → review case dossier | Pump P-02 and its real local master-data site/tank shown; no fake AI fault confirmation |
| UI-11 | Refresh page after creating incident | Same report persists from SQLite; list and event timeline remain consistent |
| UI-12 | Gemini Live page → type `Pump 2 nahi, Pump 3 hai` into **Read-back gate** → Inspect | Both P-02 and P-03 flagged, correction indicated, identity remains ambiguous; **no reservation or incident change** |

## C. Distinctive Pump 2 → Pump 3 correction and recovery (UI-13–UI-20)

Open **Correction & recovery** and select the P-02 incident just created. The screen is a controlled *LOCAL inventory* demo; read the current case version each time.

| ID | Steps | Expected / PASS gate |
|---|---|---|
| UI-13 | Create a proposal such as `Reserve the P-02 bearing after site verification.` | Proposal state `PROPOSED`, bound to P-02 and incident version; no stock reserved |
| UI-14 | Supervisor approves using the UI's version and approval controls | Reservation for P-02/BR-6205 becomes ACTIVE, version advances; operation is COMMITTED |
| UI-15 | Refresh the case, observe inventory | One active local reservation, available simulated stock reduced once, no duplicate |
| UI-16 | Correct asset to P-03 with current version | P-02 reservation RELEASED; old RESERVE operation COMPENSATED; Pump P-03/BR-6307 selected; **fresh approval required** |
| UI-17 | Attempt to reuse old P-02 proposal/version | Rejected HTTP 409; no new stock commitment |
| UI-18 | Create new Pump P-03 proposal, Supervisor approves | New P-03 reservation committed with BR-6307, new approval and incremented version |
| UI-19 | Exercise Fault Lab **on a separate incident** → inject a simulated UNCONFIRMED outcome | Approval blocked with HTTP 409; read-only proposal remains allowed; no real inventory API called |
| UI-20 | Reconcile the injected unknown outcome to CANCELLED and retry using fresh idempotency key | Approvals allowed again only after successful simulated reconciliation; event trail shows transition |

**Negative acceptance:** Never claim this locally simulated release proves externally delivered parts were canceled. The original v3.1 HTTP fault suite remains a separate safety reference until the two engines are truly merged.

## D. Work order + preventive maintenance (UI-21–UI-27)

| ID | Steps | Expected / PASS gate |
|---|---|---|
| UI-21 | On an incident with an approved local reservation, Supervisor creates a work order | Work order `OPEN`, bound to original asset/reservation; no physical technician dispatched |
| UI-22 | Operator/Technician submits at least 20 characters of evidence | Work order moves to `SUBMITTED`; no automatic verified closure |
| UI-23 | Supervisor separately verifies evidence | Work order `VERIFIED`; event/audit updated; same worker cannot substitute for supervisor approval |
| UI-24 | Supervisor → **Maintenance plans** → select P-03, cadence **30 days**, due date **today**, checklist with two clear inspection steps, assign `technician01`, Create schedule | New plan exists; due indicator visible; no external schedule created |
| UI-25 | Supervisor clicks **Issue local inspection visit** | Exactly one `ISSUED` visit for due date; next due advances by cadence |
| UI-26 | Sign out; Technician logs in → Maintenance plans → find assigned P-03 visit → enter detailed fictional evidence plus handover note → Submit | Visit becomes `SUBMITTED`; immutable assignee/visit identity preserved; not independently verified |
| UI-27 | Sign out; Supervisor logs in → Maintenance plans → Independently verify the submitted visit | Visit becomes `VERIFIED`; repeated verification rejected; audit records include actors |

**Do not confuse** preventive visits with fully linked corrective work orders, real workforce dispatch, regulatory approval or live safety checklists. Those remain acceptance requirements for v4.0.

## E. Evidence, intelligence, sensors (UI-28–UI-33)

| ID | Steps | Expected / PASS gate |
|---|---|---|
| UI-28 | Open Evidence review on your P-02 case | Simulated source IDs, provenance, uncertainty, deterministic specialist findings labeled correctly |
| UI-29 | Upload a PDF *you are licensed to use*, under 2 MB, at most 50 pages, with selectable English text | Local text index returns source chunks; no automatic OCR, no fake source quotation |
| UI-30 | Without checkbox consent, try requesting Gemini critique or specialists | Action disabled in UI or 422 from backend; no external calls |
| UI-31 | Configure Google and consent, then request Gemini critique | If real account/model available, response names actual model, flags uncertainty and only references imported IDs; record latency. A failure is NOT a pass |
| UI-32 | With consent and Google access, request four Gemini specialists | Distinct read-only calls for Diagnosis, Evidence, Planning and Recovery; cite only known source IDs, record per-call latency; no tools executed |
| UI-33 | Asset monitoring → enter at least 9 fictional readings | Descriptive stats and deviation, always `predictive_model_validated=false`; no invented probability of failure |

## F. Mobile / QR / offline experiments (UI-34–UI-37)

| ID | Steps | Expected / PASS gate |
|---|---|---|
| UI-34 | Resize Chrome to ~390px width / open device emulator | Sidebar/navigation remains usable; no horizontal cropping of primary controls |
| UI-35 | Field tools → save a fictional text note/draft → refresh | Browser-local draft persists in the same profile. This is not encrypted sync |
| UI-36 | Field tools → request QR camera on supported browser; scan mock equipment tag | Captured text requires user verification; it cannot independently authorize an asset action |
| UI-37 | Disconnect internet during draft creation (without disconnecting local app) | Existing loaded browser UI may still work, but complete offline PWA and conflict-safe synchronization are NOT implemented; record gap, don't mark release accepted |

## G. Real voice and Google credit evaluation (UI-38–UI-43)

Do not attempt until the local tests pass and the coupon is redeemed, service eligibility/budget checked, `backend/.env` configured and optional `google-genai` installed. Use a **fictional incident** and explicit microphone consent.

| ID | Steps | Evidence to record |
|---|---|---|
| UI-38 | `scripts/verify_gemini.py` sends ONE small text request | Real PASS/FAIL, exact Gemini model ID, region/project, wall time and estimated billed usage (never tokens/charges invented) |
| UI-39 | Gemini Live → consent → Connect → grant microphone → say “Pump 2 trip ho raha hai, vibration high” | Actual connection ready, heard response, transcript if available, audible quality and delay |
| UI-40 | Say “Nahi, Pump 3 hai, Tank B” during/after response | Observe interruption event, correct pump identity read-back and manual confirmation. Do NOT assume text model corrected incident |
| UI-41 | Repeat 5 English / 5 Hindi / 5 Hinglish / 5 Marathi utterances in quiet settings | For each, write expected vs actual pump ID, latency, recognition errors, model and audio conditions |
| UI-42 | Repeat in noisy environment and with network loss/reconnect (safe, non-operational) | Actual error rate, reconnection behavior, wrong-pump frequency and explicit unconfirmed outcomes; no claim of field validation without field test |
| UI-43 | Open Google Cloud Billing → Credits/Reports | Verify eligible promotional credit was applied to billed service; watch remaining balance and expiry; no spending beyond consent/budget |

Audio data and model responses may be provider-metered. Your coupon is unique; **never** include it in screenshots, logs or the demo.

## H. Backend command tests and negative gates

Run from a **THIRD CMD window** opened in the repository root:

```bat
cd backend
.venv\Scripts\python.exe -m pytest tests -q
.venv\Scripts\python.exe scripts\check_schema.py
cd ..\validation\v3_1_original
..\..\backend\.venv\Scripts\python.exe -m pytest tests -q
cd ..\..\frontend
npm run build
```

The previous source packaging checks here: **51 integrated tests passed; 82 v3.1 reference tests passed and one skipped.** The React source parsed, but full `npm run build` could not run in the builder because `registry.npmjs.org` DNS resolution failed. **Your Windows Vite build is mandatory for final acceptance.**

If there is a failure: record the FIRST traceback, filename and relevant output; don't delete database, remove authorization, hardcode responses or replace the entire UI. If login fails, check account, `.env` and temporary lockout. If WebSocket fails, check region/model, SDK, IAM, browser permission, live access and connection. If DNS fails, fix connectivity, not application logic.

## I. Hackathon evidence to collect (do not invent)

- A 90–120 second video showing UI, Pump 2 report, approved proposal, Pump 3 correction, compensated reservation and fresh approval.
- A separate real Gemini Live demonstration with actual model ID and transcript/voice in Hindi or Hinglish, no edited fake model output.
- Exact counts (N), model/region, p50/p95 timing where sample size supports it, recognition failure percentage and noisy-case failures.
- Original 82-reference and new 51-integrated test outputs clearly labeled as different architectures.
- Source citations from permitted documents, security/adversarial tests, real bill/credit evidence (without private identifiers), realistic pilot hypothesis and buyer.
- Explicit remaining risks: external HTTP parity, production IAM/tenant isolation, offline synchronization, real device/field validation, predictive models without historical data.

Passing the local tests proves only the tested software invariants; it does not certify suitability for production water systems or guarantee hackathon selection.
