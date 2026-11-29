"""Model data gerakan yang tervalidasi dan tidak bergantung pada renderer."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Any

PROPERTIES = frozenset({"x", "y", "rotation_deg", "scale_x", "scale_y", "opacity"})
INTERPOLATIONS = frozenset({"step", "linear", "ease_in", "ease_out", "ease_in_out"})


class MotionError(ValueError):
    """Kesalahan kontrak atau evaluasi gerakan."""


@dataclass(frozen=True, slots=True)
class Keyframe:
    frame: int
    value: float
    interpolation: str = "linear"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Keyframe":
        if set(data) - {"frame", "value", "interpolation"}:
            raise MotionError("Properti keyframe tidak dikenal.")
        frame = data.get("frame")
        value = data.get("value")
        interpolation = data.get("interpolation", "linear")
        if isinstance(frame, bool) or not isinstance(frame, int) or frame < 0:
            raise MotionError("Frame keyframe harus bilangan bulat non-negatif.")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
            raise MotionError("Nilai keyframe harus angka finite.")
        if interpolation not in INTERPOLATIONS:
            raise MotionError(f"Interpolasi tidak didukung: {interpolation}.")
        return cls(frame, float(value), interpolation)


@dataclass(frozen=True, slots=True)
class MotionTrack:
    target_instance: str
    property: str
    keyframes: tuple[Keyframe, ...]
    target_node: str | None = None
    priority: int = 0
    blend: str = "replace"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MotionTrack":
        allowed = {"target_instance", "target_node", "property", "priority", "blend", "keyframes"}
        if set(data) - allowed:
            raise MotionError("Properti track gerakan tidak dikenal.")
        target = data.get("target_instance")
        prop = data.get("property")
        frames = data.get("keyframes")
        if not isinstance(target, str) or not target.strip():
            raise MotionError("target_instance wajib berupa ID non-kosong.")
        target_node = data.get("target_node")
        if target_node is not None and (
            not isinstance(target_node, str) or not target_node.strip()
        ):
            raise MotionError("target_node harus berupa ID teks non-kosong.")
        if prop not in PROPERTIES:
            raise MotionError(f"Properti transformasi tidak didukung: {prop}.")
        if not isinstance(frames, list) or not frames:
            raise MotionError("Track wajib memiliki minimal satu keyframe.")
        keyframes = tuple(Keyframe.from_dict(item) for item in frames)
        times = [item.frame for item in keyframes]
        if times != sorted(times) or len(times) != len(set(times)):
            raise MotionError("Frame keyframe harus berurutan naik dan tidak boleh duplikat.")
        blend = data.get("blend", "replace")
        if blend not in {"replace", "add"}:
            raise MotionError("blend hanya mendukung replace atau add.")
        priority = data.get("priority", 0)
        if isinstance(priority, bool) or not isinstance(priority, int):
            raise MotionError("priority harus bilangan bulat.")
        if blend == "add" and prop in {"scale_x", "scale_y", "opacity"}:
            raise MotionError(
                "blend add hanya didukung untuk x, y, dan rotation_deg."
            )
        if prop in {"scale_x", "scale_y"} and blend == "replace" and any(item.value <= 0 for item in keyframes):
            raise MotionError("Nilai skala keyframe harus lebih besar dari nol.")
        if prop == "opacity" and any(not 0 <= item.value <= 1 for item in keyframes):
            raise MotionError("Opacity keyframe harus berada pada rentang 0 sampai 1.")
        return cls(target, prop, keyframes, target_node, priority, blend)


@dataclass(frozen=True, slots=True)
class Motion:
    id: str
    duration_frames: int
    tracks: tuple[MotionTrack, ...]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Motion":
        if set(data) - {"id", "duration_frames", "tracks"}:
            raise MotionError("Properti motion tidak dikenal.")
        motion_id = data.get("id")
        duration = data.get("duration_frames")
        tracks = data.get("tracks")
        if not isinstance(motion_id, str) or not motion_id.strip():
            raise MotionError("ID motion wajib berupa teks non-kosong.")
        if isinstance(duration, bool) or not isinstance(duration, int) or duration < 1:
            raise MotionError("duration_frames harus bilangan bulat positif.")
        if not isinstance(tracks, list) or not tracks:
            raise MotionError("Motion wajib memiliki minimal satu track.")
        parsed = tuple(MotionTrack.from_dict(item) for item in tracks)
        for track in parsed:
            if track.keyframes[-1].frame >= duration:
                raise MotionError(
                    f"Keyframe terakhir track {track.target_instance}.{track.property} "
                    "harus berada sebelum duration_frames."
                )
        return cls(motion_id, duration, parsed)
