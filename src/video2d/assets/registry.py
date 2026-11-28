"""Registri aset dan resolver path lokal yang aman."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any


class AssetError(ValueError):
    """Kesalahan definisi, resolusi, atau ketersediaan aset."""


@dataclass(frozen=True, slots=True)
class AssetRecord:
    """Definisi aset terdaftar beserta lokasi lokal yang sudah diresolusi."""

    id: str
    type: str
    source: str
    path: Path


class AssetRegistry:
    """Satu sumber identitas aset untuk seluruh proyek."""

    def __init__(self, records: dict[str, AssetRecord], project_root: Path) -> None:
        self._records = dict(records)
        self._project_root = project_root

    @classmethod
    def from_project(
        cls,
        project: dict[str, Any],
        project_root: Path,
    ) -> "AssetRegistry":
        """Membangun registri dan memastikan semua sumber aset tersedia."""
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

            records[asset_id] = AssetRecord(
                id=asset_id,
                type=asset_type,
                source=source,
                path=path,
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
