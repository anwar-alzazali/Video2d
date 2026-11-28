"""Adapter metadata AssetRegistry dan transformasi Scene ke Universal Anchor."""

from __future__ import annotations

from math import cos, isfinite, radians, sin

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
    if image_size is not None:
        if (
            not isinstance(image_size, (tuple, list))
            or len(image_size) != 2
            or not all(isinstance(value, (int, float)) and isfinite(value) and value > 0
                       for value in image_size)
        ):
            raise AssetError("Ukuran citra aset harus berupa pasangan angka positif dan finite.")
    if geometry is not None:
        if image_size is not None and (
            abs(geometry.width - image_size[0]) > 1e-6
            or abs(geometry.height - image_size[1]) > 1e-6
        ):
            raise AssetError(
                f"Ukuran sidecar aset '{record.id}' "
                f"({geometry.width}x{geometry.height}) tidak cocok dengan citra "
                f"({image_size[0]}x{image_size[1]}). "
                "Koordinat pivot dan anchor harus memakai ruang piksel yang sama."
            )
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
    matrix = (a, b, c, d, tx, ty)
    if not all(isfinite(value) for value in matrix) or abs(a * d - b * c) < 1e-12:
        raise AssetError(f"Transformasi instance aset '{record.id}' tidak valid.")
    return matrix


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
