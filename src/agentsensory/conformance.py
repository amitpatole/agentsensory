"""Conformance — how well the artifact matches the intended product (the brief)."""

from __future__ import annotations

from pydantic import BaseModel, Field

from .enums import ClaimStatus, Confidence, Importance


class ClaimResult(BaseModel):
    """One requirement (a piece of *the thought*) graded against the artifact."""

    text: str = Field(description="The requirement, as a checkable claim.")
    importance: Importance = Importance.MUST
    status: ClaimStatus = ClaimStatus.UNCERTAIN
    confidence: Confidence = Confidence.MEDIUM
    evidence: str = Field(default="", description="Why we judged it satisfied/violated.")
    source: str = Field(default="", description="Domain source label that graded the claim.")


class Conformance(BaseModel):
    claims: list[ClaimResult] = Field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.claims)

    @property
    def satisfied(self) -> int:
        return sum(1 for c in self.claims if c.status == ClaimStatus.SATISFIED)

    @property
    def violated(self) -> list[ClaimResult]:
        return [c for c in self.claims if c.status == ClaimStatus.VIOLATED]

    @property
    def score(self) -> float:
        """Fraction of claims satisfied (0..1); 1.0 when there are no claims."""
        return 1.0 if not self.claims else self.satisfied / self.total

    def matches_intent(self) -> bool:
        """True only when no ``must`` requirement is violated or left uncertain."""
        return not any(
            c.importance == Importance.MUST and c.status != ClaimStatus.SATISFIED
            for c in self.claims
        )
