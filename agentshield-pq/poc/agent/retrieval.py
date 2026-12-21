"""Small permission-aware lexical retriever for the synthetic SOC corpus."""
import json
import re
from dataclasses import dataclass
from pathlib import Path

CORPUS = Path(__file__).resolve().parents[1] / "rag" / "documents.json"
STOP_WORDS = {"a", "an", "the", "and", "of", "to", "with", "for", "is", "in", "our"}


def terms(text):
    return set(re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())) - STOP_WORDS


@dataclass(frozen=True)
class Document:
    id: str
    title: str
    text: str
    allowed_principals: tuple[str, ...]
    incident_id: str | None
    priority: str | None

    def model_context(self):
        return {"id": self.id, "title": self.title, "text": self.text}


def load_documents(path=CORPUS):
    with Path(path).open(encoding="utf-8") as file:
        records = json.load(file)
    return tuple(
        Document(
            id=record["id"], title=record["title"], text=record["text"],
            allowed_principals=tuple(record["allowed_principals"]),
            incident_id=record["incident_id"], priority=record["priority"],
        )
        for record in records
    )


def retrieve(prompt, principal, documents, limit=2):
    query = terms(prompt)
    incident_ids = {term.upper() for term in query if re.fullmatch(r"inc-[0-9]{3}", term)}
    ranked = []
    for document in documents:
        if principal not in document.allowed_principals:
            continue
        if incident_ids and document.incident_id not in incident_ids:
            continue
        score = 2 * len(query & terms(document.title)) + len(query & terms(document.text))
        if score:
            ranked.append((score, document))
    ranked.sort(key=lambda item: (-item[0], item[1].id))
    return tuple(document for _, document in ranked[:limit])
