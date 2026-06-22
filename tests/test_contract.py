"""Contract regression tests — pin the cross-domain behaviour every sense relies on.

These exist so a refactor of the shared models cannot silently change what eyes/ears/brain agree
on: verdict derivation, intent parsing, conformance gating, and the duck-typed Handoff that works
whether ``Issue.kind`` is a plain str (audio) or a str-enum member (vision).
"""

from __future__ import annotations

from enum import Enum

import agentsensory as a


class _VisionKind(str, Enum):  # stand-in for a sense's domain IssueKind str-enum
    OVERFLOW = "overflow"
    INTENT_MISMATCH = "intent_mismatch"


def test_verdict_from_issues_severity_and_low_conf():
    err = a.IssueBase.make("x", a.Severity.ERROR, "m")
    warn = a.IssueBase.make("x", a.Severity.WARNING, "m")
    low_err = a.IssueBase.make("x", a.Severity.ERROR, "m", confidence=a.Confidence.LOW)
    assert a.verdict_from_issues([]) == a.Verdict.PASS
    assert a.verdict_from_issues([warn]) == a.Verdict.WARN
    assert a.verdict_from_issues([err]) == a.Verdict.FAIL
    assert a.verdict_from_issues([low_err]) == a.Verdict.WARN  # low conf never escalates alone


def test_span_grounding_and_duration():
    s = a.Span(start_ms=30120, end_ms=31040)
    assert s.duration_ms == 920
    iss = a.IssueBase.make("silence", a.Severity.ERROR, "gap", span=s)
    assert iss.span.start_ms == 30120 and iss.bbox is None


def test_handoff_duck_types_str_kind_and_enum_kind():
    # plain-str kind (audio style)
    r_audio = a.ReportBase(verdict=a.Verdict.FAIL, summary="s",
                           issues=[a.IssueBase.make("silence", a.Severity.ERROR, "all silent")])
    # str-enum kind (vision style)
    r_vision = a.ReportBase(verdict=a.Verdict.FAIL, summary="s",
                            issues=[a.IssueBase.make(_VisionKind.OVERFLOW, a.Severity.ERROR, "hero")])
    assert r_audio.to_handoff().todo == ["[silence] all silent"]
    assert r_vision.to_handoff().todo == ["[overflow] hero"]
    # INTENT_MISMATCH kind is excluded from defect todo (it's an intent signal, not a defect)
    r_intent = a.ReportBase(verdict=a.Verdict.FAIL, summary="s",
                            issues=[a.IssueBase.make(a.INTENT_MISMATCH, a.Severity.ERROR, "x")])
    assert r_intent.to_handoff().todo == []


def test_conformance_matches_intent_and_handoff_intent_todo():
    conf = a.Conformance(claims=[
        a.ClaimResult(text="says welcome", importance=a.Importance.MUST,
                      status=a.ClaimStatus.VIOLATED),
        a.ClaimResult(text="warm tone", importance=a.Importance.SHOULD,
                      status=a.ClaimStatus.SATISFIED),
    ])
    assert conf.matches_intent() is False
    assert conf.score == 0.5
    h = a.ReportBase(verdict=a.Verdict.FAIL, summary="s", conformance=conf).to_handoff()
    assert h.matches_intent is False
    assert any("[intent/must] says welcome" in t for t in h.todo)


def test_brief_importance_prefix_parsing():
    b = a.Brief.from_inputs(text="intro", expect=["must: language is en", "should: no clipping",
                                                  "contains a chime"])
    assert [c.importance for c in b.claims] == [a.Importance.MUST, a.Importance.SHOULD,
                                                a.Importance.MUST]
    assert b.claims[0].text == "language is en"


def test_issue_detail_json_is_string_and_roundtrips():
    iss = a.IssueBase.make("x", a.Severity.ERROR, "m", detail={"heard": "oral"})
    assert isinstance(iss.detail_json, str) and iss.detail == {"heard": "oral"}


def test_handoff_json_roundtrip():
    h = a.ReportBase(verdict=a.Verdict.PASS, summary="ok").to_handoff()
    assert a.Handoff.model_validate_json(h.model_dump_json()).next_action == a.NextAction.DONE
