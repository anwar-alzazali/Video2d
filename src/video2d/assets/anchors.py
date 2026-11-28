"""Adapter metadata AssetRegistry dan transformasi Scene ke Universal Anchor."""

from __future__ import annotations

from math import cos, radians, sin

from video2d.assets.registry import AssetError, AssetRecord
from video2d.titik_kait import AnchorAsset, UniversalAnchorError


def instance_world_matrix(record: AssetRecord, instance, image_size=None):
    """Satu matriks affine untuk gambar aset dan seluruh anchor instance.

    Koordinat lokal selalu piksel dari sudut kiri-atas citra (0, 0).
    Pivot adalah titik lokal yang dipetakan ke posisi x/y instance.
    geometry.origin merupakan metadata referensi, bukan offset transformasi.
    """
    transform = instance.transform
    geometry = record.geometry
    if geometry is not None:
        pivot_x, pivot_y = geometry.pivot_x, geometry.pivot_y
    elif image_size is not None:
        pivot_x = transform.anchor_x * image_size[0]
        pivot_y = transform.anchor_y * image_size[1]
    else:
        raise AssetError(
            f"Aset '{record.id}' tidak memiliki pivot metadata atau ukuran citra."
        )

    angle = radians(transform.rotation_deg)
    a = cos(angle) * transform.scale_x
    b = sin(angle) * transform.scale_x
    c = -sin(angle) * transform.scale_y
    d = cos(angle) * transform.scale_y
    tx = transform.x - a * pivot_x - c * pivot_y
    ty = transform.y - b * pivot_x - d * pivot_y
    return (a, b, c, d, tx, ty)


def anchor_asset_for_instance(record: AssetRecord, instance) -> AnchorAsset:
    """Bangun AnchorAsset dari metadata sidecar dan transformasi SceneInstance."""
    if record.geometry is None or not record.anchors:
        raise AssetError(
            f"Aset '{record.id}' tidak memiliki metadata anchor "
            f"({record.anchor_sidecar_path.name})."
        )
    try:
        return AnchorAsset(
            id=instance.id,
            anchors=record.anchors,
            world_matrix=instance_world_matrix(record, instance),
        )
    except UniversalAnchorError as error:
        raise AssetError(
            f"Anchor aset '{record.id}' gagal dievaluasi pada instance "
            f"'{instance.id}': {error}"
        ) from error
