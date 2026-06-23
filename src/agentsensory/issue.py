"""The neutral ``IssueBase`` + verdict derivation.

``kind`` and ``source`` are typed ``str`` here so any sense's domain str-enum flows through
unchanged; each sense subclasses ``IssueBase`` and re-declares ``kind``/``source`` with its own
enum (narrowing the type) to keep enum ergonomics. ``detail`` is a JSON *string* (not a dict) so
the model stays strict-schema-safe for provider structured output.
"""

from __future__ import annotations

import json

from pydantic import BaseModel, Field

from .enums import Confidence, Severity, Verdict
from .grounding import BBox, Span


class IssueBase(BaseModel):
    kind: str = Field(description="Domain issue kind (a sense's IssueKind value).")
    severity: Severity
    message: str = Field(description="Human-readable, agent-actionable description.")
    bbox: BBox | None = Field(default=None, description="Pixel grounding, if known (vision).")
    bbox_precise: bool = Field(
        default=False, description="True only for DOM/OCR/CV-grounded boxes."
    )
    span: Span | None = Field(default=None, description="Time grounding, if known (audio).")
    confidence: Confidence = Confidence.MEDIUM
    source: str = Field(default="", description="Domain source label (a sense's IssueSource value).")
    detail_json: str = Field(default="{}", description="Extra structured detail as a JSON string.")

    @property
    def detail(self) -> dict:
        # detail_json is untrusted (a sense or a deserialized wire payload sets it). Parsing must
        # never crash a consumer: malformed JSON raises ValueError (JSONDecodeError), deeply-nested
        # JSON raises RecursionError, and a non-object top level (e.g. "[1,2]") is not a dict — all
        # of these degrade to an empty dict so callers can `.get(...)` safely.
        try:
            value = json.loads(self.detail_json)
        except (ValueError, TypeError, RecursionError):
            return {}
        return value if isinstance(value, dict) else {}

    @classmethod
    def make(cls, kind, severity: Severity, message: str, *,
             bbox: BBox | None = None, bbox_precise: bool = False, span: Span | None = None,
             confidence: Confidence = Confidence.MEDIUM, source=None,
             detail: dict | None = None):
        data = dict(
            kind=kind, severity=severity, message=message, bbox=bbox,
            bbox_precise=bbox_precise, span=span, confidence=confidence,
            detail_json=json.dumps(detail or {}),
        )
        if source is not None:
            data["source"] = source
        return cls(**data)


def verdict_from_issues(issues: list[IssueBase]) -> Verdict:
    """Derive an overall verdict from issue severities.

    CRITICAL/ERROR -> FAIL; WARNING -> WARN; otherwise PASS. Low-confidence issues never
    escalate past WARN on their own.
    """
    has_fail = False
    has_warn = False
    for i in issues:
        if i.severity in (Severity.CRITICAL, Severity.ERROR):
            if i.confidence == Confidence.LOW:
                has_warn = True
            else:
                has_fail = True
        elif i.severity == Severity.WARNING:
            has_warn = True
    if has_fail:
        return Verdict.FAIL
    if has_warn:
        return Verdict.WARN
    return Verdict.PASS
