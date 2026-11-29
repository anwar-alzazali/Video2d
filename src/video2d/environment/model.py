"""Model lingkungan statis dan parameter kedalaman tampilan."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Any

from video2d.scene import SceneInstance, Transform
from video2d.assets import AssetError, AssetRegistry
from video2d.environment.surfaces import (
    EnvironmentSurface,
    ResolvedEnvironmentSurface,
    SurfaceError,
    resolve_environment_surface,
)
from video2d.scene import scene_transform_matrix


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
    surfaces: tuple[EnvironmentSurface, ...] = ()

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
            raw_surfaces = values.get("surfaces", [])
            if not isinstance(raw_surfaces, list):
                raise EnvironmentError("surfaces bidang harus berupa daftar.")
            try:
                surfaces = tuple(EnvironmentSurface.from_dict(item) for item in raw_surfaces)
            except SurfaceError as error:
                raise EnvironmentError(f"Permukaan bidang '{plane_id}' tidak valid: {error}") from error
            surface_ids = [surface.id for surface in surfaces]
            if len(surface_ids) != len(set(surface_ids)):
                raise EnvironmentError(f"ID permukaan duplikat pada bidang '{plane_id}'.")
            return cls(
                id=plane_id, asset_id=asset_id, layer=layer,
                transform=Transform.from_dict(values.get("transform")),
                depth_factor=depth_factor, surfaces=surfaces,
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


def environment_world_surfaces(
    definition: EnvironmentDefinition,
    instance: EnvironmentInstance,
    registry: AssetRegistry,
) -> tuple[ResolvedEnvironmentSurface, ...]:
    """Resolusi permukaan bidang ke ruang dunia memakai matriks render yang sama.

    Koordinat permukaan adalah piksel lokal aset dari sudut kiri-atas (0, 0).
    Transformasi berasal dari SceneInstance hasil adapter lingkungan; karena itu
    translasi instance, transformasi bidang, skala, dan rotasi tetap selaras
    dengan gambar yang dirender Skia.
    """
    scene_instances = {
        item.id.rsplit(".", 1)[-1]: item
        for item in environment_scene_instances(definition, instance, registry)
    }
    result: list[ResolvedEnvironmentSurface] = []
    for plane in definition.planes:
        scene_instance = scene_instances[plane.id]
        matrix = scene_transform_matrix(scene_instance.transform)
        for surface in plane.surfaces:
            try:
                resolved = resolve_environment_surface(surface, matrix)
            except SurfaceError as error:
                raise EnvironmentError(
                    f"Permukaan '{plane.id}.{surface.id}' gagal diresolusikan: {error}"
                ) from error
            result.append(ResolvedEnvironmentSurface(
                id=f"{instance.id}.{plane.id}.{resolved.id}",
                start=resolved.start,
                end=resolved.end,
                tags=resolved.tags,
                compatibility=resolved.compatibility,
            ))
    return tuple(result)
