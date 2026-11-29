"""Penyusunan frame proyek berdasarkan Timeline dan renderer Skia."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image

from video2d.rendering import render_scene
from video2d.timeline import ProjectTimeline, TimelineError
from video2d.validation import validate_project


class FrameSequenceError(ValueError):
    """Kesalahan spesifikasi atau evaluasi urutan frame proyek."""


@dataclass(frozen=True, slots=True)
class RenderedFrame:
    """Satu frame hasil render dengan identitas waktu proyek dan adegan."""

    project_frame: int
    scene_id: str
    scene_frame: int
    image: Image.Image


@dataclass(frozen=True, slots=True)
class FrameSequence:
    """Urutan frame proyek yang dapat diiterasi ulang secara deterministik.

    Frame proyek dipetakan melalui ProjectTimeline. Renderer hanya menerima
    frame lokal adegan; frame proyek tidak diteruskan sebagai frame Motion.
    """

    project: dict[str, Any]
    project_root: Path
    timeline: ProjectTimeline
    _scenes: tuple[dict[str, Any], ...]

    @classmethod
    def from_project(
        cls, project: Mapping[str, Any], project_root: str | Path,
    ) -> "FrameSequence":
        if not isinstance(project, Mapping):
            raise FrameSequenceError("Spesifikasi proyek harus berupa objek.")
        data = deepcopy(dict(project))
        errors = validate_project(data)
        if errors:
            raise FrameSequenceError(
                "Spesifikasi proyek tidak valid:\n- " + "\n- ".join(errors)
            )
        root = Path(project_root).expanduser().resolve()
        if not root.is_dir():
            raise FrameSequenceError(f"Direktori root proyek tidak ditemukan: {root}")
        try:
            timeline = ProjectTimeline.from_project(data)
        except (KeyError, TypeError, TimelineError) as error:
            raise FrameSequenceError(f"Timeline proyek tidak valid: {error}") from error
        return cls(
            project=data,
            project_root=root,
            timeline=timeline,
            _scenes=tuple(data["scenes"]),
        )

    @property
    def fps(self) -> int:
        return self.timeline.fps

    @property
    def width(self) -> int:
        return int(self.project["project"]["width"])

    @property
    def height(self) -> int:
        return int(self.project["project"]["height"])

    @property
    def total_frames(self) -> int:
        return self.timeline.total_frames

    def __len__(self) -> int:
        return self.total_frames

    def iter_frames(self) -> Iterator[RenderedFrame]:
        """Render frame satu per satu; tidak menyimpan seluruh urutan di memori."""
        scenes_by_id = {scene["id"]: scene for scene in self._scenes}
        asset_cache = {}
        try:
            for project_frame in range(self.total_frames):
                position = self.timeline.locate_frame(project_frame)
                scene = scenes_by_id[position.scene_id]
                image = render_scene(
                    self.project,
                    scene,
                    self.project_root,
                    frame=position.scene_frame,
                    particle_frame=position.scene_frame,
                    asset_cache=asset_cache,
                )
                if image.size != (self.width, self.height):
                    raise FrameSequenceError(
                        f"Ukuran frame {project_frame} tidak sesuai kanvas proyek: "
                        f"{image.size}, diharapkan {(self.width, self.height)}."
                    )
                yield RenderedFrame(
                    project_frame=project_frame,
                    scene_id=position.scene_id,
                    scene_frame=position.scene_frame,
                    image=image,
                )
        finally:
            asset_cache.clear()

    def __iter__(self) -> Iterator[RenderedFrame]:
        return self.iter_frames()
