"""Model lingkungan statis dan parameter kedalaman tampilan."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Any

from video2d.scene import SceneInstance, Transform
from video2d.assets import AssetError, AssetRegistry


class EnvironmentError(ValueError):
    """Kesalahan definisi atau instansiasi lingkungan."""


def _identifier(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise EnvironmentError(f"{label} wajib berupa ID teks yang tidak kosong.")
    return value


def _finite(value: Any, label: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as error:
        raise EnvironmentError(f"{label} harus berupa angka finite.") from error
    if not isfinite(result):
        raise EnvironmentError(f"{label} harus berupa angka finite.")
    return result


@dataclass(frozen=True, slots=True)
class EnvironmentPlane:
    """Bidang lingkungan; depth_factor 0 diam terhadap translasi kamera, 1 ikut penuh."""

    id: str
    asset_id: str
    layer: int
    transform: Transform
    depth_factor: float = 1.0

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "EnvironmentPlane":
        try:
            plane_id = _identifier(values["id"], "ID bidang")
            asset_id = _identifier(values["asset"], "ID aset bidang")
            layer = values["layer"]
            if isinstance(layer, bool) or not isinstance(layer, int):
                raise EnvironmentError("Layer bidang lingkungan harus berupa integer.")
            depth_factor = _finite(values.get("depth_factor", 1.0), "Faktor kedalaman bidang")
            if not 0 <= depth_factor <= 1:
                raise EnvironmentError("Faktor kedalaman bidang harus berada pada rentang 0 sampai 1.")
            return cls(
                id=plane_id, asset_id=asset_id, layer=layer,
                transform=Transform.from_dict(values.get("transform")),
                depth_factor=depth_factor,
            )
        except KeyError as error:
            raise EnvironmentError(f"Properti bidang lingkungan tidak ditemukan: {error}") from error
        except (TypeError, ValueError) as error:
            if isinstance(error, EnvironmentError):
                raise
            raise EnvironmentError(f"Bidang lingkungan tidak valid: {error}") from error


@dataclass(frozen=True, slots=True)
class EnvironmentDefinition:
    """Definisi lingkungan yang dapat dipakai oleh banyak instance."""

    id: str
    planes: tuple[EnvironmentPlane, ...]

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "EnvironmentDefinition":
        try:
            definition_id = _identifier(values["id"], "ID definisi lingkungan")
            raw_planes = values["planes"]
            if not isinstance(raw_planes, list) or not raw_planes:
                raise EnvironmentError("Lingkungan wajib memiliki minimal satu bidang.")
            planes = tuple(EnvironmentPlane.from_dict(item) for item in raw_planes)
            ids = [plane.id for plane in planes]
            if len(ids) != len(set(ids)):
                raise EnvironmentError(f"ID bidang duplikat pada lingkungan '{definition_id}'.")
            return cls(definition_id, planes)
        except KeyError as error:
            raise EnvironmentError(f"Properti definisi lingkungan tidak ditemukan: {error}") from error


@dataclass(frozen=True, slots=True)
class EnvironmentInstance:
    """Penempatan definisi lingkungan; tidak mengubah definisi atau aset sumber."""

    id: str
    definition_id: str
    x: float = 0.0
    y: float = 0.0
    opacity: float = 1.0

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "EnvironmentInstance":
        try:
            result = cls(
                id=_identifier(values["id"], "ID instance lingkungan"),
                definition_id=_identifier(values["environment"], "ID definisi lingkungan"),
                x=_finite(values.get("x", 0), "Posisi X lingkungan"),
                y=_finite(values.get("y", 0), "Posisi Y lingkungan"),
                opacity=_finite(values.get("opacity", 1), "Opacity lingkungan"),
            )
        except KeyError as error:
            raise EnvironmentError(f"Properti instance lingkungan tidak ditemukan: {error}") from error
        if not 0 <= result.opacity <= 1:
            raise EnvironmentError("Opacity lingkungan harus berada pada rentang 0 sampai 1.")
        return result


def environment_scene_instances(
    definition: EnvironmentDefinition,
    instance: EnvironmentInstance,
    registry: AssetRegistry,
) -> tuple[SceneInstance, ...]:
    """Adaptasi bidang lingkungan ke SceneInstance tanpa mengambil alih resolusi aset."""
    if definition.id != instance.definition_id:
        raise EnvironmentError(
            f"Instance '{instance.id}' menunjuk '{instance.definition_id}', "
            f"bukan definisi '{definition.id}'."
        )
    result = []
    for plane in definition.planes:
        try:
            asset = registry.get(plane.asset_id)
        except AssetError as error:
            raise EnvironmentError(
                f"Bidang '{plane.id}' merujuk aset yang tidak terdaftar: {plane.asset_id}"
            ) from error
        if asset.type == "rig":
            raise EnvironmentError(
                f"Bidang lingkungan '{plane.id}' hanya mendukung aset vector atau raster."
            )
        transform = plane.transform
        result.append(SceneInstance(
            id=f"{instance.id}.{plane.id}", asset_id=plane.asset_id, layer=plane.layer,
            transform=Transform(
                x=transform.x + instance.x, y=transform.y + instance.y,
                scale_x=transform.scale_x, scale_y=transform.scale_y,
                rotation_deg=transform.rotation_deg,
                opacity=transform.opacity * instance.opacity,
                anchor_x=transform.anchor_x, anchor_y=transform.anchor_y,
            ),
        ))
    return tuple(result)
