"""Kurva interpolasi skalar yang murni dan terbatas."""

from __future__ import annotations

from math import isfinite

from video2d.motion.model import MotionError


def interpolate(start: float, end: float, progress: float, kind: str) -> float:
    """Interpolasi deterministik; progress dibatasi ke interval [0, 1]."""
    if not all(isfinite(value) for value in (start, end, progress)):
        raise MotionError("Input interpolasi harus finite.")
    if kind not in {"step", "linear", "ease_in", "ease_out", "ease_in_out"}:
        raise MotionError(f"Interpolasi tidak dikenal: {kind}.")
    t = min(1.0, max(0.0, progress))
    if kind == "step":
        factor = 0.0 if t < 1.0 else 1.0
    elif kind == "linear":
        factor = t
    elif kind == "ease_in":
        factor = t * t
    elif kind == "ease_out":
        factor = 1.0 - (1.0 - t) * (1.0 - t)
    else:
        factor = 3.0 * t * t - 2.0 * t * t * t
    result = start + (end - start) * factor
    if not isfinite(result):
        raise MotionError("Interpolasi menghasilkan nilai non-finite.")
    return result
