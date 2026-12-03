# Google AI configuration

The local prototype works without Google credentials. Optional text reasoning, four separate Gemini specialist calls and the experimental Live audio bridge require supported model access. Complete agent orchestration is a separate engineering task.

## Billing and credentials

- For promotional Cloud credits, redeem through the private official redemption route, then verify credit balance, eligible SKUs and expiration in [Cloud Billing](https://console.cloud.google.com/billing).
- Link the dedicated project to the credited billing account. Read payment terms; do not authorize a payment if personal spending is not acceptable. Credits and payment authorization are different things.
- [Budget alerts](https://cloud.google.com/billing/docs/how-to/budgets) do not generally stop expenditure. Verify coverage before requests and monitor reports. Stop resources manually when necessary.
- The Gemini Developer API has separate billing and quota conditions. Do not assume Cloud promotional credit covers it.
- Never commit a coupon, API key, ADC credential file, private database or real operational data.

## Local SDK installation

Run from `backend/` after completing README setup:

```bat
.venv\Scripts\python.exe -m pip install -r requirements-gemini.txt
if not exist .env copy .env.example .env
notepad .env
```

## Option A: Google Cloud (Vertex AI route)

Install the [Google Cloud CLI](https://cloud.google.com/sdk/docs/install). Select the dedicated, authorized project and enable AI access:

```bat
gcloud init
gcloud config set project YOUR_PROJECT_ID
gcloud auth application-default login
gcloud auth application-default set-quota-project YOUR_PROJECT_ID
gcloud services enable aiplatform.googleapis.com
```

Set the following in the private `backend/.env` file. Replace all placeholders with model IDs and regions available to the project; check both text and native-audio support separately.

```dotenv
JR_GEMINI_PROVIDER=vertex
GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
GOOGLE_CLOUD_LOCATION=YOUR_SUPPORTED_REGION
GEMINI_MODEL=YOUR_SUPPORTED_TEXT_MODEL
GEMINI_LIVE_MODEL=YOUR_SUPPORTED_LIVE_MODEL
JR_COOKIE_SECURE=false
```

The cookie setting is for localhost HTTP only. ADC is stored outside the repository; do not upload it or create unnecessary service-account keys.

## Option B: Gemini Developer API

If eligible free-tier access is available, obtain a key from [Google AI Studio](https://aistudio.google.com/apikey). Do not activate paid billing if no personal expenditure is permitted. Verify model availability and quotas first.

```dotenv
JR_GEMINI_PROVIDER=developer
GEMINI_API_KEY=YOUR_PRIVATE_KEY
GEMINI_MODEL=YOUR_SUPPORTED_TEXT_MODEL
GEMINI_LIVE_MODEL=YOUR_SUPPORTED_LIVE_MODEL
JR_COOKIE_SECURE=false
```

Keep the key on the backend only. Developer API access is not itself proof of Gemini Enterprise integration; confirm competition requirements independently.

## Verification sequence

1. Check current model documentation: [Google Cloud AI models](https://cloud.google.com/vertex-ai/generative-ai/docs/learn/models) and [Gemini API models](https://ai.google.dev/gemini-api/docs/models).
2. With authorized access and verified billing/quotas, run from `backend/`:

   ```bat
   .venv\Scripts\python.exe scripts\verify_gemini.py
   ```

3. A PASS confirms one actual text request only. Record model, region and latency. Restart the backend after editing `.env`.
4. In Evidence review, select a fictional incident, grant consent and test Gemini critique and four specialists. Record actual source identifiers, responses, limitations and latency. These calls are read-only.
5. In Gemini Live, grant consent and microphone permission. Test bidirectional audio, English/Hindi/Hinglish/Marathi, interruption, identity read-back, noise and reconnect behavior. Do not equate a working audio session with verified operational integration.
6. Check quotas and billing reports after short sessions. Stop if coverage or spending is uncertain.

For a public deployment, use a dedicated service identity and secure secret injection, HTTPS, access controls and durable storage. Never publish local ADC credentials or expose unbounded AI endpoints. No real pump control is authorized by this prototype.
