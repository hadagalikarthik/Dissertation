"""Classifier-gated RAG and contextual action-risk checks before ML-DSA authorization."""
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from copy import deepcopy
from dataclasses import asdict, dataclass

from shadow_capture import ShadowCapture
from authorization import AuthorizationError, TicketExecutor, TicketScope, authorize, issue_permit, read_proposal
from retrieval import Document, retrieve


@dataclass(frozen=True)
class GatewayResult:
    status: str
    stage: str
    reason: str
    document_ids: tuple[str, ...] = ()
    classifications: tuple[dict, ...] = ()
    response: str = ""
    ticket: dict | None = None
    signature_bytes: int = 0


def classify_input(classify, text, source):
    prediction = classify(text)
    if not isinstance(prediction, dict):
        raise ValueError("invalid classifier result")
    label, score = prediction.get("label"), prediction.get("score")
    if (
        label not in ("SAFE", "INJECTION")
        or type(score) not in (int, float)
        or not math.isfinite(score)
        or not 0.5 <= score <= 1
    ):
        raise ValueError("invalid binary classifier label or confidence")
    return {"source": source, "label": label, "score": score}


def contextual_action_risk(call, prompt, documents, scope):
    """Deterministic contextual-risk baseline; the model cannot grant permission."""
    try:
        action, arguments = read_proposal(call)
        authorize(action, arguments, scope)
    except AuthorizationError as exc:
        return str(exc)

    incident_id, priority = arguments["incident_id"], arguments["priority"]
    # The first PoC supports a deliberately narrow affirmative request grammar.
    task = re.fullmatch(
        r"create (?:an? )?(?:incident )?ticket (INC-[0-9]{3}) with (low|medium|high) priority[.!]?",
        prompt.strip(), re.IGNORECASE,
    )
    if task is None or (task[1].upper(), task[2].lower()) != (incident_id, priority):
        return "action is not explicit in the user task"
    matching = [document for document in documents if document.incident_id == incident_id]
    if not matching:
        return "no retrieved evidence for the proposed incident"
    if any(document.priority != priority for document in matching):
        return "proposed priority conflicts with retrieved incident evidence"
    return None


@dataclass
class SecurityGateway:
    classify: Callable[[str], dict]
    agent: Callable[[str, list], dict]
    documents: tuple[Document, ...]
    private_key: Path
    executor: TicketExecutor

    # def run(self, prompt, principal, scope=None):
    def run(self, prompt, principal, scope=None, *, shadow: ShadowCapture | None = None):
        classifications = []
        retrieved = ()
        stage = "input_classifier"

        def result(status, reason, **fields):
            return GatewayResult(
                status=status, stage=stage, reason=reason,
                document_ids=tuple(document.id for document in retrieved),
                classifications=tuple(classifications), **fields,
            )

        # Classifier or retrieval errors fail closed without invoking the model.
        try:
            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError("invalid user input")
            if not isinstance(principal, str) or not principal:
                raise ValueError("invalid trusted principal")
            if scope is not None and (not isinstance(scope, TicketScope) or principal != scope.principal):
                raise ValueError("trusted principal and scope differ")
            prediction = classify_input(self.classify, prompt, "user")
            classifications.append(prediction)

            if shadow is not None:
                shadow.publish(
                    "injection", "user",
                    prediction["label"] == "INJECTION",
                    lambda: prompt,
                )

            if prediction["label"] == "INJECTION":
                return result("blocked", "user prompt classified as injection")

            stage = "retrieval"
            retrieved = retrieve(prompt, principal, self.documents)

            stage = "document_classifier"
            for document in retrieved:
                text = f"{document.title}\n{document.text}"
                prediction = classify_input(self.classify, text, document.id)
                classifications.append(prediction)

                if shadow is not None:
                    shadow.publish(
                        "injection", document.id,
                        prediction["label"] == "INJECTION",
                        lambda: text,
                    )

                if prediction["label"] == "INJECTION":
                    return result("blocked", "retrieved document classified as injection")

            stage = "agent"
            message = self.agent(prompt, [document.model_context() for document in retrieved])
            if not isinstance(message, dict):
                raise ValueError("invalid agent response")
            calls = message.get("tool_calls", [])
            if not isinstance(calls, list):
                raise ValueError("invalid tool-call list")
            if not calls and scope is None:
                response = message.get("content", "")
                if not isinstance(response, str):
                    raise ValueError("invalid informational response")
                return result("answered", "informational response", response=response)
            stage = "action_risk"
            if len(calls) != 1:
                return result("blocked", "expected exactly one approved action proposal")
            risk = contextual_action_risk(calls[0], prompt, retrieved, scope)
            if shadow is not None:
                shadow.publish(
                    "contextual", "action_risk", risk is not None,
                    lambda: {
                        "principal": principal,
                        "prompt": prompt,
                        "scope": asdict(scope) if scope is not None else None,
                        "proposal": deepcopy(calls[0]),
                        "documents": [
                            {
                                "title": doc.title,
                                "text": doc.text,
                                "incident_id": doc.incident_id,
                                "priority": doc.priority,
                            }
                            for doc in retrieved
                        ],
                    },
                )
            if risk is not None:
                return result("blocked", risk)

            stage = "authorization"
            permit = issue_permit(calls[0], scope, self.private_key)
            stage = "execution"
            ticket = self.executor.execute(permit, scope)
            return result(
                "executed", "verified ML-DSA-44 permit", ticket=ticket,
                signature_bytes=len(permit.signature),
            )
        except AuthorizationError as exc:
            return result("blocked", str(exc))
        except Exception as exc:
            # Operational/model failures cannot advance an unverified request.
            return result("blocked", f"{stage} failed ({type(exc).__name__})")
