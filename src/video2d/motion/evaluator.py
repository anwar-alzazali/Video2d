"""Evaluator motion berbasis frame absolut tanpa akumulasi state."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from video2d.motion.interpolation import interpolate
from video2d.motion.model import Motion, MotionError, MotionTrack


@dataclass(frozen=True, slots=True)
class EvaluatedTrack:
    target_instance: str
    target_node: str | None
    property: str
    value: float
    priority: int
    blend: str


@dataclass(frozen=True, slots=True)
class MotionFrame:
    frame: int
    tracks: tuple[EvaluatedTrack, ...]

    def by_target(self) -> dict[tuple[str, str | None], dict[str, float]]:
        """Kumpulkan properti; konflik diselesaikan secara eksplisit dan stabil."""
        grouped: dict[tuple[str, str | None], dict[str, float]] = {}
        ownership: dict[tuple[str, str | None, str], tuple[int, str]] = {}
        for item in self.tracks:
            key = (item.target_instance, item.target_node)
            owner = (*key, item.property)
            previous = ownership.get(owner)
            if previous is None or item.priority > previous[0]:
                grouped.setdefault(key, {})[item.property] = item.value
                ownership[owner] = (item.priority, item.blend)
            elif item.priority == previous[0]:
                raise MotionError(
                    f"Konflik kepemilikan properti {owner} pada prioritas {item.priority}."
                )
        return grouped


def evaluate_track(track: MotionTrack, frame: int) -> float:
    """Evaluasi track pada frame absolut; di luar rentang memakai nilai batas."""
    keys = track.keyframes
    if frame <= keys[0].frame:
        return keys[0].value
    if frame >= keys[-1].frame:
        return keys[-1].value
    for left, right in zip(keys, keys[1:]):
        if left.frame <= frame <= right.frame:
            span = right.frame - left.frame
            return interpolate(
                left.value, right.value, (frame - left.frame) / span,
                left.interpolation,
            )
    raise MotionError("Rentang keyframe tidak dapat dievaluasi.")


class MotionEvaluator:
    """Evaluator murni yang menghasilkan keadaan baru tanpa mengubah definisi."""

    def __init__(self, motions: tuple[Motion, ...] | list[Motion]) -> None:
        self.motions = tuple(motions)
        ids = [motion.id for motion in self.motions]
        if len(ids) != len(set(ids)):
            raise MotionError("ID motion duplikat.")
        self._validate_ownership()

    def _validate_ownership(self) -> None:
        # Track replace dengan prioritas sama tidak boleh memiliki properti yang sama.
        owners: dict[tuple[str, str | None, str, int], str] = {}
        for motion in self.motions:
            for track in motion.tracks:
                if track.blend == "replace":
                    key = (track.target_instance, track.target_node, track.property, track.priority)
                    if key in owners:
                        raise MotionError(
                            f"Konflik track replace pada {key}; motion "
                            f"'{owners[key]}' dan '{motion.id}'."
                        )
                    owners[key] = motion.id

    def evaluate(self, frame: int) -> MotionFrame:
        if isinstance(frame, bool) or not isinstance(frame, int) or frame < 0:
            raise MotionError("Frame evaluasi harus bilangan bulat non-negatif.")
        results = []
        for motion in self.motions:
            if frame >= motion.duration_frames:
                continue
            for track in motion.tracks:
                value = evaluate_track(track, frame)
                if not isfinite(value):
                    raise MotionError("Hasil gerakan harus finite.")
                results.append(EvaluatedTrack(
                    track.target_instance, track.target_node, track.property,
                    value, track.priority, track.blend,
                ))
        results.sort(key=lambda item: (
            item.target_instance, item.target_node or "", item.property,
            item.priority, item.value,
        ))
        return MotionFrame(frame, tuple(results))
