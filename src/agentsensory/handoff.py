"""The sense → brain handoff — the *afferent* signal.

A :class:`~agentsensory.report.ReportBase` is the full sensory detail; a :class:`Handoff` is the
distilled signal a brain acts on directly: a verdict, a prioritized to-do, the open questions
perception couldn't resolve, and the recommended next action. ``from_report`` is duck-typed over
any sense's Report (it never imports a domain ``IssueKind``), so eyes and ears hand off identically.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field

from .enums import INTENT_MISMATCH, ClaimStatus, Confidence, Severity, Verdict

_SEV_RANK = {Severity.CRITICAL: 3, Severity.ERROR: 2, Severity.WARNING: 1, Severity.INFO: 0}


def _kind_value(kind) -> str:
    """A domain kind may be a str-enum member or a plain str; return its wire value."""
    return str(getattr(kind, "value", kind))


class NextAction(str, Enum):
    """What the brain should do with this signal."""

    DONE = "done"        # perception passed — safe to claim the task complete
    REVISE = "revise"    # real defects / unmet requirements — act on `todo`, then look again
    REVIEW = "review"    # uncertain or minor — needs judgment before continuing


class Handoff(BaseModel):
    """The afferent signal: what a sense perceived, shaped for the brain to act on."""

    perceived: Verdict = Field(description="What perception concluded (pass/warn/fail).")
    next_action: NextAction
    matches_intent: bool | None = Field(
        default=None, description="True/False when a brief was graded; None when no intent given."
    )
    summary: str = ""
    todo: list[str] = Field(
        default_factory=list,
        description="Prioritized, actionable items the brain should resolve (defects + unmet musts).",
    )
    open_questions: list[str] = Field(
        default_factory=list,
        description="What perception could NOT decide — the brain should verify these.",
    )
    artifact: str | None = None
    backend: str = "unknown"
    model: str | None = None
    schema_version: str = "1.0"

    @classmethod
    def from_report(cls, report) -> Handoff:
        """Distill any sense's Report into the actionable signal (duck-typed)."""
        conf = getattr(report, "conformance", None)

        # Defects (non-intent issues) ranked by severity; errors/criticals only.
        defects = sorted(
            (i for i in report.issues
             if _kind_value(i.kind) != INTENT_MISMATCH
             and i.severity in (Severity.ERROR, Severity.CRITICAL)),
            key=lambda i: _SEV_RANK.get(i.severity, 0), reverse=True,
        )
        todo = [f"[{_kind_value(i.kind)}] {i.message}" for i in defects]

        # Unmet requirements (intent), musts before shoulds. Conformance is authoritative.
        if conf:
            unmet = [c for c in conf.claims if c.status == ClaimStatus.VIOLATED]
            unmet.sort(key=lambda c: 0 if c.importance.value == "must" else 1)
            todo += [f"[intent/{c.importance.value}] {c.text}" for c in unmet]

        open_q = [f"Verify: {c.text}" for c in (conf.claims if conf else [])
                  if c.status == ClaimStatus.UNCERTAIN]
        open_q += [f"Uncertain: {i.message}" for i in report.issues
                   if i.confidence == Confidence.LOW
                   and i.severity in (Severity.ERROR, Severity.CRITICAL)]

        if report.verdict == Verdict.PASS:
            action = NextAction.DONE
        elif report.verdict == Verdict.FAIL:
            action = NextAction.REVISE
        else:
            action = NextAction.REVIEW

        return cls(
            perceived=report.verdict,
            next_action=action,
            matches_intent=(conf.matches_intent() if conf else None),
            summary=report.summary,
            todo=todo,
            open_questions=open_q,
            artifact=getattr(report, "image_path", None) or getattr(report, "artifact_path", None),
            backend=getattr(report, "backend", "unknown"),
            model=getattr(report, "model", None),
        )
