from pathlib import Path

from mailer_api.ai import AIEnricher
from mailer_api.db import Database
from mailer_api.email_provider import ConsoleEmailProvider
from mailer_api.service import MailerService, SubmissionError


def build_service(tmp_path: Path) -> MailerService:
    db = Database(path=tmp_path / "test.db")
    db.init_schema()
    return MailerService(db=db, email_provider=ConsoleEmailProvider(), ai_enricher=AIEnricher())


def test_submit_success(tmp_path: Path):
    service = build_service(tmp_path)
    project = service.create_project(name="Acme", email_to="ops@acme.com")
    form = service.create_form(api_key=project["api_key"], name="Contact", required_fields=["email", "message"])

    result = service.submit(
        form_id=form["id"],
        api_key=project["api_key"],
        payload={"email": "hello@acme.com", "message": "Need pricing ASAP"},
    )

    assert result["status"] == "delivered"
    assert result["ai"]["urgency"] >= 4


def test_submit_missing_required_field(tmp_path: Path):
    service = build_service(tmp_path)
    project = service.create_project(name="Acme", email_to="ops@acme.com")
    form = service.create_form(api_key=project["api_key"], name="Contact", required_fields=["email", "message"])

    try:
        service.submit(form_id=form["id"], api_key=project["api_key"], payload={"email": "hello@acme.com"})
    except SubmissionError as error:
        assert "Missing required fields" in str(error)
    else:
        raise AssertionError("Expected SubmissionError")
