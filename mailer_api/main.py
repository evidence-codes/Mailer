from __future__ import annotations

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, EmailStr, Field

from mailer_api.ai import AIEnricher
from mailer_api.db import Database
from mailer_api.email_provider import ConsoleEmailProvider
from mailer_api.service import MailerService, SubmissionError

app = FastAPI(title="Mailer AI API", version="0.1.0")
db = Database()
db.init_schema()
service = MailerService(db=db, email_provider=ConsoleEmailProvider(), ai_enricher=AIEnricher())


class CreateProjectRequest(BaseModel):
    name: str = Field(min_length=2)
    email_to: EmailStr


class CreateFormRequest(BaseModel):
    name: str = Field(min_length=2)
    required_fields: list[str] = Field(default_factory=list)


class SubmitRequest(BaseModel):
    payload: dict


@app.post("/v1/projects")
def create_project(request: CreateProjectRequest):
    return service.create_project(name=request.name, email_to=request.email_to)


@app.post("/v1/forms")
def create_form(request: CreateFormRequest, x_api_key: str = Header(alias="X-API-Key")):
    try:
        return service.create_form(api_key=x_api_key, name=request.name, required_fields=request.required_fields)
    except SubmissionError as error:
        raise HTTPException(status_code=401, detail=str(error)) from error


@app.post("/v1/forms/{form_id}/submit")
def submit_form(form_id: str, request: SubmitRequest, x_api_key: str = Header(alias="X-API-Key")):
    try:
        return service.submit(form_id=form_id, api_key=x_api_key, payload=request.payload)
    except SubmissionError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.get("/v1/forms/{form_id}/submissions")
def list_submissions(form_id: str, x_api_key: str = Header(alias="X-API-Key")):
    try:
        return service.list_submissions(form_id=form_id, api_key=x_api_key)
    except SubmissionError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
