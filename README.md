
# JalRakshak Resolve

### Understand. Coordinate. Recover.

**Voice-first agentic maintenance and decision-integrity platform for rural water infrastructure.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?style=flat-square&logo=react&logoColor=black)
![Google Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?style=flat-square&logo=google&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/Integrated_Tests-51_Passed-2E7D32?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-23483D?style=flat-square)

---

## Overview

JalRakshak Resolve is a voice-first maintenance and decision-integrity platform designed to assist field operators, supervisors and maintenance teams responsible for distributed water infrastructure.

The platform brings together multilingual interaction, evidence-grounded reasoning, specialist AI intelligence, human-authorized workflows and deterministic operational recovery.

Its central innovation is not simply understanding what an operator says, but maintaining the integrity of operational decisions when the underlying information changes.

> What happens when an AI agent has already acted on information that is subsequently corrected?

JalRakshak Resolve addresses this challenge through version-aware approvals, dependency analysis, transaction reconciliation, verified compensation and controlled re-planning.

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
| Development Stage | Shortlisted — Prototype Development |

---

## The Problem

Field maintenance teams often operate in environments where equipment failures, language barriers, fragmented information and operational uncertainty make incident response difficult.

A typical pump failure may require an operator to:

- Identify the affected equipment.
- Communicate symptoms in a preferred local language.
- Interpret technical maintenance documentation.
- Review equipment history.
- Identify compatible spare parts.
- Check inventory availability.
- Obtain supervisor approval.
- Coordinate maintenance work.
- Verify the final outcome.

Conventional automation can simplify individual steps, but a correction arriving after an operational commitment creates a more difficult problem.

An incorrect equipment identifier, interrupted request or lost external response can result in duplicate reservations, stale approvals and inconsistent operational records.

JalRakshak Resolve is designed to address these decision-integrity failures.

---

## Core Innovation: Correction as a Transaction

Consider the following scenario.

A field operator reports:

> "Pump 2 baar-baar trip ho raha hai, vibration bahut high hai."

The system interprets the report, validates the equipment, prepares a maintenance proposal and obtains human authorization before creating a simulated spare-part reservation.

The operator subsequently corrects the report:

> "Pump 2 nahi, Pump 3 hai."

Rather than merely updating the conversation, the workflow must account for actions that have already occurred.

The correction-aware workflow:

1. Validates the corrected equipment identity.
2. Updates the incident version.
3. Identifies affected operational commitments.
4. Invalidates incompatible previous approvals.
5. Releases the incorrect local reservation.
6. Verifies the compensation outcome.
7. Prepares a replacement proposal.
8. Requires fresh human authorization.
9. Preserves the complete decision history.

This transforms conversational correction into a controlled operational recovery process.

```mermaid
flowchart TD
    A[Field Incident Report] --> B[Asset Identity Validation]
    B --> C[Maintenance Proposal]
    C --> D[Human Authorization]
    D --> E[Spare Reservation]
    E --> F{Information Corrected?}
    F -->|No| G[Continue Maintenance]
    F -->|Yes| H[Identify Affected Commitments]
    H --> I[Invalidate Stale Approval]
    I --> J[Reconcile and Compensate]
    J --> K[Verify Outcome]
    K --> L[Prepare Revised Proposal]
    L --> M[Fresh Human Authorization]
    M --> N[Authorized Replacement Action]
    N --> O[Durable Audit History]
    G --> O
```

The integrated prototype demonstrates this behavior using a local simulated inventory system.

---

## Product Capabilities

### Incident and Asset Management

- Structured incident reporting.
- Equipment registry and asset identification.
- Incident version tracking.
- Symptom and maintenance history.
- Site and equipment context.
- Version-aware correction workflows.
- Traceable incident decisions.

### Agentic Maintenance Workflows

- Structured maintenance proposals.
- Compatible spare-part recommendations.
- Human-authorized inventory reservations.
- Version-bound approval management.
- Idempotent operations.
- Local reservation compensation.
- Uncertain-operation simulation and reconciliation.
- Fresh authorization after corrections.

### Corrective and Preventive Maintenance

- Corrective work-order management.
- Recurring preventive maintenance schedules.
- Maintenance visit generation.
- Technician assignment.
- Shift handover records.
- Repair evidence submission.
- Independent supervisor verification.

### Evidence and Knowledge Intelligence

- Technical document ingestion.
- Local PDF text extraction.
- Source-linked maintenance evidence.
- Rule-based diagnostic assistance.
- Historical operational context.
- Structured specialist analysis.
- Explicit uncertainty and evidence limitations.

### Field Operations

- Responsive Field Dossier interface.
- English, Hindi, Hinglish and Marathi text interpretation safeguards.
- QR-assisted field tools.
- Local field draft capability.
- Equipment monitoring.
- Descriptive sensor trends and heuristic anomaly indicators.

### Identity and Governance

- Role-based access control.
- Administrator, supervisor, operator and technician roles.
- Argon2 password hashing.
- Server-managed authentication sessions.
- CSRF protection.
- Authorization checks.
- Auditable operational history.

---

## Multi-Agent Intelligence

JalRakshak Resolve is designed around a voice orchestration layer and four domain-specific AI specialists.

Instead of assigning every responsibility to a single general-purpose model, the architecture separates diagnosis, evidence, planning and recovery analysis.

| Agent | Responsibility |
|---|---|
| Voice Orchestrator | Conversational context, intent interpretation and specialist coordination |
| Diagnosis Agent | Symptom interpretation, potential causes and uncertainty |
| Evidence Agent | Technical documentation, source retrieval and citation validation |
| Planning Agent | Maintenance recommendations, compatible parts and operational constraints |
| Recovery Agent | Correction analysis, affected dependencies and compensation proposals |

The current repository contains four separately callable Gemini specialist implementations, alongside local deterministic specialist analysis.

Full agent delegation, shared orchestration, disagreement resolution and Google ADK integration are part of the advanced development roadmap.

### Agentic System Architecture

```mermaid
flowchart TD
    OP[Field Operator] --> VOICE[Gemini Live Voice Layer]
    VOICE --> ORCH[Target Voice Orchestrator]

    ORCH --> DIAG[Diagnosis Agent]
    ORCH --> EVID[Evidence Agent]
    ORCH --> PLAN[Planning Agent]
    ORCH --> REC[Recovery Agent]

    KNOW[Technical Manuals and History] --> EVID
    ASSET[Asset Registry and Readings] --> DIAG

    DIAG --> SYN[Structured Decision Synthesis]
    EVID --> SYN
    PLAN --> SYN
    REC --> SYN

    SYN --> HUMAN[Human Authorization]
    HUMAN --> SAFE[Deterministic Decision-Integrity Engine]

    SAFE --> INV[Inventory Operations]
    SAFE --> WO[Maintenance Work Orders]
    SAFE --> AUDIT[Operational Audit History]

    AUDIT --> ORCH
```

*The diagram represents the target integrated architecture. Individual specialist calls and the experimental Gemini Live bridge are present in the repository; complete orchestration and live validation remain acceptance requirements.*

---

## Decision-Integrity Engine

The AI intelligence layer is intentionally separated from operational execution.

Model-generated responses are treated as proposals rather than authoritative execution instructions.

### Core Safety Principles

| Mechanism | Purpose |
|---|---|
| Asset validation | Prevent decisions based on invalid equipment identifiers |
| Human authorization | Prevent unauthorized operational commitments |
| Incident versioning | Track changes to the underlying operational context |
| Atomic version guards | Reject stale state-changing operations |
| Idempotency | Prevent duplicate commitments during retries |
| Approval binding | Associate authorization with a specific decision context |
| Reconciliation | Determine the actual outcome of uncertain operations |
| Compensation | Safely reverse affected commitments |
| Auditability | Preserve the history of decisions and outcomes |

### Operation Outcome Semantics

The original safety architecture defines the following operational outcomes:

| State | Meaning |
|---|---|
| CANCELLED | Operation safely cancelled |
| UNCONFIRMED | Actual external outcome remains uncertain |
| COMMITTED | Operation successfully committed |
| COMPENSATED | Previously committed operation reversed and verified |
| ESCALATED | Unresolved operation requires intervention |

An uncertain response must never be interpreted as proof of failure.

A model assertion must never be interpreted as proof of successful execution or compensation.

### External-Service Recovery

The repository preserves the original v3.1 safety engine and its independent regression suite.

That reference implementation covers advanced scenarios involving delayed responses, duplicate requests, corrections during execution and external reconciliation.

The integrated application currently implements local reservation recovery and simulated uncertain-operation handling. Complete external-service parity with the original reference engine remains an explicit engineering requirement.

---

## Google Gemini Integration

Google Gemini provides the intended intelligence and conversational capabilities of JalRakshak Resolve.

| Component | Application |
|---|---|
| Gemini reasoning models | Structured diagnostic and maintenance intelligence |
| Gemini Live API | Real-time audio interaction and conversational corrections |
| Google Gen AI SDK | Backend communication with Gemini services |
| Gemini specialists | Diagnosis, evidence, planning and recovery analysis |
| Google Cloud Vertex AI | Preferred cloud authentication and model-access route |
| Google ADK | Planned advanced specialist orchestration |
| Embedding models | Planned semantic knowledge retrieval |

The repository supports optional Gemini configuration through Google Cloud authentication or a supported Gemini Developer API key.

Live model availability, cloud authorization, native-audio performance and complete agent orchestration must be validated before being represented as operational capabilities.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python 3.12, FastAPI |
| Database | SQLite |
| Authentication | Argon2, server-managed sessions |
| AI Integration | Google Gen AI SDK |
| Conversational AI | Gemini Live API |
| Knowledge Processing | PDF extraction, local retrieval, source attribution |
| Testing | pytest, FastAPI TestClient, HTTP fault simulation |
| Development | Windows CMD, Git, modular services |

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
│   └── requirements.txt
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
│   └── package.json
│
├── validation/
│   └── v3_1_original/
│       ├── server/
│       ├── tests/
│       ├── scripts/
│       └── docs/
│
├── docs/
├── setup-windows.cmd
├── run-backend.cmd
├── run-frontend.cmd
├── test-all-windows.cmd
├── START_HERE_NEW_DRIVE.md
├── LICENSE
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.12
- Compatible Node.js LTS release
- npm
- Git
- Windows Command Prompt
- Chrome or Microsoft Edge

Google Cloud credentials are optional for the local deterministic workflow.

### 1. Clone the Repository

```bash
git clone https://github.com/shrinivashunnur08/JalRakshak-Resolve.git

cd JalRakshak-Resolve
```

### 2. Install Dependencies

From Windows CMD:

```cmd
setup-windows.cmd
```

The setup script prepares the backend virtual environment and installs the frontend and backend dependencies.

### 3. Initialize the Database

```cmd
cd backend

.venv\Scripts\python.exe scripts\check_schema.py
```

### 4. Create Application Accounts

```cmd
.venv\Scripts\python.exe scripts\create_user.py --username admin01 --role admin

.venv\Scripts\python.exe scripts\create_user.py --username supervisor01 --role supervisor

.venv\Scripts\python.exe scripts\create_user.py --username operator01 --role operator

.venv\Scripts\python.exe scripts\create_user.py --username technician01 --role technician
```

Set a private password when prompted.

### 5. Start the Backend

From the repository root, open a CMD window:

```cmd
run-backend.cmd
```

### 6. Start the Frontend

Open another CMD window from the repository root:

```cmd
run-frontend.cmd
```

### Local Application

| Service | URL |
|---|---|
| Application | http://127.0.0.1:5173 |
| Backend API | http://127.0.0.1:8000 |
| API Documentation | http://127.0.0.1:8000/docs |
| Health Check | http://127.0.0.1:8000/api/health |

Detailed installation instructions are available in [START_HERE_NEW_DRIVE.md](START_HERE_NEW_DRIVE.md).

---

## Configuring Google Gemini

The application supports optional Gemini integration without requiring changes to the frontend source code.

Install the Google AI dependencies:

```cmd
cd backend

.venv\Scripts\python.exe -m pip install -r requirements-gemini.txt
```

Create a local environment file if one does not already exist:

```cmd
copy .env.example .env
```

### Google Cloud Configuration

Configure the environment using a supported Google Cloud project, region and available Gemini models.

```env
JR_GEMINI_PROVIDER=vertex
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=your-supported-region
GEMINI_MODEL=your-supported-text-model
GEMINI_LIVE_MODEL=your-supported-live-model
```

Authenticate locally using Google Cloud Application Default Credentials.

```cmd
gcloud init

gcloud config set project YOUR_PROJECT_ID

gcloud auth application-default login

gcloud services enable aiplatform.googleapis.com
```

### Connectivity Verification

```cmd
.venv\Scripts\python.exe scripts\verify_gemini.py
```

After successful text-model verification, restart the backend and validate the Gemini Live audio interface separately.

Refer to the [Google Cloud Configuration Guide](docs/GOOGLE_CLOUD_CREDITS.md) for authentication, billing safeguards and credit eligibility.

Model identifiers must be selected according to current Google documentation and verified account availability.

Never commit `.env` files, API keys, application credentials or promotional codes.

---

## Demonstration Workflow

The recommended prototype demonstration focuses on correction-aware operational recovery.

| Stage | Demonstration |
|---|---|
| 01 — Understand | Report repeated tripping and high vibration in Pump P-02 |
| 02 — Validate | Confirm equipment identity using the asset registry |
| 03 — Coordinate | Generate a compatible spare reservation proposal |
| 04 — Authorize | Obtain supervisor approval |
| 05 — Commit | Create the simulated inventory reservation |
| 06 — Correct | Change the affected equipment to Pump P-03 |
| 07 — Recover | Compensate the incorrect reservation and invalidate stale approval |
| 08 — Re-plan | Prepare a new equipment-specific proposal |
| 09 — Verify | Inspect operational outcomes and the complete audit history |

This workflow illustrates the distinction between conversational intelligence and reliable operational execution.

---

## Testing and Engineering Assurance

Run the complete verification suite from the repository root:

```cmd
test-all-windows.cmd
```

### Recorded Development Verification

| Verification Layer | Recorded Result |
|---|---|
| Integrated backend regression | 51 tests passed |
| SQLite schema and integrity | Passed |
| Original v3.1 reference suite | 82 passed, 1 skipped in the original build environment |
| JavaScript and JSX parsing | Passed |
| Manual acceptance scenarios | 43 documented scenarios |
| Full frontend production build | Requires recorded acceptance confirmation |
| Gemini text and Live audio | Live verification pending |
| Integrated external-service parity | Incomplete |

The integrated application and original v3.1 reference are separate test suites.

The Windows dependency configuration must remain compatible with the original HTTP fault-recovery tests. Refer to the installed requirements and verify the complete regression output before accepting a release.

### Reliability Scenarios

The test strategy covers:

- Duplicate operations.
- Stale incident versions.
- Unauthorized approval attempts.
- Correction after reservation.
- Unknown operational outcomes.
- Reconciliation.
- Delayed external responses in the reference engine.
- Compensation.
- Maintenance evidence verification.
- Authentication and authorization.
- Workflow consistency.

For detailed procedures, refer to the [Complete Acceptance Test Matrix](docs/COMPLETE_WINDOWS_TEST_MATRIX.md).

---

## Evaluation Framework

The evaluation strategy is designed to measure actual operational and AI behavior rather than rely on demonstration-only claims.

| Metric | Evaluation Objective |
|---|---|
| Asset identification accuracy | Correct equipment recognition |
| Voice response latency | Conversational responsiveness |
| Multilingual interpretation | English and Indic-language performance |
| Noise robustness | Recognition under controlled background noise |
| Recovery success | Correct reconciliation and compensation |
| Stale approval rejection | Authorization integrity |
| Duplicate commitments | Idempotency and concurrency protection |
| Citation accuracy | Evidence-grounded reasoning |
| Agent effectiveness | Single-agent versus specialist evaluation |
| Cost per workflow | Practical operating economics |

Measured results are recorded separately from proposed targets.

No production accuracy, field performance or commercial savings are claimed without supporting evidence.

---

## Business and Operational Impact

### Target Users

- Pump-house operators.
- Maintenance technicians.
- Field supervisors.
- Water-supply operations teams.
- Infrastructure maintenance contractors.

### Potential Customers

- Water utility organizations.
- Rural water-supply O&M contractors.
- Municipal maintenance departments.
- Distributed infrastructure service providers.
- Institutional water-management teams.

### Value Proposition

JalRakshak Resolve is designed to:

- Reduce avoidable maintenance coordination errors.
- Improve multilingual accessibility.
- Prevent duplicate or incorrect operational commitments.
- Reduce rework caused by corrected information.
- Improve access to technical maintenance knowledge.
- Strengthen accountability and operational traceability.
- Support more structured maintenance decisions.

These benefits represent value hypotheses requiring field validation.

Commercial adoption would require pilot studies, operator feedback, measurable workflow comparisons and verified deployment economics.

---

## Product Design

The application follows the **Field Dossier** design language.

Its interface emphasizes:

- Mineral-green operational navigation.
- Warm stone workspace surfaces.
- Restrained copper accents.
- Clear information hierarchy.
- Professional incident documentation.
- Controlled decision and approval surfaces.
- Meaningful operational history.
- Responsive field workflows.

Technical complexity is presented through relevant operational context rather than unnecessary dashboards or decorative AI elements.

---

## Development Roadmap

The product follows a cumulative engineering roadmap.

| Milestone | Scope |
|---|---|
| v3.1 — Decision Integrity | Transaction safety, authorization, reconciliation and compensation |
| v3.2 — Intelligent Core | Gemini Live, evidence-grounded reasoning and controlled AI tools |
| v4.0 — Maintenance Operations | Corrective maintenance, preventive schedules and verification |
| v4.5 — Field Operations | Mobile workflows, multilingual interaction, QR and offline capability |
| v5.0 — Enterprise Operations | Organizations, site isolation and external integrations |
| v6.0 — Advanced Intelligence | Multi-agent orchestration, semantic RAG, predictive intelligence and validation |

The complete roadmap consists of 15 ordered engineering chunks.

See the [Locked Development Roadmap](docs/LOCKED_ROADMAP_V31_TO_V60_15_CHUNKS.md) and [Implementation Acceptance Matrix](docs/FINAL_ACCEPTANCE_MATRIX.md) for detailed development status.

Roadmap inclusion does not imply completed implementation.

---

## Responsible AI and Operational Safety

JalRakshak Resolve is built around controlled AI assistance.

- AI-generated recommendations require deterministic validation.
- Operational commitments require appropriate human authorization.
- Corrections invalidate incompatible approvals.
- Unknown outcomes require reconciliation.
- Compensation requires verification.
- Source attribution and uncertainty must remain visible.
- Sensitive credentials must remain outside source control.
- Simulated records must be distinguished from real operational data.

The prototype does not directly control physical pumps.

All bundled equipment, inventory and operational data are fictional and intended for controlled development and demonstration.

The application is not certified for autonomous operation of critical water infrastructure.

---

## Documentation

| Document | Description |
|---|---|
| [Getting Started](START_HERE_NEW_DRIVE.md) | Fresh installation and local setup |
| [API Reference](docs/API_REFERENCE.md) | Backend interfaces |
| [Architecture and Safety](docs/SAFETY_AND_ARCHITECTURE.md) | Decision-integrity architecture |
| [Development Roadmap](docs/LOCKED_ROADMAP_V31_TO_V60_15_CHUNKS.md) | Complete cumulative scope |
| [Acceptance Matrix](docs/FINAL_ACCEPTANCE_MATRIX.md) | Implemented, partial and pending capabilities |
| [Reconciliation and Parity](docs/RECONCILIATION_AND_PARITY.md) | Reference engine integration requirements |
| [Testing Guide](docs/COMPLETE_WINDOWS_TEST_MATRIX.md) | Automated and manual acceptance tests |
| [Google Cloud Guide](docs/GOOGLE_CLOUD_CREDITS.md) | Gemini configuration and cloud authentication |
| [Demonstration and Evaluation](docs/JURY_DEMO_AND_MEASUREMENT.md) | Prototype demonstration and measurement methodology |
| [Measurement Log](docs/MEASUREMENT_LOG.csv) | Evaluation data recording template |

---

## License

This repository is distributed under the [MIT License](LICENSE).

Third-party dependencies and external technical documentation remain subject to their respective licenses.

---

## Developer

**Shrinivas Santosh Hunnur**

Solo Developer · Team The Hallucinators

Build with Google Gemini Hackathon

[GitHub](https://github.com/shrinivashunnur08)

---

### JalRakshak Resolve

**Understand the incident. Coordinate the response. Recover when decisions change.**

Building AI-assisted operational systems where intelligence is supported by evidence, execution is controlled by authorization, and outcomes are accountable.
