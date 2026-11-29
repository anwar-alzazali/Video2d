"""Emitter partikel deterministik berbasis frame absolut."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
import random
import re
from typing import Any


class ParticleError(ValueError):
    """Kesalahan definisi atau evaluasi partikel."""


BATAS_PARTIKEL = 1000
BATAS_UMUR_FRAME = 10000


def _angka(value: Any, label: str, *, minimum: float | None = None) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as error:
        raise ParticleError(f"{label} harus berupa angka finite.") from error
    if not isfinite(result) or (minimum is not None and result < minimum):
        raise ParticleError(f"{label} tidak valid.")
    return result


@dataclass(frozen=True, slots=True)
class ParticleState:
    """Keadaan satu partikel pada frame absolut."""

    index: int
    x: float
    y: float
    opacity: float
    radius: float
    color: str


@dataclass(frozen=True, slots=True)
class ParticleEmitter:
    """Emitter satu-tembakan; seluruh partikel lahir pada frame nol."""

    id: str
    seed: int
    count: int
    x: float
    y: float
    velocity_x_min: float
    velocity_x_max: float
    velocity_y_min: float
    velocity_y_max: float
    lifetime_frames: int
    radius: float
    color: str

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "ParticleEmitter":
        try:
            emitter_id = values["id"]
            seed = values["seed"]
            count = values["count"]
            lifetime = values["lifetime_frames"]
        except KeyError as error:
            raise ParticleError(f"Properti emitter tidak ditemukan: {error}") from error
        if not isinstance(emitter_id, str) or not emitter_id.strip():
            raise ParticleError("ID emitter wajib berupa teks yang tidak kosong.")
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise ParticleError("Seed emitter harus berupa integer.")
        if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= BATAS_PARTIKEL:
            raise ParticleError(f"Jumlah partikel harus integer 1 sampai {BATAS_PARTIKEL}.")
        if isinstance(lifetime, bool) or not isinstance(lifetime, int) or not 1 <= lifetime <= BATAS_UMUR_FRAME:
            raise ParticleError(f"Umur partikel harus integer 1 sampai {BATAS_UMUR_FRAME} frame.")
        vx_min = _angka(values.get("velocity_x_min", 0), "Kecepatan X minimum")
        vx_max = _angka(values.get("velocity_x_max", 0), "Kecepatan X maksimum")
        vy_min = _angka(values.get("velocity_y_min", 0), "Kecepatan Y minimum")
        vy_max = _angka(values.get("velocity_y_max", 0), "Kecepatan Y maksimum")
        if vx_min > vx_max or vy_min > vy_max:
            raise ParticleError("Batas minimum kecepatan tidak boleh melebihi batas maksimum.")
        color = values.get("color", "#ffffff")
        if not isinstance(color, str) or re.fullmatch(r"#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?", color) is None:
            raise ParticleError("Warna partikel harus berupa HEX #RRGGBB atau #RRGGBBAA.")
        return cls(
            id=emitter_id, seed=seed, count=count,
            x=_angka(values.get("x", 0), "Posisi X"),
            y=_angka(values.get("y", 0), "Posisi Y"),
            velocity_x_min=vx_min, velocity_x_max=vx_max,
            velocity_y_min=vy_min, velocity_y_max=vy_max,
            lifetime_frames=lifetime,
            radius=_angka(values.get("radius", 2), "Radius partikel", minimum=0.1),
            color=color,
        )

    def evaluate(self, frame: int) -> tuple[ParticleState, ...]:
        """Hitung seluruh partikel langsung dari seed dan frame, tanpa akumulasi."""
        if isinstance(frame, bool) or not isinstance(frame, int) or frame < 0:
            raise ParticleError("Frame partikel harus integer non-negatif.")
        if frame >= self.lifetime_frames:
            return ()
        rng = random.Random(self.seed)
        usia = frame
        opacity = max(0.0, 1.0 - usia / self.lifetime_frames)
        states = []
        for index in range(self.count):
            vx = rng.uniform(self.velocity_x_min, self.velocity_x_max)
            vy = rng.uniform(self.velocity_y_min, self.velocity_y_max)
            states.append(ParticleState(
                index=index,
                x=self.x + vx * frame,
                y=self.y + vy * frame,
                opacity=opacity,
                radius=self.radius,
                color=self.color,
            ))
        return tuple(states)
