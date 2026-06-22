"""The neutral ``ReportBase`` — the sensory detail every sense produces.

Each sense subclasses this to add domain fields (the eyes add ``viewport``/``image_path``/
``capabilities``; the ears add sample-rate/duration/audio-path) and to narrow ``issues`` to its
own ``Issue`` subclass. The distilled, brain-facing form is a :class:`~agentsensory.handoff.Handoff`.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from .conformance import Conformance
from .enums import Verdict
from .issue import IssueBase


class ReportBase(BaseModel):
    verdict: Verdict
    summary: str
    issues: list[IssueBase] = Field(default_factory=list)
    conformance: Conformance | None = Field(
        default=None,
        description="Per-requirement grading vs the intended product, when a brief is given.",
    )
    backend: str = "unknown"
    model: str | None = None
    elapsed_ms: int = 0
    schema_version: str = "1.0"

    def is_ok(self) -> bool:
        return self.verdict == Verdict.PASS

    def to_handoff(self):
        """Distill this Report into a :class:`~agentsensory.handoff.Handoff` for the brain."""
        from .handoff import Handoff

        return Handoff.from_report(self)

    def issue_signature(self) -> frozenset[tuple[str, str]]:
        """Identity of the issue *set* — used for loop progress/stuck detection.

        Ignores grounding/severity drift; two iterations are "the same" if they flag the same
        (kind, message) pairs.
        """
        return frozenset(
            (str(getattr(i.kind, "value", i.kind)), i.message.strip().lower()) for i in self.issues
        )
