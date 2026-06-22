"""The ``Sense`` protocol — the shape the brain (Verel) ingests.

A sense perceives an artifact and returns a Report (full detail) that distills to a Handoff. The
protocol is intentionally minimal and structural: AgentVision (eyes) and Audel (ears) satisfy it
without importing it, and Verel adapts each via its own ``senses/*.py``.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from .report import ReportBase


@runtime_checkable
class Sense(Protocol):
    name: str

    def available(self) -> bool: ...

    async def analyze(self, source, **kwargs) -> ReportBase: ...
