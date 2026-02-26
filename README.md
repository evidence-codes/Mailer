# Mailer AI (EmailJS Alternative)

Mailer AI is an AI-powered API service for handling form submissions and reliably delivering transactional emails with less setup than traditional alternatives.

## Current MVP capabilities

- **Project-level API keys** so each app/site has isolated credentials.
- **Form registration** with required fields.
- **Single submit endpoint** for frontend forms.
- **AI enrichment** on each submission (summary + urgency + tags).
- **Pluggable delivery provider** abstraction (currently console provider in MVP).
- **Submission logs** retrievable per form.

## Architecture at a glance

1. Your frontend sends form data to `POST /v1/forms/{form_id}/submit` with `X-API-Key`.
2. API validates the key and required fields for that form.
3. Payload is enriched by `AIEnricher` (urgency, tags, summary).
4. Service sends an email via the configured `EmailProvider`.
5. Submission record is persisted and can be queried via `GET /v1/forms/{form_id}/submissions`.

## End-to-end quick start

### 1) Install and run

```bash
pip install -e .
uvicorn mailer_api.main:app --reload
```

### 2) Create a project

```bash
curl -s -X POST http://127.0.0.1:8000/v1/projects \
  -H "content-type: application/json" \
  -d '{"name":"Acme","email_to":"ops@acme.com"}'
```

Save the returned `api_key`.

### 3) Create a form

```bash
curl -s -X POST http://127.0.0.1:8000/v1/forms \
  -H "content-type: application/json" \
  -H "X-API-Key: <API_KEY>" \
  -d '{"name":"Contact","required_fields":["name","email","message"]}'
```

Save the returned `id` as `form_id`.

### 4) Submit from your frontend/backend

```bash
curl -s -X POST http://127.0.0.1:8000/v1/forms/<FORM_ID>/submit \
  -H "content-type: application/json" \
  -H "X-API-Key: <API_KEY>" \
  -d '{"payload":{"name":"Jane","email":"jane@example.com","message":"Need pricing ASAP"}}'
```

### 5) Read submission logs

```bash
curl -s http://127.0.0.1:8000/v1/forms/<FORM_ID>/submissions \
  -H "X-API-Key: <API_KEY>"
```

## How this works internally

- API routes are defined in `mailer_api/main.py`.
- Business logic and validation live in `mailer_api/service.py`.
- Persistence and schema are in `mailer_api/db.py`.
- AI heuristics are in `mailer_api/ai.py`.
- Delivery abstraction is in `mailer_api/email_provider.py`.

## What next? (recommended next build steps)

1. **Add real email provider** (Resend/SendGrid) and provider config per project.
2. **Move delivery to async queue** (Redis + worker) with retry + dead-letter handling.
3. **Add anti-abuse controls** (rate limits, payload limits, honeypot field).
4. **Add webhook forwarding** as a second destination besides email.
5. **Add idempotency key support** for safe client retries.
6. **Add auth hardening** (key rotation and scoped permissions).
7. **Add OpenAPI examples + SDK snippets** for JS/React/Webflow.
8. **Add integration tests** for full API flows.
9. **Add dashboard** for logs/retries and destination configuration.
10. **Add billing/usage metering** for SaaS launch.

## Product development plan

For the phase-by-phase execution plan from MVP to production SaaS, see `docs/development-plan.md`.
