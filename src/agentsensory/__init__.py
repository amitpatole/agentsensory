"""agentsensory — the shared sensing contract for AI-agent graders.

The verdict/report/intent/handoff vocabulary behind AgentVision (eyes), Audel (ears) and Verel
(brain). Pure Pydantic, no heavy deps — safe to import anywhere.
"""

from __future__ import annotations

from .conformance import ClaimResult, Conformance
from .enums import (
    INTENT_MISMATCH,
    OTHER,
    ClaimStatus,
    Confidence,
    Importance,
    Severity,
    Verdict,
)
from .grounding import BBox, Span
from .handoff import Handoff, NextAction
from .intent import Brief, IntentClaim
from .issue import IssueBase, verdict_from_issues
from .report import ReportBase
from .sense import Sense

__version__ = "0.1.0"

__all__ = [
    "__version__",
    # vocabulary
    "Verdict", "Severity", "Confidence", "Importance", "ClaimStatus",
    "INTENT_MISMATCH", "OTHER",
    # grounding
    "BBox", "Span",
    # models
    "IssueBase", "verdict_from_issues",
    "ClaimResult", "Conformance",
    "Brief", "IntentClaim",
    "ReportBase",
    "Handoff", "NextAction",
    # protocol
    "Sense",
]
