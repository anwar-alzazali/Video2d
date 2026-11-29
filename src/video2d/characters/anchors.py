"""Adapter kompatibilitas anchor anatomi CharacterRig."""

from __future__ import annotations

from math import isfinite
from typing import Mapping

from video2d.characters.rig import CharacterRig
from video2d.scene import SceneInstance, scene_transform_matrix
from video2d.titik_kait import (
    AnchorAsset,
    AnchorDefinition,
    UniversalAnchorError,
    resolve_anchor,
    anchor_asset_from_rig as _anchor_asset_from_rig,
    anchor_assets_from_rig as _anchor_assets_from_rig,
)

# Nama lama tetap tersedia sebagai alias konvensional, bukan daftar tertutup.
KUNCI_TITIK_KAIT = frozenset({
    "hand_left", "hand_right", "foot_left", "foot_right", "body_center",
})


class AnchorError(ValueError):
    """Kontrak titik kait karakter tidak valid."""


def transform_point(
    matrix: tuple[float, float, float, float, float, float],
    point: tuple[float, float],
) -> tuple[float, float]:
    """Ubah titik lokal menjadi ruang dunia menggunakan matriks affine 2D."""
    if len(matrix) != 6 or len(point) != 2:
        raise AnchorError("Matriks affine harus enam nilai dan titik harus dua nilai.")
    values = tuple(float(value) for value in (*matrix, *point))
    if not all(isfinite(value) for value in values):
        raise AnchorError("Transformasi titik kait harus bernilai finite.")
    a, b, c, d, tx, ty = values[:6]
    x, y = values[6:]
    return a * x + c * y + tx, b * x + d * y + ty


def resolve_body_anchors(
    rig: CharacterRig,
    mapping: Mapping[str, tuple[str, str]],
    pose_id: str | None = None,
    node_transforms: Mapping[str, object] | None = None,
) -> dict[str, tuple[float, float]]:
    """Evaluasi anchor node dengan ID bebas menjadi koordinat dunia.

    Mapping menghubungkan ID anchor eksternal dengan pasangan
    (node_id, anchor_lokal). Lima nama pada KUNCI_TITIK_KAIT tetap dapat
    digunakan oleh pemanggil lama, tetapi anchor tambahan tidak ditolak.
    Pivot sendi tidak dipakai sebagai pengganti anchor interaksi.
    """
    references: list[tuple[str, str]] = []
    for name, reference in mapping.items():
        if not isinstance(name, str) or not name.strip():
            raise AnchorError("ID anchor tubuh tidak boleh kosong.")
        if not isinstance(reference, tuple) or len(reference) != 2:
            raise AnchorError(f"Referensi titik kait {name} harus (node_id, anchor).")
        references.append((str(reference[0]), str(reference[1])))
    if len(set(references)) != len(references):
        raise AnchorError("Setiap titik kait tubuh harus memiliki referensi anchor yang unik.")

    assets_by_node: dict[str, AnchorAsset] = {}
    result: dict[str, tuple[float, float]] = {}
    for name, (node_id, anchor_name) in mapping.items():
        if node_id not in assets_by_node:
            try:
                assets_by_node[node_id] = _anchor_asset_from_rig(
                    rig, f"karakter:{rig.definition.id}:{node_id}", node_id,
                    pose_id=pose_id,
                    node_transforms=node_transforms,
                )
            except UniversalAnchorError as error:
                raise AnchorError(str(error)) from error
        try:
            resolved = resolve_anchor(assets_by_node[node_id], anchor_name)
        except UniversalAnchorError as error:
            raise AnchorError(
                f"Anchor lokal {node_id}.{anchor_name} untuk {name} tidak ditemukan."
            ) from error
        result[name] = (resolved.x, resolved.y)
    return result


def anchor_asset_from_rig(
    rig: CharacterRig,
    asset_id: str,
    node_id: str,
    *,
    pose_id: str | None = None,
    node_transforms: Mapping[str, object] | None = None,
    instance_matrix: tuple[float, float, float, float, float, float] = (
        1.0, 0.0, 0.0, 1.0, 0.0, 0.0
    ),
    metadata: Mapping[str, AnchorDefinition] | None = None,
) -> AnchorAsset:
    """Wrapper API lama; implementasi utama berada di video2d.titik_kait."""
    return _anchor_asset_from_rig(
        rig,
        asset_id,
        node_id,
        pose_id=pose_id,
        node_transforms=node_transforms,
        instance_matrix=instance_matrix,
        metadata=metadata,
    )


def anchor_assets_for_scene_instance(
    rig: CharacterRig,
    instance: SceneInstance,
    *,
    pose_id: str | None = None,
    node_transforms: Mapping[str, object] | None = None,
) -> dict[str, AnchorAsset]:
    """Adaptasi anchor rig dengan matriks SceneInstance yang dipakai renderer."""
    return _anchor_assets_from_rig(
        rig,
        instance.id,
        pose_id=pose_id,
        node_transforms=node_transforms,
        instance_matrix=scene_transform_matrix(instance.transform),
    )
