# JalRakshak Resolve

**Understand. Coordinate. Recover.**

Voice-first, agentic maintenance and decision-integrity platform for rural water infrastructure.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-23483D?style=flat-square)

**Build with Google Gemini Hackathon | PS 02 — Voice-Driven Agentic Workflow Automation | Team The Hallucinators**

## Live application and jury access

**[Open JalRakshak Resolve](https://jalrakshak-resolve-ai.onrender.com/)** — hosted on Render (Oregon).

No local installation or Google Cloud account is required to explore the operational demo. Use the following dedicated, public demonstration accounts. These accounts operate on shared fictional equipment, inventory and maintenance records only.

| Role | Username | Password | What to explore |
|---|---|---|---|
| Supervisor | `demo-supervisor` | `JR-Jury-Supervisor26!` | Incident review, approvals, reservations, maintenance verification and audit |
| Operator | `demo-operator` | `JR-Jury-Operator26!` | Field reports, spare proposals and equipment correction |
| Technician | `demo-technician` | `JR-Jury-Technician26!` | Assigned work orders and maintenance evidence |
| Administrator | `demo-admin` | Provided privately to authorized judges | Team and account management |
| AI evaluation (supervisor) | `ai-supervisor` | Provided privately to authorized judges | Gemini Live, evidence critique and four Gemini specialist modules |

Administrator and AI evaluation passwords are shared separately through a private jury-access note or the registered hackathon contact. They are not published in this public repository. Public operational accounts cannot invoke the hosted Gemini endpoints.

**Suggested evaluation:** sign in as operator, create an incident for P-02 (North Works, Tank A), propose its BR-6205 spare, and authorize it as supervisor. Return as operator and correct the same incident to P-03 (East Works, Tank B). Observe the compensated reservation, then create a fresh BR-6307 proposal for supervisor approval. Assign a technician, submit evidence and verify completion. Use separate browser profiles or sign out when switching accounts.

For the AI evaluation account, open Gemini Live, grant microphone consent and report a pump fault in Hinglish. Evidence review provides the Gemini specialist and critique controls. AI access is restricted to protect the API quota.

The free hosting instance may take time to wake after inactivity. Its shared demonstration database can reset on restart or redeployment. Do not enter real operational or personal data.

## The problem

A pump-house operator must communicate faults, identify the right asset, consult technical guidance, coordinate spares and obtain approval. A misheard or corrected equipment identifier can invalidate actions that have already been taken. Updating a conversation alone cannot undo an incorrect operational commitment.

JalRakshak Resolve connects field reports to controlled maintenance workflows and treats corrections as operational recovery transactions. AI proposes; deterministic services validate and execute; humans authorize.

## Flagship workflow: correction as a transaction

1. An operator reports repeated tripping and high vibration in Pump P-02.
2. The application validates the asset and prepares a spare-part proposal.
3. A supervisor approves a local simulated inventory reservation.
4. The operator corrects the equipment: “Pump 2 nahi, Pump 3 hai.”
5. The workflow compensates the incorrect reservation, updates the incident version and invalidates the old approval.
6. A replacement proposal requires fresh authorization; the audit history records the changes.

```mermaid
flowchart LR
    A[Report] --> B[Validate asset]
    B --> C[Proposal]
    C --> D[Human approval]
    D --> E[Local reservation]
    E --> F[Correction]
    F --> G[Compensate and verify]
    G --> H[Fresh proposal and approval]
```

The integrated prototype uses fictional operational data and a local inventory simulation. It never actuates physical pumps or dispatches real maintenance workers.

<!-- product-gallery:start -->
## Product preview

Actual application captures from the Field Dossier supervisor workspace using simulated asset records.

### Incident workspace

![Incident desk](docs/images/incident-desk.png)

### Asset registry

![Asset registry](docs/images/asset-registry.png)

### Evidence and specialist intelligence

![Evidence and specialist review](docs/images/evidence-review.png)

[Explore all ten product screens](docs/PRODUCT_PREVIEW.md) — voice intake, correction read-back, document ingestion, condition monitoring, preventive maintenance, field tools and operational audit.

<!-- product-gallery:end -->

## Implementation status

| Capability | Current status |
|---|---|
| Incidents, asset registry, approvals, local reservations and recovery | Implemented; local automated tests |
| Corrective and preventive maintenance, evidence and handovers | Local baseline implemented and tested |
| Evidence-linked diagnosis and document retrieval | Local lexical retrieval and deterministic analysis |
| Hindi/Hinglish/Marathi text interpretation, responsive UI, QR and draft tools | Partial local field capabilities |
| Gemini reasoning and four specialist calls | Gemini 3.1 Flash-Lite Developer API; local text connectivity verified; hosted specialist outputs require separate verification |
| Gemini Live bidirectional audio bridge | Gemini 3.8 Live via Developer API; hosted Hinglish interaction demonstrated |
| Full agent orchestration, semantic RAG, encrypted offline sync, tenant isolation and predictive models | Advanced roadmap; incomplete |
| External-service safety recovery | Separate v3.1 reference; full integrated parity pending |

## Agentic architecture

The target intelligence layer coordinates four specialists through a voice orchestrator. Diagnosis interprets symptoms, evidence retrieves sources, planning evaluates maintenance options and recovery analyzes the effect of corrections.

```mermaid
flowchart TD
    U[Field operator] --> V[Gemini Live voice]
    V --> O[Target voice orchestrator]
    O --> D[Diagnosis specialist]
    O --> E[Evidence specialist]
    O --> P[Planning specialist]
    O --> R[Recovery specialist]
    D --> S[Decision synthesis]
    E --> S
    P --> S
    R --> S
    S --> H[Human authorization]
    H --> W[Deterministic workflow engine]
    W --> I[Local inventory and maintenance]
    W --> A[Audit history]
```

This is the target integrated design. The current backend contains four separate, sequential Gemini specialist calls with source-ID filtering and consent checks, plus deterministic local analyses. Dynamic ADK orchestration and a fully connected voice-to-action workflow remain development requirements.

## Decision integrity

- Asset identity validation, role-based authorization and version-bound approvals.
- Idempotency and local reservation consistency safeguards.
- Local compensation on asset correction and simulated uncertain-operation handling.
- Durable audit history. An AI statement is not proof of successful execution.

The original v3.1 reference preserves independent HTTP recovery scenarios involving delayed responses, reconciliation and concurrent operations. Its separate test results do not establish parity in the current integrated application. See [Architecture and safety](docs/SAFETY_AND_ARCHITECTURE.md) and [Reconciliation and parity](docs/RECONCILIATION_AND_PARITY.md).

## Technology and repository layout

React / Vite · Python 3.12 / FastAPI · SQLite · Argon2 · Google Gen AI SDK 3.7.0 · pytest · Docker · Render (Oregon)

```text
backend/                     API, workflow, AI integrations and tests
frontend/                    React Field Dossier application
  src/components/           Incident, evidence, voice and maintenance views
docs/                        Architecture, evaluation and setup documentation
validation/v3_1_original/    Independent safety reference and tests
.gitignore                   Excluded runtime data and credentials
LICENSE                      MIT license
README.md                    Project overview and quick start
```

## Getting started (Windows CMD)

Prerequisites: Python 3.12, a Node.js LTS release compatible with the locked Vite version, npm and Git. Google credentials are not needed for local deterministic workflows.

```bat
git clone https://github.com/shrinivashunnur08/JalRakshak-Resolve.git
cd JalRakshak-Resolve
cd backend
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-validation.txt
.venv\Scripts\python.exe -m pip check
.venv\Scripts\python.exe scripts\check_schema.py
```

Create private application accounts (passwords of at least 12 characters):

```bat
.venv\Scripts\python.exe scripts\create_user.py --username admin01 --role admin
.venv\Scripts\python.exe scripts\create_user.py --username supervisor01 --role supervisor
.venv\Scripts\python.exe scripts\create_user.py --username operator01 --role operator
.venv\Scripts\python.exe scripts\create_user.py --username technician01 --role technician
```

Start the backend from `backend/`:

```bat
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open a second CMD window in the repository root:

```bat
cd frontend
npm ci
npm run dev
```

Open the [local application](http://127.0.0.1:5173), [health endpoint](http://127.0.0.1:8000/api/health) or [API documentation](http://127.0.0.1:8000/docs).

## Testing

From the repository root, in another terminal:

```bat
cd backend
.venv\Scripts\python.exe -m pytest tests -q
.venv\Scripts\python.exe scripts\check_schema.py
cd ..\validation\v3_1_original
..\..\backend\.venv\Scripts\python.exe -m pytest tests -q
cd ..\..\frontend
npm run build
```

Recorded baseline: 51 integrated backend tests passed; SQLite schema checks passed; the independent reference suite recorded 82 passes and one skip in the original build environment. A subsequent Windows integrated run recorded 51 passes and a successful frontend production build. Local Gemini text generation and Live audio generation passed; hosted Gemini Live interaction was demonstrated with a browser-observed connection time of 1,664 ms (one observation, not a benchmark). Hosted specialist execution and latest Windows reference rerun require separate evidence. An earlier Windows run exposed an HTTP-client mismatch; backend dependencies are pinned to the compatible FastAPI/Starlette/HTTPX combination. See the [43 manual acceptance scenarios](docs/COMPLETE_WINDOWS_TEST_MATRIX.md).

## Google Gemini configuration

Install the optional Google SDK from the backend directory:

```bat
.venv\Scripts\python.exe -m pip install -r requirements-gemini.txt
if not exist .env copy .env.example .env
notepad .env
```

The hosted application uses the Gemini Developer API (Google AI Studio), with `gemini-3.1-flash-lite` for reasoning and `gemini-3.8-live` for voice. Credentials are configured server-side. This is not a claim of deployed Gemini Enterprise Agent Platform or ADK orchestration.

Use the [Google AI configuration guide](docs/GOOGLE_CLOUD_CREDITS.md) to select the provider, authenticate, select currently supported model IDs and check billing. Do not run billable requests without authorization. The text connectivity command is ` .venv\Scripts\python.exe scripts\verify_gemini.py `; Live audio and specialist evaluation are separate checks. No credentials belong in source control.

## Operational value

Initial users are field operators, technicians and supervisors. The initial buyer hypothesis is a water-supply O&M contractor or utility maintenance organization. The proposed value is fewer avoidable coordination errors and incorrect commitments, better access to maintenance knowledge and improved traceability. Actual savings and field usability require pilot evidence.

## Documentation

| Document | Purpose |
|---|---|
| [API reference](docs/API_REFERENCE.md) | Backend endpoints |
| [Architecture and safety](docs/SAFETY_AND_ARCHITECTURE.md) | Safety design |
| [Roadmap](docs/LOCKED_ROADMAP_V31_TO_V60_15_CHUNKS.md) | Locked cumulative scope |
| [Acceptance matrix](docs/FINAL_ACCEPTANCE_MATRIX.md) | Implemented and pending capabilities |
| [Reconciliation and parity](docs/RECONCILIATION_AND_PARITY.md) | Reference engine integration |
| [Manual and automated testing](docs/COMPLETE_WINDOWS_TEST_MATRIX.md) | Acceptance scenarios |
| [Google AI setup](docs/GOOGLE_CLOUD_CREDITS.md) | Model and credential configuration |
| [Demo and measurement](docs/JURY_DEMO_AND_MEASUREMENT.md) | Evaluation procedure |
| [Measurement log](docs/MEASUREMENT_LOG.csv) | Record actual results |

## Responsible use

The prototype is not certified for real water infrastructure operations. Real deployment requires authorization, security, field validation and full integration testing. No production reliability, prediction accuracy or commercial savings are claimed without evidence.

## License and developer

[MIT License](LICENSE). Third-party dependencies and documents retain their own licenses.

Shrinivas Santosh Hunnur · Team The Hallucinators
