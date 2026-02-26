from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AIResult:
    summary: str
    urgency: int
    tags: list[str]


class AIEnricher:
    def enrich(self, payload: dict) -> AIResult:
        message = " ".join(str(v) for v in payload.values()).lower()

        urgency = 1
        tags: list[str] = []

        if any(token in message for token in ["urgent", "asap", "immediately"]):
            urgency = 5
            tags.append("urgent")
        elif any(token in message for token in ["pricing", "quote", "buy", "demo"]):
            urgency = 4
            tags.append("high-intent")

        if "error" in message or "broken" in message:
            tags.append("support")

        if not tags:
            tags.append("general")

        summary = f"Submission about {tags[0]} with urgency {urgency}."
        return AIResult(summary=summary, urgency=urgency, tags=tags)
