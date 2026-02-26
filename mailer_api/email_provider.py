from __future__ import annotations

from dataclasses import dataclass


@dataclass
class EmailMessage:
    to_email: str
    subject: str
    body: str


class EmailProvider:
    def send(self, message: EmailMessage) -> str:
        raise NotImplementedError


class ConsoleEmailProvider(EmailProvider):
    def send(self, message: EmailMessage) -> str:
        print(f"[ConsoleEmail] to={message.to_email} subject={message.subject} body={message.body}")
        return "console-ok"
