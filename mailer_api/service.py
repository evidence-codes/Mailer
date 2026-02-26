from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from mailer_api.ai import AIEnricher
from mailer_api.db import Database
from mailer_api.email_provider import EmailMessage, EmailProvider


class SubmissionError(ValueError):
    pass


class MailerService:
    def __init__(self, db: Database, email_provider: EmailProvider, ai_enricher: AIEnricher) -> None:
        self.db = db
        self.email_provider = email_provider
        self.ai_enricher = ai_enricher

    def create_project(self, name: str, email_to: str) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        project = {
            "id": str(uuid4()),
            "name": name,
            "api_key": f"mlr_{uuid4().hex}",
            "email_to": email_to,
            "created_at": now,
        }
        with self.db.connect() as conn:
            conn.execute(
                "INSERT INTO projects (id, name, api_key, email_to, created_at) VALUES (?, ?, ?, ?, ?)",
                (project["id"], project["name"], project["api_key"], project["email_to"], project["created_at"]),
            )
        return project

    def create_form(self, api_key: str, name: str, required_fields: list[str]) -> dict:
        project = self.get_project_by_api_key(api_key)
        if not project:
            raise SubmissionError("Invalid API key")

        now = datetime.now(timezone.utc).isoformat()
        form = {
            "id": str(uuid4()),
            "project_id": project["id"],
            "name": name,
            "required_fields": required_fields,
            "created_at": now,
        }
        with self.db.connect() as conn:
            conn.execute(
                "INSERT INTO forms (id, project_id, name, config_json, created_at) VALUES (?, ?, ?, ?, ?)",
                (
                    form["id"],
                    form["project_id"],
                    form["name"],
                    self.db.to_json({"required_fields": form["required_fields"]}),
                    form["created_at"],
                ),
            )
        return form

    def submit(self, form_id: str, api_key: str, payload: dict) -> dict:
        project = self.get_project_by_api_key(api_key)
        if not project:
            raise SubmissionError("Invalid API key")

        form = self.get_form(form_id)
        if not form or form["project_id"] != project["id"]:
            raise SubmissionError("Form not found")

        required_fields = form["config"].get("required_fields", [])
        missing = [f for f in required_fields if not payload.get(f)]
        if missing:
            raise SubmissionError(f"Missing required fields: {', '.join(missing)}")

        ai_result = self.ai_enricher.enrich(payload)
        subject = f"[{form['name']}] New form submission"
        body = f"Summary: {ai_result.summary}\nData: {payload}"
        delivery_id = self.email_provider.send(
            EmailMessage(to_email=project["email_to"], subject=subject, body=body)
        )

        submission = {
            "id": str(uuid4()),
            "form_id": form_id,
            "payload": payload,
            "ai": {"summary": ai_result.summary, "urgency": ai_result.urgency, "tags": ai_result.tags},
            "status": "delivered",
            "delivery_id": delivery_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        with self.db.connect() as conn:
            conn.execute(
                "INSERT INTO submissions (id, form_id, payload_json, ai_json, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    submission["id"],
                    submission["form_id"],
                    self.db.to_json(submission["payload"]),
                    self.db.to_json(submission["ai"]),
                    submission["status"],
                    submission["created_at"],
                ),
            )
        return submission

    def list_submissions(self, form_id: str, api_key: str) -> list[dict]:
        project = self.get_project_by_api_key(api_key)
        if not project:
            raise SubmissionError("Invalid API key")

        form = self.get_form(form_id)
        if not form or form["project_id"] != project["id"]:
            raise SubmissionError("Form not found")

        with self.db.connect() as conn:
            rows = conn.execute(
                "SELECT id, payload_json, ai_json, status, created_at FROM submissions WHERE form_id = ? ORDER BY created_at DESC",
                (form_id,),
            ).fetchall()

        return [
            {
                "id": row["id"],
                "payload": self.db.from_json(row["payload_json"]),
                "ai": self.db.from_json(row["ai_json"]),
                "status": row["status"],
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def get_project_by_api_key(self, api_key: str) -> dict | None:
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT id, name, api_key, email_to, created_at FROM projects WHERE api_key = ?", (api_key,)
            ).fetchone()
        return dict(row) if row else None

    def get_form(self, form_id: str) -> dict | None:
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT id, project_id, name, config_json, created_at FROM forms WHERE id = ?", (form_id,)
            ).fetchone()
        if not row:
            return None
        result = dict(row)
        result["config"] = self.db.from_json(result.pop("config_json"))
        return result
