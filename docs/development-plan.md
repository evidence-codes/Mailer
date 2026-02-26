# Concrete Development Plan: AI-Powered EmailJS Alternative

## 1) Product definition

### Core promise
"Connect one endpoint to your form, and we handle validation, enrichment, and delivery."

### Primary user
- Indie developers, agencies, and no-backend builders who need reliable form handling.

### Jobs to be done
- Receive form payloads from websites.
- Validate and route submissions.
- Send emails/notifications immediately.
- Detect urgency/spam/high-intent leads with AI.
- Expose logs and retries in one dashboard.

## 2) MVP scope (first 4-6 weeks)

### Must-have features
1. API keys scoped to a project.
2. Form registration/config (`required_fields`, destination email, optional webhook).
3. Single submission endpoint.
4. Basic anti-abuse: per-key rate limits + honeypot support.
5. Delivery providers:
   - Email: SendGrid or Resend.
   - Webhook forwarding.
6. AI enrichment:
   - sentiment/intent tags,
   - urgency score,
   - spam probability,
   - concise summary for inbox readability.
7. Submission log with statuses (`accepted`, `delivered`, `failed`).

### Nice-to-have (post-MVP)
- Auto-response templates.
- Team inbox.
- CRM integrations.

## 3) Architecture

### API layer
- FastAPI app with:
  - `POST /v1/projects`
  - `POST /v1/forms`
  - `POST /v1/forms/{form_id}/submit`
  - `GET /v1/forms/{form_id}/submissions`

### Data layer
- PostgreSQL in production (SQLite for local dev).
- Tables:
  - `projects`
  - `forms`
  - `submissions`

### Queueing
- Use Redis + worker (RQ/Celery) for async delivery and retries.
- Initial MVP can do synchronous delivery for speed; queue in iteration 2.

### AI service
- Provider interface:
  - Local heuristic fallback.
  - OpenAI/Anthropic adapter when key is configured.

### Observability
- Structured logs with correlation id.
- Basic metrics:
  - total submissions,
  - delivery success rate,
  - p95 response time.

## 4) Delivery roadmap

### Phase 1: Foundation (Week 1)
- Repo bootstrap, local DB schema, basic endpoints.
- Authentication with API key.
- Minimal docs + Postman collection.

### Phase 2: Submission pipeline (Week 2)
- Validation engine.
- Persistence of raw payload + normalized fields.
- Email provider abstraction + first provider.

### Phase 3: AI enrichment (Week 3)
- AI adapter and fallback heuristics.
- Store tags, urgency, summary.
- Expose enrichment in submission retrieval endpoint.

### Phase 4: Hardening (Weeks 4-5)
- Rate limiting, retry logic, dead-letter handling.
- Integration tests.
- Security review (secret handling, payload limits, abuse prevention).

### Phase 5: SaaS readiness (Week 6)
- Tenant dashboard (Next.js).
- Billing (Stripe metered events).
- Deploy infra (API + worker + DB + Redis).

## 5) Engineering workflow

### Branch strategy
- Trunk-based with short-lived feature branches.
- Naming: `feat/<area>-<short-description>`.

### CI checks
- Lint, format, unit tests, API contract tests.
- Migrations check and startup smoke test.

### Definition of done
- Endpoint documented.
- Unit/integration tests added.
- Metrics/logging added for new workflow.
- Error modes defined and mapped to clear HTTP responses.

## 6) Immediate next tasks (what we started in this repo)

1. Implemented MVP API service and database schema.
2. Added project + form creation endpoints.
3. Added form submission endpoint with validation.
4. Added AI enrichment with fallback heuristics.
5. Added pluggable email provider interface and console delivery.
6. Added initial tests for validation and enrichment behavior.

## 7) Go-to-market experiment plan

1. Build 3 example integrations:
   - plain HTML form,
   - React contact form,
   - Webflow form.
2. Publish copy: "EmailJS but with AI lead triage and better logs."
3. Offer free tier:
   - 200 submissions/month,
   - 1 destination,
   - 7-day logs.
4. Track activation metric:
   - % users who send first successful submission within 15 minutes.
