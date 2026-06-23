"""Grounding primitives — *where* an issue is, in the artifact.

The eyes ground in image pixels (``BBox``); the ears ground in time (``Span``). Both are flat,
strict-schema-safe Pydantic models (closed fields, no recursion) so an ``Issue`` carrying either
can still be serialised to a provider's structured-output schema.
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class BBox(BaseModel):
    """An axis-aligned box, in IMAGE pixels once it reaches a Report (vision grounding).

    Coordinates are finite and non-negative: ``allow_inf_nan=False`` rejects ``inf``/``nan`` at
    construction (``+inf`` would otherwise pass ``ge=0`` yet serialise to JSON ``null`` — a silent,
    non-round-trippable corruption of a model the contract promises is strict-schema-safe).
    """

    x: float = Field(ge=0, allow_inf_nan=False)
    y: float = Field(ge=0, allow_inf_nan=False)
    width: float = Field(ge=0, allow_inf_nan=False)
    height: float = Field(ge=0, allow_inf_nan=False)

    @property
    def x2(self) -> float:
        return self.x + self.width

    @property
    def y2(self) -> float:
        return self.y + self.height

    def scaled(self, factor: float) -> BBox:
        return BBox(x=self.x * factor, y=self.y * factor,
                    width=self.width * factor, height=self.height * factor)

    def translated(self, dx: float, dy: float) -> BBox:
        return BBox(x=self.x + dx, y=self.y + dy, width=self.width, height=self.height)


class Span(BaseModel):
    """A time interval in milliseconds (audio grounding). ``end_ms >= start_ms`` (enforced)."""

    start_ms: int = Field(ge=0, description="Inclusive start, milliseconds from the artifact start.")
    end_ms: int = Field(ge=0, description="Exclusive end, milliseconds from the artifact start.")

    @model_validator(mode="after")
    def _ordered(self) -> Span:
        # Enforce the documented invariant rather than silently clamping duration: an inverted span
        # is a producer bug, and a negative interval would mislead any consumer that trusts it.
        if self.end_ms < self.start_ms:
            raise ValueError(f"Span end_ms ({self.end_ms}) must be >= start_ms ({self.start_ms})")
        return self

    @property
    def duration_ms(self) -> int:
        return self.end_ms - self.start_ms
