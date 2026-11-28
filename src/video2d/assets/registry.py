"""Registri aset, metadata geometri, dan resolver path lokal yang aman."""

from __future__ import annotations

import json
from dataclasses import dataclass
from math import isfinite
from pathlib import Path, PurePosixPath
from typing import Any

from video2d.titik_kait import AnchorDefinition, UniversalAnchorError


class AssetError(ValueError):
    """Kesalahan definisi, resolusi, atau ketersediaan aset."""


@dataclass(frozen=True, slots=True)
class AssetGeometry:
    """Batas, origin, dan pivot geometri dalam koordinat lokal piksel."""

    width: float
    height: float
    origin_x: float
    origin_y: float
    pivot_x: float
    pivot_y: float
    allow_external_pivot: bool = False
    external_pivot_reason: str | None = None


@dataclass(frozen=True, slots=True)
class AssetRecord:
    """Definisi aset terdaftar beserta lokasi dan metadata geometri."""

    id: str
    type: str
    source: str
    path: Path
    geometry: AssetGeometry | None = None
    anchors: tuple[AnchorDefinition, ...] = ()

    @property
    def anchor_sidecar_path(self) -> Path:
        """Path sidecar metadata yang menjadi bagian dari aset visual."""
        return self.path.with_name(self.path.name + ".anchors.json")


class AssetRegistry:
    """Satu sumber identitas aset untuk seluruh proyek."""

    def __init__(self, records: dict[str, AssetRecord], project_root: Path) -> None:
        self._records = dict(records)
        self._project_root = project_root

    @staticmethod
    def _load_anchor_metadata(asset_id: str, path: Path) -> tuple[AssetGeometry, tuple[AnchorDefinition, ...]]:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("asset_id") != asset_id:
                raise AssetError(
                    f"Metadata anchor {path.name} memiliki asset_id "
                    f"'{data.get('asset_id')}', seharusnya '{asset_id}'."
                )
            geometry = data["geometry"]
            pivot = geometry["pivot"]
            origin = geometry.get("origin", {"x": 0, "y": 0})
            izin_pivot_luar = geometry.get("allow_external_pivot", False)
            alasan_pivot_luar = geometry.get("external_pivot_reason")
            if not isinstance(izin_pivot_luar, bool):
                raise AssetError(
                    f"allow_external_pivot aset '{asset_id}' harus berupa boolean."
                )
            if alasan_pivot_luar is not None and not isinstance(alasan_pivot_luar, str):
                raise AssetError(
                    f"external_pivot_reason aset '{asset_id}' harus berupa teks."
                )
            bounds = AssetGeometry(
                width=float(geometry["width"]),
                height=float(geometry["height"]),
                origin_x=float(origin["x"]),
                origin_y=float(origin["y"]),
                pivot_x=float(pivot["x"]),
                pivot_y=float(pivot["y"]),
                allow_external_pivot=izin_pivot_luar,
                external_pivot_reason=alasan_pivot_luar,
            )
            numbers = (
                bounds.width, bounds.height, bounds.origin_x, bounds.origin_y,
                bounds.pivot_x, bounds.pivot_y,
            )
            if not all(isfinite(value) for value in numbers):
                raise AssetError(f"Geometri metadata anchor '{asset_id}' harus finite.")
            if bounds.width <= 0 or bounds.height <= 0:
                raise AssetError(f"Bounds geometri '{asset_id}' harus positif.")
            if not (0 <= bounds.origin_x <= bounds.width
                    and 0 <= bounds.origin_y <= bounds.height):
                raise AssetError(
                    f"origin aset '{asset_id}' di luar bounds "
                    f"(0, 0, {bounds.width}, {bounds.height})."
                )
            pivot_di_luar = not (
                0 <= bounds.pivot_x <= bounds.width
                and 0 <= bounds.pivot_y <= bounds.height
            )
            if pivot_di_luar and not (
                bounds.allow_external_pivot
                and bounds.external_pivot_reason
                and bounds.external_pivot_reason.strip()
            ):
                raise AssetError(
                    f"pivot aset '{asset_id}' di luar bounds; "
                    "pivot eksternal memerlukan allow_external_pivot dan alasan."
                )
            if bounds.allow_external_pivot and not (
                bounds.external_pivot_reason
                and bounds.external_pivot_reason.strip()
            ):
                raise AssetError(
                    f"pivot eksternal aset '{asset_id}' wajib memiliki alasan."
                )
            anchors = tuple(AnchorDefinition.from_dict(item) for item in data["anchors"])
            ids = [item.id for item in anchors]
            if len(ids) != len(set(ids)):
                raise AssetError(f"ID anchor duplikat pada aset '{asset_id}'.")
            for anchor in anchors:
                if not (0 <= anchor.x <= bounds.width and 0 <= anchor.y <= bounds.height):
                    raise AssetError(
                        f"Anchor '{asset_id}.{anchor.id}' di luar bounds geometri."
                    )
            if not anchors:
                raise AssetError(f"Metadata aset '{asset_id}' wajib memiliki anchor.")
            return bounds, anchors
        except AssetError:
            raise
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError, UniversalAnchorError, AttributeError) as error:
            raise AssetError(
                f"Metadata anchor aset '{asset_id}' tidak valid ({path.name}): {error}"
            ) from error

    @classmethod
    def from_project(
        cls,
        project: dict[str, Any],
        project_root: Path,
    ) -> "AssetRegistry":
        """Membangun registri; sidecar anchor dimuat bila tersedia."""
        root = project_root.resolve()
        records: dict[str, AssetRecord] = {}

        for index, asset in enumerate(project.get("assets", [])):
            asset_id = asset["id"]
            if asset_id in records:
                raise AssetError(f"ID aset duplikat: {asset_id}")

            source = asset["source"]
            if (
                source.startswith(("http://", "https://", "//"))
                or "\\" in source
                or ":" in source
            ):
                raise AssetError(f"Path aset tidak aman: {source}")

            relative = PurePosixPath(source)
            if relative.is_absolute() or any(part in {".", ".."} for part in relative.parts):
                raise AssetError(f"Path aset harus relatif dan tanpa traversal: {source}")

            path = (root / Path(*relative.parts)).resolve()
            if not path.is_relative_to(root):
                raise AssetError(f"Path aset keluar dari root proyek: {source}")
            if not path.is_file():
                raise AssetError(
                    f"Aset '{asset_id}' tidak ditemukan atau bukan berkas: {source} "
                    f"(indeks assets[{index}])"
                )

            asset_type = asset["type"]
            if asset_type not in {"vector", "raster", "rig"}:
                raise AssetError(f"Tipe aset tidak didukung: {asset_type}")

            sidecar = path.with_name(path.name + ".anchors.json")
            geometry = None
            anchors: tuple[AnchorDefinition, ...] = ()
            if sidecar.exists():
                resolved_sidecar = sidecar.resolve()
                if not resolved_sidecar.is_relative_to(root):
                    raise AssetError(f"Path metadata anchor keluar dari root proyek: {sidecar.name}")
                geometry, anchors = cls._load_anchor_metadata(asset_id, resolved_sidecar)

            records[asset_id] = AssetRecord(
                id=asset_id, type=asset_type, source=source, path=path,
                geometry=geometry, anchors=anchors,
            )

        return cls(records, root)

    @property
    def ids(self) -> tuple[str, ...]:
        """ID aset dalam urutan deklarasi proyek."""
        return tuple(self._records)

    def get(self, asset_id: str) -> AssetRecord:
        """Mengambil definisi aset berdasarkan ID."""
        try:
            return self._records[asset_id]
        except KeyError as error:
            raise AssetError(f"Referensi aset tidak ditemukan: {asset_id}") from error

    def resolve(self, asset_id: str) -> Path:
        """Menyelesaikan ID aset menjadi path lokal yang aman."""
        return self.get(asset_id).path
