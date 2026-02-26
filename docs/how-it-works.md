# How Mailer AI Works

This document explains the runtime flow for one form submission.

## Request flow

1. **Project setup**
   - Create project with `POST /v1/projects`.
   - Store returned API key in your app's backend or serverless function.

2. **Form setup**
   - Create form with `POST /v1/forms` and the project API key.
   - Define `required_fields` to enforce basic validation.

3. **Submission**
   - Frontend posts payload to `POST /v1/forms/{form_id}/submit` with `X-API-Key`.

4. **Validation**
   - Service validates API key, ensures the form belongs to that project, and checks required fields.

5. **AI enrichment**
   - `AIEnricher` computes:
     - summary,
     - urgency score,
     - tags.

6. **Delivery**
   - Service builds an email message and sends through `EmailProvider`.

7. **Persistence**
   - Service stores submission payload, AI metadata, status, and timestamp.

8. **Retrieval**
   - Use `GET /v1/forms/{form_id}/submissions` to fetch logs.

## Why this design

- Keeps frontend integration simple (one endpoint + one API key).
- Isolates business logic from framework code.
- Supports provider swapping (console -> real ESP) without changing API contract.
- Makes AI optional and replaceable over time.
