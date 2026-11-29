"""Model efek visual deterministik, terpisah dari backend rendering."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
import re
from typing import Any


class EffectsError(ValueError):
    """Kesalahan definisi atau evaluasi parameter efek."""


def _teks(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise EffectsError(f"{label} wajib berupa teks yang tidak kosong.")
    return value


def _angka(value: Any, label: str, *, minimum: float | None = None) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as error:
        raise EffectsError(f"{label} harus berupa angka finite.") from error
    if not isfinite(result):
        raise EffectsError(f"{label} harus berupa angka finite.")
    if minimum is not None and result < minimum:
        raise EffectsError(f"{label} tidak boleh kurang dari {minimum}.")
    return result


@dataclass(frozen=True, slots=True)
class ShadowEffect:
    """Bayangan berbasis siluet instance sumber."""

    offset_x: float = 0.0
    offset_y: float = 0.0
    blur_radius: float = 0.0
    color: str = "#000000"
    opacity: float = 0.5

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "ShadowEffect":
        result = cls(
            offset_x=_angka(values.get("offset_x", 0), "Offset X bayangan"),
            offset_y=_angka(values.get("offset_y", 0), "Offset Y bayangan"),
            blur_radius=_angka(values.get("blur_radius", 0), "Radius blur bayangan", minimum=0),
            color=_teks(values.get("color", "#000000"), "Warna bayangan"),
            opacity=_angka(values.get("opacity", 0.5), "Opacity bayangan", minimum=0),
        )
        if result.opacity > 1:
            raise EffectsError("Opacity bayangan harus berada pada rentang 0 sampai 1.")
        if re.fullmatch(r"#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?", result.color) is None:
            raise EffectsError("Warna bayangan harus berupa HEX #RRGGBB atau #RRGGBBAA.")
        return result


@dataclass(frozen=True, slots=True)
class MaskEffect:
    """Mask gambar yang diselesaikan melalui AssetRegistry."""

    asset_id: str
    mode: str = "alpha"

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "MaskEffect":
        asset_id = _teks(values.get("asset"), "ID aset mask")
        mode = values.get("mode", "alpha")
        if not isinstance(mode, str) or mode not in {"alpha", "inverse_alpha"}:
            raise EffectsError(
                "Mode mask harus alpha atau inverse_alpha."
            )
        return cls(asset_id=asset_id, mode=mode)


@dataclass(frozen=True, slots=True)
class EffectsDefinition:
    """Kumpulan parameter efek yang dapat dipakai ulang."""

    id: str
    shadow: ShadowEffect | None = None
    mask: MaskEffect | None = None

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "EffectsDefinition":
        effect_id = _teks(values.get("id"), "ID definisi efek")
        shadow_data = values.get("shadow")
        mask_data = values.get("mask")
        if shadow_data is None and mask_data is None:
            raise EffectsError("Definisi efek wajib memiliki bayangan atau mask.")
        return cls(
            id=effect_id,
            shadow=ShadowEffect.from_dict(shadow_data) if shadow_data is not None else None,
            mask=MaskEffect.from_dict(mask_data) if mask_data is not None else None,
        )


@dataclass(frozen=True, slots=True)
class EffectsInstance:
    """Penerapan definisi efek pada satu instance Scene."""

    id: str
    definition_id: str
    target_instance_id: str

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "EffectsInstance":
        return cls(
            id=_teks(values.get("id"), "ID instance efek"),
            definition_id=_teks(values.get("effects"), "ID definisi efek"),
            target_instance_id=_teks(values.get("target"), "ID target efek"),
        )


def validate_effects(
    definition: EffectsDefinition,
    instance: EffectsInstance,
    asset_registry,
) -> None:
    """Validasi referensi mask; resolusi ID aset tetap milik AssetRegistry."""
    if definition.id != instance.definition_id:
        raise EffectsError(
            f"Instance efek '{instance.id}' menunjuk '{instance.definition_id}', "
            f"bukan definisi '{definition.id}'."
        )
    if definition.mask is not None:
        from video2d.assets import AssetError

        try:
            asset = asset_registry.get(definition.mask.asset_id)
        except AssetError as error:
            raise EffectsError(
                f"Aset mask tidak terdaftar: {definition.mask.asset_id}"
            ) from error
        if asset.type == "rig":
            raise EffectsError("Mask hanya mendukung aset vector atau raster.")
