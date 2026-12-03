
# JalRakshak Resolve

### Understand. Coordinate. Recover.

**Voice-first agentic maintenance and decision-integrity platform for rural water infrastructure.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?style=flat-square&logo=react&logoColor=black)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?style=flat-square&logo=google&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/Integrated_Tests-51_Passed-2E7D32?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-23483D?style=flat-square)

---

## Overview

JalRakshak Resolve is an AI-assisted operational platform designed to transform field maintenance reports into structured, evidence-grounded and human-authorized maintenance workflows.

Built for distributed water infrastructure, the platform combines multilingual interaction, specialist intelligence, maintenance coordination and deterministic recovery mechanisms.

Its defining innovation is **correction-aware decision integrity** — ensuring that operational commitments remain consistent when the information behind those commitments changes.

> What happens when an AI agent has already acted on information that is subsequently corrected?

JalRakshak Resolve addresses this challenge by connecting conversational intelligence with version-aware approvals, transaction reconciliation, compensation and controlled re-planning.

**AI proposes. Deterministic services validate and execute. Humans remain in control.**

---

## Competition

| Particular | Details |
|---|---|
| Competition | Build with Google Gemini Hackathon |
| Challenge | PS 02 — Voice-Driven Agentic Workflow Automation |
| Project | JalRakshak Resolve |
| Team | The Hallucinators |
| Developer | Shrinivas Santosh Hunnur |
| Domain | Water Infrastructure Operations & Maintenance |
| Stage | Shortlisted — Prototype Development |

---

## The Problem

Water infrastructure maintenance teams frequently operate in environments characterized by fragmented information, language barriers, noisy machinery and time-sensitive operational decisions.

A single pump failure can involve equipment identification, technical diagnosis, inventory verification, spare-part reservations, maintenance assignments and supervisor authorization.

An incorrect equipment identifier or a correction arriving after an operational action has already been committed can lead to:

- Incorrect spare-part reservations.
- Duplicate operational commitments.
- Invalid maintenance assignments.
- Stale approvals.
- Inconsistent operational records.
- Unnecessary coordination and rework.

Conventional conversational automation may correct the dialogue without addressing the downstream consequences.

JalRakshak Resolve treats such corrections as controlled operational transactions.

---

## Core Innovation

### Correction as a Transaction

An operator reports:

> "Pump 2 baar-baar trip ho raha hai, vibration bahut high hai."

The system validates the equipment identity, prepares a maintenance proposal and obtains human authorization before creating a simulated spare-part reservation.

The operator subsequently clarifies:

> "Pump 2 nahi, Pump 3 hai."

Instead of simply updating the conversation, JalRakshak Resolve:

1. Validates the corrected asset identity.
2. Updates the incident version.
3. Identifies affected operational commitments.
4. Invalidates incompatible previous approvals.
5. Compensates the incorrect local reservation.
6. Verifies the resulting operational state.
7. Prepares a corrected maintenance proposal.
8. Requires fresh authorization.
9. Preserves the complete decision history.

```mermaid
flowchart TD
    A[Field Incident Report] --> B[Asset Validation]
    B --> C[Maintenance Proposal]
    C --> D[Human Approval]
    D --> E[Authorized Reservation]
    E --> F{Information Corrected?}
    F -->|No| G[Continue Maintenance]
    F -->|Yes| H[Identify Affected Commitments]
    H --> I[Invalidate Stale Approval]
    I --> J[Reconcile and Compensate]
    J --> K[Verify Operational Outcome]
    K --> L[Prepare Revised Proposal]
    L --> M[Fresh Authorization]
    M --> N[Replacement Action]
    N --> O[Operational Audit History]
    G --> O
```

The integrated prototype demonstrates this workflow using simulated equipment and local inventory transactions.

---

## Product Capabilities

| Module | Capabilities |
|---|---|
| Incident Management | Structured reporting, asset identification, incident versioning and correction |
| Operational Workflows | Maintenance proposals, human approvals, reservations and local compensation |
| Corrective Maintenance | Work orders, technician coordination, repair evidence and verification |
| Preventive Maintenance | Recurring schedules, assignments, visits and handovers |
| Knowledge Intelligence | Document ingestion, local retrieval, source-linked evidence and diagnostic assistance |
| Specialist Intelligence | Local specialist analysis and optional Gemini-powered reasoning |
| Conversational AI | Experimental Gemini Live bidirectional audio integration |
| Field Operations | Responsive interface, multilingual text interpretation, QR tools and local drafts |
| Asset Monitoring | Sensor records, descriptive trends and heuristic anomaly indicators |
| Governance | Role-based permissions, secure authentication, CSRF protection and audit history |

---

## Multi-Agent Intelligence

JalRakshak Resolve follows a specialist-oriented intelligence architecture in which distinct reasoning responsibilities are assigned to dedicated components.

| Agent | Responsibility |
|---|---|
| Voice Orchestrator | Conversational context, intent interpretation and specialist coordination |
| Diagnosis Agent | Equipment symptoms, possible causes and diagnostic uncertainty |
| Evidence Agent | Technical manuals, maintenance records, retrieval and source validation |
| Planning Agent | Maintenance recommendations, spare compatibility and operational dependencies |
| Recovery Agent | Correction analysis, affected commitments, compensation and re-planning |

### Target Agentic Architecture

```mermaid
flowchart TD
    U[Field Operator] --> V[Gemini Live]
    V --> O[Voice Orchestrator]

    O --> D[Diagnosis Agent]
    O --> E[Evidence Agent]
    O --> P[Planning Agent]
    O --> R[Recovery Agent]

    K[Technical Knowledge] --> E
    A[Asset and Sensor Data] --> D

    D --> S[Structured Decision Synthesis]
    E --> S
    P --> S
    R --> S

    S --> H[Human Authorization]
    H --> W[Decision-Integrity Engine]

    W --> I[Inventory]
    W --> M[Maintenance Operations]
    W --> T[Audit and Recovery History]

    T --> O
```

The repository contains four separately callable Gemini specialist implementations and deterministic local specialist analysis.

Full orchestration, dynamic delegation, shared agent context, disagreement resolution and comparative evaluation remain part of the advanced integration scope.

The architecture intentionally prevents AI-generated recommendations from directly committing operational changes.

---

## Decision-Integrity Engine

Operational execution is governed by deterministic services rather than unrestricted model-generated instructions.

| Safety Mechanism | Purpose |
|---|---|
| Asset Validation | Prevent actions targeting invalid equipment |
| Human Authorization | Prevent unauthorized operational commitments |
| Incident Versioning | Track changes in operational context |
| Atomic Version Guards | Reject stale state-changing operations |
| Idempotency | Prevent duplicate commitments |
| Approval Binding | Associate authorization with a specific decision |
| Reconciliation | Determine uncertain operational outcomes |
| Compensation | Reverse affected commitments safely |
| Durable Audit | Preserve traceable decisions and outcomes |

### Operational Outcome States

| State | Meaning |
|---|---|
| CANCELLED | Operation safely cancelled |
| UNCONFIRMED | External outcome remains uncertain |
| COMMITTED | Operation successfully committed |
| COMPENSATED | Previous commitment reversed and verified |
| ESCALATED | Unresolved outcome requires intervention |

A timeout is not proof of failure.

A model response is not proof of execution.

Compensation requires verification rather than conversational confirmation.

The original v3.1 reference engine is preserved separately for advanced external-service reconciliation, concurrency and fault-recovery testing. Full integration of that engine into the main runtime remains an explicit acceptance requirement.

---

## Google Gemini Integration

Google Gemini provides the intended conversational and specialist reasoning capabilities.

| Technology | Application |
|---|---|
| Gemini Reasoning | Structured diagnosis and maintenance recommendations |
| Gemini Live API | Native audio interaction and conversational corrections |
| Google Gen AI SDK | Backend model communication |
| Gemini Specialists | Diagnosis, evidence, planning and recovery analysis |
| Google Cloud / Vertex AI | Cloud authentication and model access |
| Google ADK | Advanced agent orchestration roadmap |
| Embedding Models | Semantic retrieval roadmap |

The backend supports optional Google Cloud authentication and Gemini Developer API configuration.

Live cloud connectivity, actual voice performance and complete agent orchestration require account-level validation.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python 3.12, FastAPI |
| Database | SQLite |
| Authentication | Argon2, server-managed sessions |
| AI | Google Gen AI SDK, Gemini |
| Conversational Intelligence | Gemini Live API |
| Knowledge Processing | PDF extraction and local retrieval |
| Testing | pytest, HTTP fault simulation, regression testing |
| Version Control | Git, GitHub |

---

## Repository Structure

```text
JalRakshak-Resolve/
│
├── backend/
│   ├── app/
│   │   ├── agents.py
│   │   ├── auth.py
│   │   ├── config.py
│   │   ├── db.py
│   │   ├── intake.py
│   │   ├── intelligence.py
│   │   ├── main.py
│   │   ├── maintenance.py
│   │   ├── multiagent.py
│   │   ├── voice.py
│   │   └── workflow.py
│   ├── scripts/
│   ├── tests/
│   ├── .env.example
│   ├── requirements.txt
│   ├── requirements-gemini.txt
│   └── requirements-validation.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── lib/
│   │   ├── App.jsx
│   │   ├── Root.jsx
│   │   ├── identity.css
│   │   └── styles.css
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── docs/
│
├── validation/
│   └── v3_1_original/
│
├── .gitignore
├── LICENSE
└── README.md
```

The repository separates the integrated operational application from the original safety-reference implementation.

---

## Getting Started

### Prerequisites

- Python 3.12
- Compatible Node.js 22 LTS or newer supported LTS
- npm
- Git
- Chrome or Microsoft Edge

The following instructions use Windows Command Prompt.

Google credentials are not required to run the deterministic local workflows.

### 1. Clone the Repository

```bash
git clone https://github.com/shrinivashunnur08/JalRakshak-Resolve.git
cd JalRakshak-Resolve
```

### 2. Configure the Backend

```cmd
cd backend

py -3.12 -m venv .venv

.venv\Scripts\python.exe -m pip install --upgrade pip

.venv\Scripts\python.exe -m pip install -r requirements.txt

.venv\Scripts\python.exe -m pip install -r requirements-validation.txt

.venv\Scripts\python.exe -m pip check
```

### 3. Initialize the Database

From the backend directory:

```cmd
.venv\Scripts\python.exe scripts\check_schema.py
```

The database is initialized locally with fictional equipment and operational data.

### 4. Create Application Accounts

```cmd
.venv\Scripts\python.exe scripts\create_user.py --username admin01 --role admin

.venv\Scripts\python.exe scripts\create_user.py --username supervisor01 --role supervisor

.venv\Scripts\python.exe scripts\create_user.py --username operator01 --role operator

.venv\Scripts\python.exe scripts\create_user.py --username technician01 --role technician
```

Provide a private password when prompted. Passwords must contain at least 12 characters.

### 5. Start the Backend

From the backend directory:

```cmd
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Keep this terminal running.

### 6. Configure and Start the Frontend

Open a second terminal from the repository root:

```cmd
cd frontend
npm ci
npm run dev
```

### Application Access

| Service | Address |
|---|---|
| Web Application | http://127.0.0.1:5173 |
| Backend | http://127.0.0.1:8000 |
| API Documentation | http://127.0.0.1:8000/docs |
| Health Check | http://127.0.0.1:8000/api/health |

Sign in using one of the accounts created during setup.

---

## AI Configuration

Gemini integration is optional for local deterministic workflows.

### Install AI Dependencies

From the backend directory:

```cmd
.venv\Scripts\python.exe -m pip install -r requirements-gemini.txt
```

### Environment Configuration

Create an environment file if one does not already exist:

```cmd
if not exist .env copy .env.example .env
notepad .env
```

### Google Cloud Authentication

Configure a dedicated Google Cloud project with appropriate permissions and billing arrangements.

```cmd
gcloud init

gcloud config set project YOUR_PROJECT_ID

gcloud auth application-default login

gcloud services enable aiplatform.googleapis.com
```

Configure the backend environment:

```env
JR_GEMINI_PROVIDER=vertex
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=your-supported-region
GEMINI_MODEL=your-supported-text-model
GEMINI_LIVE_MODEL=your-supported-live-model
JR_COOKIE_SECURE=false
```

The cookie configuration above is intended only for local HTTP development.

### Alternative Gemini Developer API

Where supported, the application can also use Gemini Developer API credentials.

```env
JR_GEMINI_PROVIDER=developer
GEMINI_API_KEY=your-private-api-key
GEMINI_MODEL=your-supported-text-model
GEMINI_LIVE_MODEL=your-supported-live-model
```

Model identifiers must be selected according to current Google documentation and verified account availability.

Google Cloud promotional credits should not be assumed to cover separately billed Developer API usage.

### Verify Connectivity

```cmd
.venv\Scripts\python.exe scripts\verify_gemini.py
```

After successful verification, restart the backend and independently test the Gemini Live interface.

Never commit API keys, credentials, promotional coupons or private environment files.

See [Google Cloud Configuration](docs/GOOGLE_CLOUD_CREDITS.md) for additional guidance.

---

## Demonstration Workflow

The flagship demonstration illustrates correction-aware operational recovery.

| Stage | Action |
|---|---|
| Understand | Report repeated tripping and high vibration in Pump P-02 |
| Validate | Confirm the equipment using registered asset information |
| Coordinate | Prepare a compatible spare-part proposal |
| Authorize | Obtain supervisor approval |
| Commit | Create the simulated inventory reservation |
| Correct | Change the affected equipment to Pump P-03 |
| Recover | Compensate the incorrect reservation and invalidate stale approval |
| Re-plan | Prepare a replacement proposal |
| Verify | Review authorization requirements and operational audit history |

---

## Testing and Engineering Assurance

### Integrated Backend Tests

From the repository root:

```cmd
cd backend
.venv\Scripts\python.exe -m pytest tests -q
.venv\Scripts\python.exe scripts\check_schema.py
```

### Original Safety Reference Tests

From the repository root:

```cmd
cd validation\v3_1_original
..\..\backend\.venv\Scripts\python.exe -m pytest tests -q
```

### Frontend Production Build

From the repository root:

```cmd
cd frontend
npm run build
```

### Recorded Verification

| Component | Recorded Status |
|---|---|
| Integrated Backend | 51 automated tests passed |
| SQLite Schema | Integrity checks passed |
| Original v3.1 Reference | 82 passed, 1 skipped in original build environment |
| JavaScript / JSX | Syntax checks passed |
| Manual Acceptance | 43 documented scenarios |
| Frontend Production Build | Final acceptance confirmation required |
| Gemini Text and Live Audio | Live validation pending |
| Integrated External Recovery | Full reference parity pending |

The integrated application and original safety-reference suite are independently tested components.

Reference test results must not be interpreted as proof of complete runtime integration.

### Reliability Coverage

- Version-bound authorization.
- Duplicate-operation prevention.
- Correction after reservation.
- Local compensation.
- Unknown-operation handling.
- Stale approval rejection.
- External response-loss scenarios in the reference engine.
- Concurrency and reconciliation testing.
- Authentication and permission enforcement.
- Independent maintenance verification.

---

## Evaluation Framework

The project prioritizes measurable engineering outcomes over demonstration-only claims.

| Metric | Objective |
|---|---|
| Asset Identification | Correct equipment recognition |
| Voice Latency | Responsive spoken interaction |
| Multilingual Accuracy | English and Indic-language understanding |
| Noise Robustness | Recognition under controlled background noise |
| Recovery Reliability | Correct compensation and reconciliation |
| Authorization Integrity | Rejection of stale or unauthorized actions |
| Citation Accuracy | Evidence-grounded reasoning |
| Agent Effectiveness | Single-agent versus specialist comparison |
| Operational Cost | Practical workflow economics |

Performance targets are distinguished from actual measured results.

---

## Business and Operational Impact

### Intended Users

- Rural pump-house operators.
- Maintenance technicians.
- Field supervisors.
- Water-supply operations teams.
- Infrastructure maintenance contractors.

### Potential Customers

- Water-supply O&M contractors.
- Water utility organizations.
- Municipal maintenance departments.
- Distributed infrastructure service providers.

### Value Proposition

JalRakshak Resolve aims to improve:

- Maintenance coordination.
- Multilingual operational accessibility.
- Decision and approval integrity.
- Technical knowledge accessibility.
- Recovery from incorrect operational information.
- Maintenance traceability.
- Accountability across operational workflows.

Commercial impact, cost savings and field-level improvements require pilot validation and measurable operational evidence.

---

## Product Design

The platform follows the **Field Dossier** design language.

The interface emphasizes mineral-green navigation, warm stone workspaces, restrained copper accents, professional typography and structured operational information.

The design prioritizes:

- Clear incident documentation.
- Controlled decision surfaces.
- Relevant maintenance information.
- Meaningful operational history.
- Responsive field workflows.
- Minimal visual distraction.

Technical intelligence supports the workflow rather than dominating the interface.

---

## Development Roadmap

| Milestone | Development Scope |
|---|---|
| v3.1 | Decision integrity, authorization and transaction recovery |
| v3.2 | Gemini Live, evidence-grounded reasoning and controlled AI tools |
| v4.0 | Corrective and preventive maintenance operations |
| v4.5 | Mobile workflows, multilingual interaction, QR and offline capabilities |
| v5.0 | Multi-site enterprise operations and external integrations |
| v6.0 | Multi-agent orchestration, semantic retrieval and predictive intelligence |

The cumulative roadmap consists of 15 engineering chunks.

See the implementation acceptance matrix for the distinction between implemented, partially implemented and pending capabilities.

---

## Responsible AI and Safety

JalRakshak Resolve is designed around human-controlled AI assistance.

- AI recommendations require deterministic validation.
- Sensitive operational commitments require authorization.
- Corrected information invalidates incompatible approvals.
- Uncertain operational outcomes require reconciliation.
- Compensation requires verification.
- Evidence and uncertainty must remain visible.
- Credentials and private operational information must remain protected.

The prototype does not directly control physical pumps.

All bundled operational data is simulated. The application is not certified for autonomous operation of critical infrastructure.

---

## Documentation

| Document | Description |
|---|---|
| [API Reference](docs/API_REFERENCE.md) | Backend interfaces |
| [Architecture and Safety](docs/SAFETY_AND_ARCHITECTURE.md) | Decision-integrity architecture |
| [Acceptance Matrix](docs/FINAL_ACCEPTANCE_MATRIX.md) | Implementation and verification status |
| [Development Roadmap](docs/LOCKED_ROADMAP_V31_TO_V60_15_CHUNKS.md) | Cumulative engineering scope |
| [Reconciliation and Parity](docs/RECONCILIATION_AND_PARITY.md) | Safety-engine integration requirements |
| [Testing Guide](docs/COMPLETE_WINDOWS_TEST_MATRIX.md) | Manual and automated acceptance tests |
| [Google Cloud Guide](docs/GOOGLE_CLOUD_CREDITS.md) | AI configuration and authentication |
| [Demonstration and Evaluation](docs/JURY_DEMO_AND_MEASUREMENT.md) | Prototype evaluation methodology |
| [Original Safety Reference](validation/v3_1_original/) | Independent v3.1 implementation |

---

## License

Distributed under the [MIT License](LICENSE).

Third-party dependencies and external technical documents remain subject to their respective licenses.

---

## Developer

**Shrinivas Santosh Hunnur**

Team The Hallucinators  
Build with Google Gemini Hackathon

[GitHub Profile](https://github.com/shrinivashunnur08)

---

### JalRakshak Resolve

**Understand the incident. Coordinate the response. Recover when decisions change.**
