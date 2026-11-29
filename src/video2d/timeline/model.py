"""Model Timeline proyek dan pemetaan waktu adegan yang deterministik."""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from fractions import Fraction
from typing import Any

FRAME_RATES = frozenset({24, 25, 30, 48, 50, 60})


class TimelineError(ValueError):
    """Kesalahan kontrak waktu, rentang frame, atau transisi."""


def _integer(value: Any, label: str, *, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise TimelineError(f"{label} harus integer minimal {minimum}.")
    return value


def _seconds_decimal(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise TimelineError("Waktu detik harus berupa angka finite non-negatif.")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as error:
        raise TimelineError("Waktu detik tidak valid.") from error
    if not result.is_finite() or result < 0:
        raise TimelineError("Waktu detik harus finite dan non-negatif.")
    return result


@dataclass(frozen=True, slots=True)
class SceneSpan:
    """Rentang adegan pada sumbu frame proyek: [start_frame, end_frame)."""

    scene_id: str
    order: int
    start_frame: int
    duration_frames: int

    def __post_init__(self) -> None:
        if not isinstance(self.scene_id, str) or not self.scene_id.strip():
            raise TimelineError("ID adegan Timeline wajib berupa teks non-kosong.")
        _integer(self.order, "Urutan adegan")
        _integer(self.start_frame, "Frame awal adegan")
        _integer(self.duration_frames, "Durasi adegan", minimum=1)

    @property
    def end_frame(self) -> int:
        return self.start_frame + self.duration_frames


@dataclass(frozen=True, slots=True)
class ScenePosition:
    """Posisi hasil pemetaan frame proyek ke satu adegan."""

    scene_id: str
    scene_order: int
    project_frame: int
    scene_frame: int
    scene_start_frame: int
    scene_end_frame: int
    fps: int

    @property
    def project_time(self) -> Fraction:
        return Fraction(self.project_frame, self.fps)

    @property
    def scene_time(self) -> Fraction:
        return Fraction(self.scene_frame, self.fps)


@dataclass(frozen=True, slots=True)
class Transition:
    """Metadata transisi antaradegan; tidak menjalankan efek visual."""

    id: str
    from_scene_id: str
    to_scene_id: str
    start_frame: int
    end_frame: int

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise TimelineError("ID transisi wajib berupa teks non-kosong.")
        if not isinstance(self.from_scene_id, str) or not self.from_scene_id.strip():
            raise TimelineError("from_scene_id transisi wajib diisi.")
        if not isinstance(self.to_scene_id, str) or not self.to_scene_id.strip():
            raise TimelineError("to_scene_id transisi wajib diisi.")
        _integer(self.start_frame, "Frame awal transisi")
        _integer(self.end_frame, "Frame akhir transisi", minimum=1)
        if self.end_frame <= self.start_frame:
            raise TimelineError("Frame akhir transisi harus lebih besar dari frame awal.")

    @property
    def duration_frames(self) -> int:
        return self.end_frame - self.start_frame

    @classmethod
    def from_dict(cls, values: Mapping[str, Any]) -> "Transition":
        allowed = {"id", "from_scene_id", "to_scene_id", "start_frame", "end_frame"}
        if set(values) - allowed:
            raise TimelineError("Properti transisi tidak dikenal.")
        try:
            return cls(
                id=values["id"],
                from_scene_id=values["from_scene_id"],
                to_scene_id=values["to_scene_id"],
                start_frame=values["start_frame"],
                end_frame=values["end_frame"],
            )
        except KeyError as error:
            raise TimelineError(f"Properti transisi tidak ditemukan: {error.args[0]}.") from error


@dataclass(frozen=True, slots=True)
class ProjectTimeline:
    """Sumber waktu tunggal proyek; seluruh rentang frame bersifat setengah terbuka."""

    fps: int
    scenes: tuple[SceneSpan, ...]
    project_id: str | None = None

    def __post_init__(self) -> None:
        if self.project_id is not None and (
            not isinstance(self.project_id, str) or not self.project_id.strip()
        ):
            raise TimelineError("ID proyek harus berupa teks non-kosong bila diisi.")
        if isinstance(self.fps, bool) or not isinstance(self.fps, int) or self.fps not in FRAME_RATES:
            raise TimelineError(f"FPS tidak didukung: {self.fps}. Pilihan: {sorted(FRAME_RATES)}.")
        if not self.scenes:
            raise TimelineError("Timeline proyek wajib memiliki minimal satu adegan.")
        ids = [scene.scene_id for scene in self.scenes]
        if len(ids) != len(set(ids)):
            raise TimelineError("ID adegan pada Timeline tidak boleh duplikat.")
        cursor = 0
        for order, scene in enumerate(self.scenes):
            if scene.order != order:
                raise TimelineError("Urutan SceneSpan harus berurutan mulai dari nol.")
            if scene.start_frame != cursor:
                raise TimelineError("Rentang adegan harus berurutan tanpa celah atau tumpang tindih.")
            cursor = scene.end_frame

    @classmethod
    def from_scenes(
        cls, fps: int, scenes: Iterable[Any], *, project_id: str | None = None,
    ) -> "ProjectTimeline":
        """Bangun rentang dari urutan Scene atau mapping data adegan."""
        spans = []
        cursor = 0
        for order, scene in enumerate(scenes):
            if isinstance(scene, Mapping):
                scene_id = scene.get("id")
                duration = scene.get("duration_frames")
            else:
                scene_id = getattr(scene, "id", None)
                duration = getattr(scene, "duration_frames", None)
            _integer(duration, f"duration_frames adegan urutan {order}", minimum=1)
            span = SceneSpan(scene_id, order, cursor, duration)
            spans.append(span)
            cursor = span.end_frame
        return cls(fps=fps, scenes=tuple(spans), project_id=project_id)

    @classmethod
    def from_project(
        cls, project: Mapping[str, Any], *, project_id: str | None = None,
    ) -> "ProjectTimeline":
        """Bangun Timeline dari mapping proyek tanpa memperluas JSON Schema."""
        if not isinstance(project, Mapping):
            raise TimelineError("Data proyek harus berupa mapping.")
        settings = project.get("project")
        scenes = project.get("scenes")
        if not isinstance(settings, Mapping):
            raise TimelineError("Bagian project wajib berupa mapping.")
        if "fps" not in settings:
            raise TimelineError("Frame rate project.fps wajib diisi.")
        if not isinstance(scenes, (list, tuple)):
            raise TimelineError("Daftar scenes proyek wajib berupa array.")
        return cls.from_scenes(settings["fps"], scenes, project_id=project_id)

    @property
    def total_frames(self) -> int:
        return self.scenes[-1].end_frame

    @property
    def duration_seconds(self) -> Fraction:
        return Fraction(self.total_frames, self.fps)

    def frame_to_seconds(self, frame: int) -> Fraction:
        """Konversi frame proyek ke detik eksak tanpa float atau akumulasi."""
        _integer(frame, "Frame proyek")
        if frame > self.total_frames:
            raise TimelineError("Frame proyek berada setelah batas akhir Timeline.")
        return Fraction(frame, self.fps)

    def seconds_to_frame(self, seconds: int | float | Decimal) -> int:
        """Konversi detik absolut ke frame dengan pembulatan half-up yang tetap."""
        value = _seconds_decimal(seconds)
        frame = int((value * self.fps).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        if frame > self.total_frames:
            raise TimelineError("Waktu berada setelah durasi proyek.")
        return frame

    def frame_to_sample(self, frame: int, sample_rate: int) -> int:
        """Peta batas frame absolut ke sampel dengan half-up tanpa akumulasi."""
        _integer(frame, "Frame proyek")
        _integer(sample_rate, "Sample rate", minimum=1)
        if frame > self.total_frames:
            raise TimelineError("Frame proyek berada setelah batas akhir Timeline.")
        numerator = frame * sample_rate
        return (2 * numerator + self.fps) // (2 * self.fps)

    def seconds_to_sample(self, seconds: int | float | Decimal, sample_rate: int) -> int:
        """Peta waktu absolut ke sampel dengan desimal eksak dan half-up."""
        value = _seconds_decimal(seconds)
        _integer(sample_rate, "Sample rate", minimum=1)
        return int((value * sample_rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

    def scene_span(self, scene_id: str) -> SceneSpan:
        for scene in self.scenes:
            if scene.scene_id == scene_id:
                return scene
        raise TimelineError(f"Adegan tidak ditemukan pada Timeline: {scene_id}.")

    def scene_frame_to_project_frame(self, scene_id: str, scene_frame: int) -> int:
        """Peta frame lokal adegan ke frame absolut proyek."""
        span = self.scene_span(scene_id)
        _integer(scene_frame, "Frame lokal adegan")
        if scene_frame >= span.duration_frames:
            raise TimelineError(
                f"Frame lokal {scene_frame} di luar adegan '{scene_id}' "
                f"(rentang 0..{span.duration_frames - 1})."
            )
        return span.start_frame + scene_frame

    def locate_frame(self, project_frame: int) -> ScenePosition:
        """Cari adegan pemilik frame secara langsung tanpa memutar frame sebelumnya."""
        _integer(project_frame, "Frame proyek")
        if project_frame >= self.total_frames:
            raise TimelineError(f"Frame proyek {project_frame} di luar rentang [0, {self.total_frames}).")
        index = bisect_right(self.scenes, project_frame, key=lambda scene: scene.start_frame) - 1
        span = self.scenes[index]
        return ScenePosition(
            scene_id=span.scene_id,
            scene_order=span.order,
            project_frame=project_frame,
            scene_frame=project_frame - span.start_frame,
            scene_start_frame=span.start_frame,
            scene_end_frame=span.end_frame,
            fps=self.fps,
        )

    def locate_seconds(self, seconds: int | float | Decimal) -> ScenePosition:
        """Peta waktu proyek absolut ke frame terdekat dengan aturan half-up."""
        return self.locate_frame(self.seconds_to_frame(seconds))

    def validate_transition(self, transition: Transition) -> None:
        """Pastikan transisi menghubungkan dua adegan berurutan dan melintasi batasnya."""
        if not isinstance(transition, Transition):
            raise TimelineError("Transisi harus berupa model Transition.")
        source = self.scene_span(transition.from_scene_id)
        target = self.scene_span(transition.to_scene_id)
        if target.order != source.order + 1:
            raise TimelineError("Transisi hanya boleh menghubungkan adegan yang berurutan.")
        boundary = source.end_frame
        if not (transition.start_frame < boundary < transition.end_frame):
            raise TimelineError("Rentang transisi harus melintasi batas kedua adegan.")
        if transition.start_frame < source.start_frame or transition.end_frame > target.end_frame:
            raise TimelineError("Rentang transisi keluar dari rentang adegan yang terhubung.")
