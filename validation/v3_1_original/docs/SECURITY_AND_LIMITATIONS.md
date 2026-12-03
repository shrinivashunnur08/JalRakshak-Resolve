> **Historical v1 reference document.** Some statuses, architecture claims and commands below predate v2.0. For current verified behavior and Windows instructions, use `../README.md`, `SETUP_WINDOWS_V2.md`, and `TEST_CASES_EXPECTED_RESULTS.md`.

# Safety, privacy and production limitations

**Do not connect this package to real pump controllers, live water-system SCADA, or a production inventory without a comprehensive security review.** It is a hackathon/local simulation.

1. **No authentication:** The role selector is simulated; any local user can choose operator/supervisor. A production system needs SSO/IAM, verified identities, role-scoped policies, signed approvals, session authorization and revocation.
2. **No equipment actuation:** No API can open a valve, start or stop pumps, bypass a control, or autonomously instruct an untrained person to perform hazardous repairs.
3. **No production database guarantees:** App SQLite and inventory SQLite run on a single machine. While tested for local concurrency, it does not provide enterprise high availability, distributed transactions or multi-region durability.
4. **Cloud Run container is experimental:** SQLite on an ephemeral container filesystem is not durable between restarts, scale-out instances or redeploys. Production migration requires managed storage such as Cloud SQL and appropriate inventory authority integrations.
5. **No exposed API key:** Server-side `.env` only. Do not commit `.env`, copy keys into screenshots or paste keys in web forms. Keys may incur charges.
6. **No guaranteed live model behavior:** Native voice relay uses Google's Python SDK and documented patterns but was not tested against a billed account. Live model IDs, preview features and prices can change.
7. **Hinglish scope:** The model has multilingual capabilities; this package does not establish accuracy on regional dialects or plant noise. Noise variants are synthetic unless recorded onsite with consent.
8. **No unverified source claims:** Seeded docs are fictional, with source IDs for demo grounding. They must not be presented as real operating manuals or historical work orders.
9. **Human safety:** A model can recommend a diagnostic inspection; only trained authorized personnel decide physical operations or dispatch.
10. **Audit integrity:** Local hash chain detects some tampering but is not cryptographically externally anchored. A host administrator can rewrite the entire chain; use trusted append-only/cloud audit logging in production.
11. **Multi-user race:** SQLite serializes local writers, but a real independent external system can succeed late. Reconciliation/compensation is provided for the mock service. External APIs without reliable lookup/idempotency must be escalated rather than blindly retried.
12. **Confidentiality:** Demo records may include free-text operator statements. Don't load personal/customer secrets into the model; obtain consent for field recordings. Use fake data for the hackathon.
13. **Feedback intake:** Field observations enter a local holding table. They do not rewrite source knowledge automatically. Human review and evidence confirmation would be needed before KB publication.
14. **Business case:** There is no verified operator interview, buyer contract, measured unit economics or post-deployment impact. All illustrative economic inputs are assumptions.

## Explicitly out of scope (future production work)

- Physical pump/SCADA control or real utility/contractor integration.
- Multi-site production-grade access, governance, cloud durability and observability.
- Predictive-maintenance model built from genuine site sensor histories.
- Automated voice biometric identity or remote telephony integrations.

## Operational claim policy

Do not say "95% accuracy", "zero wrong actions", "60% downtime reduction", "all Indic languages", "measured $X cost" or "live Cloud deployment" until supported by real measurements. Describe tests with N and precise scope, not marketing labels.
