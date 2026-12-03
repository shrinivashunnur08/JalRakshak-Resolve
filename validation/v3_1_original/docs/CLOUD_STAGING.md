> **Historical v1 reference document.** Some statuses, architecture claims and commands below predate v2.0. For current verified behavior and Windows instructions, use `../README.md`, `SETUP_WINDOWS_V2.md`, and `TEST_CASES_EXPECTED_RESULTS.md`.

# Optional Google Cloud staging (NOT recommended for production as-is)

The included `Dockerfile` starts both local services inside one container. It is a learning/staging convenience. **Both SQLite databases live on ephemeral container storage.** Any revision, crash, or scale-out can lose or diverge data. The local demo is the supported delivery.

For a Cloud Run stage you must use a project with Google Cloud Run, Container Registry/Artifact Registry, billing and your chosen Gemini model enabled. Create a Secret Manager secret for the Gemini key; do not embed it into the image.

Example conceptual deployment (verify the current Google Cloud CLI flags and access model first):

```bash
# Authenticate via Google Cloud CLI; never add your key to command history.
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

gcloud run deploy jalrakshak-demo \
  --source . \
  --region us-central1 \
  --no-allow-unauthenticated \
  --set-env-vars INVENTORY_URL=http://127.0.0.1:8011 \
  --set-secrets GEMINI_API_KEY=jalrakshak-gemini-key:latest
```

**Not executed here.** Private Cloud Run access and authenticated browser/WebSocket flows require further design; for a user-friendly private demonstration, retain local execution unless you have secured the account and deployment. Cloud SQL/managed storage and real IAM are mandatory before anything production-like. The hackathon's exact Gemini Enterprise registration expectation must be checked independently.
