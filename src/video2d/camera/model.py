"""Model kamera ortografis 2D dan proyeksi dunia-ke-viewport."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


class CameraError(ValueError):
    """Kesalahan konfigurasi atau proyeksi kamera."""


@dataclass(frozen=True, slots=True)
class Camera:
    """Kamera ortografis tanpa rotasi; tidak memutasi transformasi dunia."""

    center_x: float
    center_y: float
    zoom: float = 1.0

    def __post_init__(self) -> None:
        values = (self.center_x, self.center_y, self.zoom)
        if not all(isfinite(value) for value in values):
            raise CameraError("Nilai kamera harus berupa angka finite.")
        if self.zoom <= 0:
            raise CameraError("Zoom kamera harus lebih besar dari nol.")

    def world_to_view(
        self, x: float, y: float, viewport_width: int, viewport_height: int,
    ) -> tuple[float, float]:
        """Proyeksikan titik dunia ke koordinat viewport."""
        _viewport(viewport_width, viewport_height)
        if not isfinite(x) or not isfinite(y):
            raise CameraError("Titik dunia harus berisi angka finite.")
        return (
            (x - self.center_x) * self.zoom + viewport_width / 2,
            (y - self.center_y) * self.zoom + viewport_height / 2,
        )

    def matrix(
        self, viewport_width: int, viewport_height: int,
    ) -> tuple[float, float, float, float, float, float]:
        """Matriks affine (a,b,c,d,tx,ty) sesuai kontrak backend Skia."""
        _viewport(viewport_width, viewport_height)
        return (
            self.zoom, 0.0, 0.0, self.zoom,
            viewport_width / 2 - self.zoom * self.center_x,
            viewport_height / 2 - self.zoom * self.center_y,
        )


def _viewport(width: int, height: int) -> None:
    if (
        isinstance(width, bool) or isinstance(height, bool)
        or not isinstance(width, int) or not isinstance(height, int)
        or width <= 0 or height <= 0
    ):
        raise CameraError("Ukuran viewport harus berupa integer positif.")
