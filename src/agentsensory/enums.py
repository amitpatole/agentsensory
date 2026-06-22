"""Domain-neutral vocabulary shared by every sense.

These enums carry the same string values across eyes/ears/brain so a verdict, severity, or
claim status means the same thing regardless of which sense produced it. Domain-specific
enums (e.g. AgentVision's ``IssueKind`` / ``IssueSource``, Audel's audio kinds) stay in their
own packages — only the cross-domain vocabulary lives here.
"""

from __future__ import annotations

from enum import Enum


class Verdict(str, Enum):
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"


class Severity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class Confidence(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Importance(str, Enum):
    """How much a requirement matters to conformance.

    ``must`` violations fail the verdict; ``should`` warns; ``nice`` never escalates.
    """

    MUST = "must"
    SHOULD = "should"
    NICE = "nice"


class ClaimStatus(str, Enum):
    SATISFIED = "satisfied"
    VIOLATED = "violated"
    UNCERTAIN = "uncertain"


# Cross-domain Issue kinds every sense may emit. Each sense additionally defines its own
# domain ``IssueKind`` str-enum (vision: layout/overflow/…; audio: silence/clipping/…); those
# values flow through ``IssueBase.kind`` (typed ``str``) without needing to live here.
INTENT_MISMATCH = "intent_mismatch"
OTHER = "other"
