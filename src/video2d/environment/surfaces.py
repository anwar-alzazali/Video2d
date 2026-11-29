"""Kontrak permukaan pijakan dalam ruang lokal Environment."""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot, isfinite
from typing import Any, Mapping

from video2d.titik_kait import Affine2D, UniversalAnchorError


class SurfaceError(ValueError):
    """Kesalahan definisi atau evaluasi permukaan lingkungan."""


def _point(value: Any, label: str) -> tuple[float, float]:
    if not isinstance(value, Mapping) or set(value) != {"x", "y"}:
        raise SurfaceError(f"{label} harus berupa objek dengan x dan y.")
    try:
        x, y = float(value["x"]), float(value["y"])
    except (TypeError, ValueError) as error:
        raise SurfaceError(f"Koordinat {label} harus berupa angka.") from error
    if not isfinite(x) or not isfinite(y):
        raise SurfaceError(f"Koordinat {label} harus finite.")
    return x, y


@dataclass(frozen=True, slots=True)
class EnvironmentSurface:
    """Satu segmen permukaan pijakan pada koordinat lokal aset lingkungan.

    Segmen berarah dari start ke end. ID stabil, tag, dan kategori kompatibilitas
    dipakai oleh pemanggil untuk memilih jenis kontak; modul ini tidak memilih
    karakter atau menjalankan solver IK.
    """

    id: str
    start: tuple[float, float]
    end: tuple[float, float]
    tags: tuple[str, ...] = ("contact", "support")
    compatibility: tuple[str, ...] = ("support",)

    @classmethod
    def from_dict(cls, values: Mapping[str, Any]) -> "EnvironmentSurface":
        if not isinstance(values, Mapping):
            raise SurfaceError("Definisi permukaan harus berupa objek.")
        identifier = values.get("id")
        if not isinstance(identifier, str) or not identifier.strip():
            raise SurfaceError("ID permukaan wajib berupa teks non-kosong.")
        raw_tags = values.get("tags", ["contact", "support"])
        raw_compatibility = values.get("compatibility", ["support"])
        if not isinstance(raw_tags, list) or not all(
            isinstance(item, str) and item.strip() for item in raw_tags
        ):
            raise SurfaceError("tags permukaan harus berupa daftar teks non-kosong.")
        if not isinstance(raw_compatibility, list) or not all(
            isinstance(item, str) and item.strip() for item in raw_compatibility
        ):
            raise SurfaceError("compatibility permukaan harus berupa daftar teks non-kosong.")
        if len(set(raw_tags)) != len(raw_tags) or len(set(raw_compatibility)) != len(raw_compatibility):
            raise SurfaceError("Tag dan kompatibilitas permukaan tidak boleh duplikat.")
        start = _point(values.get("start"), "start")
        end = _point(values.get("end"), "end")
        if hypot(end[0] - start[0], end[1] - start[1]) <= 1e-9:
            raise SurfaceError("Permukaan harus memiliki panjang positif.")
        return cls(identifier, start, end, tuple(raw_tags), tuple(raw_compatibility))


@dataclass(frozen=True, slots=True)
class ResolvedEnvironmentSurface:
    """Segmen permukaan setelah transformasi affine ke ruang dunia."""

    id: str
    start: tuple[float, float]
    end: tuple[float, float]
    tags: tuple[str, ...]
    compatibility: tuple[str, ...]

    def height_at(self, x: float) -> float | None:
        """Tinggi Y pada X dunia; None bila X di luar segmen atau segmen vertikal."""
        x = float(x)
        if not isfinite(x):
            raise SurfaceError("Koordinat X pencarian harus finite.")
        x1, y1 = self.start
        x2, y2 = self.end
        if abs(x2 - x1) <= 1e-9:
            return None
        minimum, maximum = sorted((x1, x2))
        if x < minimum - 1e-9 or x > maximum + 1e-9:
            return None
        ratio = (x - x1) / (x2 - x1)
        return y1 + ratio * (y2 - y1)

    @property
    def normal(self) -> tuple[float, float]:
        """Normal satuan menghadap ke atas pada koordinat layar (Y ke bawah)."""
        dx = self.end[0] - self.start[0]
        dy = self.end[1] - self.start[1]
        length = hypot(dx, dy)
        candidates = ((dy / length, -dx / length), (-dy / length, dx / length))
        return min(candidates, key=lambda value: value[1])


def resolve_environment_surface(
    surface: EnvironmentSurface,
    world_matrix: Affine2D,
) -> ResolvedEnvironmentSurface:
    """Transformasikan kedua ujung segmen dengan matriks dunia instance."""
    try:
        if len(world_matrix) != 6 or not all(isfinite(float(v)) for v in world_matrix):
            raise SurfaceError("Matriks permukaan harus enam angka finite.")
        a, b, c, d, tx, ty = world_matrix
        if abs(a * d - b * c) < 1e-12:
            raise SurfaceError("Matriks permukaan tidak boleh singular.")

        def apply(point: tuple[float, float]) -> tuple[float, float]:
            x, y = point
            result = (a * x + c * y + tx, b * x + d * y + ty)
            if not all(isfinite(value) for value in result):
                raise SurfaceError("Transformasi permukaan menghasilkan koordinat non-finite.")
            return result

        start, end = apply(surface.start), apply(surface.end)
        if hypot(end[0] - start[0], end[1] - start[1]) <= 1e-9:
            raise SurfaceError("Transformasi menghasilkan permukaan degenerat.")
        return ResolvedEnvironmentSurface(
            surface.id, start, end, surface.tags, surface.compatibility
        )
    except (TypeError, ValueError) as error:
        if isinstance(error, SurfaceError):
            raise
        raise SurfaceError(f"Transformasi permukaan tidak valid: {error}") from error
