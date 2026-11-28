"""Model adegan bertipe dengan urutan layer yang deterministik."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Any


@dataclass(frozen=True, slots=True)
class Transform:
    """Transformasi lokal instance dengan nilai efektif kontrak 1.0.0."""

    x: float = 0.0
    y: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 1.0
    rotation_deg: float = 0.0
    opacity: float = 1.0
    anchor_x: float = 0.5
    anchor_y: float = 0.5

    @classmethod
    def from_dict(cls, values: dict[str, Any] | None) -> "Transform":
        values = values or {}
        hasil = cls(
            x=float(values.get("x", 0)),
            y=float(values.get("y", 0)),
            scale_x=float(values.get("scale_x", 1)),
            scale_y=float(values.get("scale_y", 1)),
            rotation_deg=float(values.get("rotation_deg", 0)),
            opacity=float(values.get("opacity", 1)),
            anchor_x=float(values.get("anchor_x", 0.5)),
            anchor_y=float(values.get("anchor_y", 0.5)),
        )
        numerik = (
            hasil.x, hasil.y, hasil.scale_x, hasil.scale_y,
            hasil.rotation_deg, hasil.opacity, hasil.anchor_x, hasil.anchor_y,
        )
        if not all(isfinite(value) for value in numerik):
            raise ValueError("Transformasi adegan harus berisi angka finite.")
        if hasil.scale_x <= 0 or hasil.scale_y <= 0:
            raise ValueError("Skala transformasi adegan harus lebih besar dari nol.")
        if not 0 <= hasil.opacity <= 1:
            raise ValueError("Opacity transformasi adegan harus berada pada rentang 0 sampai 1.")
        if not 0 <= hasil.anchor_x <= 1 or not 0 <= hasil.anchor_y <= 1:
            raise ValueError("Anchor transformasi adegan harus berada pada rentang 0 sampai 1.")
        return hasil


@dataclass(frozen=True, slots=True)
class SceneInstance:
    """Pemakaian satu aset di dalam adegan; bukan definisi aset."""

    id: str
    asset_id: str
    layer: int
    transform: Transform

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "SceneInstance":
        return cls(
            id=values["id"],
            asset_id=values["asset"],
            layer=int(values["layer"]),
            transform=Transform.from_dict(values.get("transform")),
        )


@dataclass(frozen=True, slots=True)
class Scene:
    """Adegan dengan instance yang tetap terpisah dari definisi aset."""

    id: str
    duration_frames: int
    instances: tuple[SceneInstance, ...]

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "Scene":
        return cls(
            id=values["id"],
            duration_frames=int(values["duration_frames"]),
            instances=tuple(
                SceneInstance.from_dict(instance)
                for instance in values.get("instances", [])
            ),
        )

    def ordered_instances(self) -> tuple[SceneInstance, ...]:
        """Urutkan layer menaik dan pertahankan urutan JSON untuk layer setara."""
        return tuple(
            instance
            for _, instance in sorted(
                enumerate(self.instances),
                key=lambda item: (item[1].layer, item[0]),
            )
        )


def scene_transform_matrix(transform: Transform) -> tuple[float, float, float, float, float, float]:
    """Matriks instance untuk aset komposit tanpa pivot geometri tunggal.

    Untuk rig karakter, pivot bagian/root ditentukan oleh CharacterRig.
    Transformasi SceneInstance menjadi parent transform yang sama bagi
    renderer dan adapter Universal Anchor karakter.
    """
    from math import cos, radians, sin

    angle = radians(transform.rotation_deg)
    a = cos(angle) * transform.scale_x
    b = sin(angle) * transform.scale_x
    c = -sin(angle) * transform.scale_y
    d = cos(angle) * transform.scale_y
    return (a, b, c, d, transform.x, transform.y)
