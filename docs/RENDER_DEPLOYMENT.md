# Hosted demonstration on Render

Use a fresh clone of the public repository, not the private local database. The root Dockerfile builds React and serves it from FastAPI at one HTTPS origin. The hosted entrypoint is separate from local `app.main`.

## Render settings

New > Web Service > Git Provider > JalRakshak-Resolve. Branch: main; Language: Docker; Root Directory: blank; Dockerfile Path: ./Dockerfile; Docker Build Context: .; Instance: Free; Health Check Path: /api/health. Keep Docker Command blank. Choose an available region (Singapore if available). Enable auto-deploy on commit if desired.

Environment variables:

- `JR_DEMO_PASSWORD`: your own unique 12–128 character password. Never commit or publish it. Login username is `demo-supervisor`.
- `JR_ADMIN_PASSWORD`: unique private 12–128 character password for `demo-admin`.
- `JR_OPERATOR_PASSWORD`: distinct private password for `demo-operator`.
- `JR_TECHNICIAN_PASSWORD`: distinct private password for `demo-technician`.
- `JR_COOKIE_SECURE=true` (also enforced by hosted entrypoint).
- `JR_HOSTED_AI_ENABLED=false`.
- `JR_INSTALL_GEMINI=0` (build argument; default).
- `JR_ALLOWED_ORIGIN`: omit initially, as the app uses `RENDER_EXTERNAL_URL`. If setting manually, use the exact HTTPS service origin without a trailing slash.

Do not add a payment method, paid instance or persistent disk for this free demonstration. The account is created on a clean hosted database at startup; never upload a personal database. Managed account passwords are reconciled on startup; changing a password revokes existing sessions. Missing optional secrets disable the corresponding managed accounts; the original supervisor secret remains mandatory. Free filesystem state and sessions may be lost on restart, spin-down or deploy. This is shared simulated data, not tenant-isolated production storage. Share only the supervisor, operator and technician credentials privately with authorized reviewers; do not put them in the README or URL. Do not enter real field or personal data. The shared supervisor account can modify simulated operational records. Keep administrator and AI credentials private. The four roles share the same simulated workspace and are not tenant-isolated.

Verify the public URL, /api/health, sign-in, create an incident and run the approval/correction/recovery workflow. Test in incognito. Free cold starts can delay the first request.

## AI activation later

Keep the same service. First verify models and credentials locally. Set `JR_INSTALL_GEMINI=1` and rebuild to install `requirements-gemini.txt`. Set the actual supported `GEMINI_MODEL` and `GEMINI_LIVE_MODEL`. For an eligible Developer API route, set `JR_GEMINI_PROVIDER=developer` and `GEMINI_API_KEY` as a server-side secret. For Vertex, use `JR_GEMINI_PROVIDER=vertex`, `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION` and separately configured authorized server identity. Laptop ADC does not transfer to Render. Prefer short-lived/federated credentials where supported. If a restricted service account credential file is explicitly approved, use a Render Secret File and set `GOOGLE_APPLICATION_CREDENTIALS` to its mounted path; never commit it. Confirm promotional credit eligibility. Do not expose credentials as VITE_ variables or Dockerfile values.

Set a distinct `JR_AI_PASSWORD` and `JR_HOSTED_AI_ENABLED=true` only after setting usage safeguards. Login `ai-supervisor` privately. The hosted guard blocks AI endpoints for the ordinary demo account. This is access control, not a monetary cap or a rate limiter; add and test session duration, request/concurrency limits, budget controls and actual model connectivity before sharing paid AI access. The original Live bridge and four read-only specialists do not constitute full ADK orchestration. Changes to environment/build settings can trigger a new deploy on the same URL and reset simulated data.

The new hosted files are intended for Render or compatible Docker hosting. Cloud Run requires its own identity, URL/origin and storage configuration. Do not claim durable production storage or live AI verification from deployment alone.

## Role workflow

Use separate browser profiles or sign out between identities. Operator creates a report and proposal; supervisor approves it; operator corrects the asset; supervisor approves a replacement. The supervisor can assign a corrective work order to an eligible technician or operator. The assigned worker submits evidence and the supervisor independently verifies it. Administrator manages accounts; ordinary roles cannot access user administration. The AI account is distinct and disabled until configured.

Verify the hosted roles locally with `python scripts/verify_hosted_roles.py` from `backend/` in the project virtual environment. This runs against a temporary database and never makes Gemini requests.
