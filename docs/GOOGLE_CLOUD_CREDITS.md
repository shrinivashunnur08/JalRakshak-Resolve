# Hack2Skill Build with Google Gemini — $100 credit and model setup

## Exact situation documented by your attached approval PDF (26 November 2026)

- **JalRakshak Resolve was shortlisted** to the prototype-development stage.
- Organizers offered a unique **$100 Google Cloud promotional credit** code.
- The one-use redemption hyperlink and code are in YOUR ORIGINAL EMAIL/PDF. **Never commit, upload publicly or paste it into source/.env/screenshots.** It is intentionally NOT included in this ZIP.
- If you are a new Cloud user, the email says creating a Cloud billing account and adding a supported payment method may be required. Only one hackathon coupon per billing account; the link can be redeemed once.
- Organizers explicitly warn that costs exceeding the allocated credit OR outside its coverage are the participant's responsibility. Promotional credit eligibility and expiry must be checked after redemption.
- Credit is intended only for this approved hackathon prototype and submission, not unrelated projects.

## A. Redeem safely (manual action only; ChatGPT can't access your billing account)

1. Open the **original email** titled *Your Build with Google Gemini idea is approved: here's your $100 Google Cloud credit*; follow its private redemption link. Avoid copying it into chat or files.
2. Sign into the Google account you want to use for the prototype. Confirm identity and that you are in the correct Google Cloud account.
3. Create/select a **billing account**; add required verification/payment information as prompted by Google. Read the terms before accepting.
4. Complete redemption. Then go to **Google Cloud Console → Billing → Credits**; verify promotional balance, applicable service/ SKU scope, expiry and billing-account ID. If it doesn't appear, contact Cloud Billing Support.
5. Create a dedicated project, e.g. `jalrakshak-prototype`, and link that exact project to the credited billing account.
6. Create **budgets and alerts**: suggested warnings at $10/$25/$50/$75/$90 of cumulative use. Budgets generally notify; they do not universally block spending. Stop/remove resources manually when needed. If your account offers spend caps, configure them separately and verify behavior.
7. Never assume the $100 coupon also covers separately billed **Google AI Studio / Gemini Developer API** keys. This package defaults to the **Vertex AI Google Cloud project** route and checks your billing setup; actual SKU eligibility is determined by your Billing → Credits page.

Official references (verify current details):
- https://docs.cloud.google.com/billing/docs/how-to/budgets
- https://docs.cloud.google.com/billing/docs/how-to/resolve-issues
- https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/live-api/get-started-sdk
- https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/live-api/start-manage-session
- https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/live-api/send-audio-video-streams

## B. Vertex AI: preferred Google Cloud credits route

**Manual step 1:** Open the Google Cloud Console. Create/select your dedicated project, check it is linked to the credited billing account, and enable the **Vertex AI / Agent Platform API** (`aiplatform.googleapis.com`) through *APIs & Services → Library*. Verify Gemini model availability for your chosen region.

**Manual step 2:** Install Google Cloud CLI for Windows:
https://cloud.google.com/sdk/docs/install

In **new CMD** (replace your actual project ID):

```bat
gcloud init
gcloud config set project YOUR_GCP_PROJECT_ID
gcloud auth application-default login
gcloud services enable aiplatform.googleapis.com
```

The `gcloud auth application-default login` step creates local developer credentials outside the source repository. Do not email those tokens or upload them in the ZIP.

**Manual step 3:** Open `backend\.env.example` and copy it to `backend\.env` (right-click → Copy/Paste in Explorer, rename to `.env`); edit these values:

```text
JR_GEMINI_PROVIDER=vertex
GOOGLE_CLOUD_PROJECT=YOUR_GCP_PROJECT_ID
GOOGLE_CLOUD_LOCATION=us-central1
GEMINI_MODEL=gemini-2.5-flash
GEMINI_LIVE_MODEL=gemini-live-2.5-flash-native-audio
JR_COOKIE_SECURE=false
```

**Choose a region/model actually available to your project.** Model IDs and launch regions change. The defaults are examples, not guarantees of account entitlement. Never use the promotion code as a Gemini API key.

**Manual step 4:** Only after confirming credit scope and quotas, install optional SDK:

```bat
cd /d F:\JalRakshak_Resolve_Master\backend
.venv\Scripts\python.exe -m pip install -r requirements-gemini.txt
```

**Manual step 5:** Restart backend. Test a small, chargeable text request:

```bat
.venv\Scripts\python.exe scripts\verify_gemini.py
```

- `PASS` verifies ONE real text request to Gemini through configured provider. It does **not** verify Live microphone/audio.
- `FAIL` means no authenticated response was confirmed; check IAM, region, quota, billing, model, connection and SDK.
- Do not silently fall back to fabricated demo output.

**Manual step 6:** Log into the UI, open **Evidence review → Gemini critique**, select a fictional incident, tick consent, request critique. If it fails, capture the terminal traceback without sharing secrets.

**Manual step 7:** Open **Gemini Live**, tick consent, connect, grant browser microphone permission, and test English/Hindi/Hinglish report with interruptions. Google docs specify PCM16 mono input at 16 kHz and output at 24 kHz; this package implements that transport. **It is not yet live-validated on your account.** Live sessions have duration, network and possible model availability constraints. Model audio may not include supported transcription; evaluate manually.

## C. Alternative: developer API key for private experiments

If Vertex AI is not accessible and you explicitly want to use a separate Google AI Studio Gemini API key, set:

```text
JR_GEMINI_PROVIDER=developer
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
GEMINI_MODEL=gemini-2.5-flash
GEMINI_LIVE_MODEL=MODEL_AVAILABLE_TO_YOUR_ACCOUNT
```

Do not assume Developer API usage is covered by the hackathon promotional Cloud coupon. Verify billing separately. Keys go in `backend/.env` only, **never** in React/Vite `VITE_` variables, browser storage, Git, your pitch deck or a public demo.

## D. What to spend credits on first

Recommended order (no price predictions or made-up spend guarantees):
1. Small Vertex Gemini text calls for grounded critique, source-reference filtering and cost/latency metrics.
2. Short Live voice sessions, controlling length and number, varied English/Hinglish/Hindi samples, recorded with consent.
3. More adversarial fault-injection experiments after local workflow passes; these mostly use free local computation.
4. Protected cloud staging only after designing **durable managed database storage** and per-project IAM. Cloud Run's writable filesystem is ephemeral; don't copy production SQLite there.
5. Keep an unspent buffer for final live demo and retests.

**Costs:** No cloud charges were made by ChatGPT. We cannot redeem the coupon, select a payment method, enable billing, accept IAM prompts or perform a real Gemini network test on your behalf here.

## E. Proposed allocation of the $100 *credit* (NOT service prices or guaranteed eligibility)

Use this only as an **internal planning cap** after verifying the credit scope, not as a promise of service prices. **Cloud Billing budgets are notifications, not a hard stop.**

| Experiment | Planning allocation | What to measure |
|---|---:|---|
| Vertex Gemini text grounding and retrieval evaluation | $20 | source citation validity, factual correctness, model/region and cost |
| Gemini Live English/Hindi/Hinglish/Marathi short sessions | $40 | audio latency, asset recognition, interruption and noisy conditions |
| Specialist cross-check / agent comparisons | $15 | distinct model-call cost, agreement, validation and latency |
| Protected cloud staging only after managed database/security prerequisites | $5 | service feasibility, log cost and IAM |
| Unspent contingency for final demo and retesting | $20 | avoid exhausting credit before submission |
| **Total** | **$100** | Rebalance based on real pricing and allowed SKUs |

Start with short, manually triggered tests, not unattended loops. Check **Billing → Credits → Scope, expiry, remaining value** and **Billing → Reports** after calls; stop manually when approaching your own cap. The redemption email says you are responsible for charges not covered by the promotion or beyond its amount. If your Google account shows a different amount or coverage, that authoritative billing information overrides this example allocation.

## F. Which API key goes where?

- The **Hack2Skill coupon link**: redeem *only* in your Google Cloud Billing console. It is **not a Gemini API key** and does not belong in `.env`.
- **Vertex AI/Cloud credits (recommended)**: do not paste a personal JSON key into project files. Run `gcloud auth application-default login` on your own laptop, then set `GOOGLE_CLOUD_PROJECT`/`GOOGLE_CLOUD_LOCATION` in **`backend/.env`**. Authentication is stored by Google CLI outside the repository.
- **Developer API key** (alternative): make it at https://aistudio.google.com/apikey and insert *only* into `backend/.env` as `GEMINI_API_KEY`; set `JR_GEMINI_PROVIDER=developer`. This separate billing route is not guaranteed to consume Cloud promotional credit. Never use React `VITE_GEMINI_API_KEY`.
- **Cloud staging later**: use dedicated service identity/Secret Manager under verified IAM. Do not upload local ADC credentials, service-account JSON or SQLite user DB.

No key, coupon, billing account, cloud project, model entitlement, microphone session or bill was provisioned/charged by the assistant. Those require your direct authorization and live verification.
