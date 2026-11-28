"""Backend prototipe Pillow; aset dan model adegan dimiliki modul terpisah."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import cairosvg
from PIL import Image

from video2d.assets import AssetError, AssetRecord, AssetRegistry
from video2d.scene import Scene


class RenderError(ValueError):
    """Kesalahan saat aset atau instance tidak dapat dirender."""


def _load_asset(asset: AssetRecord) -> Image.Image:
    if asset.type not in {"vector", "raster"}:
        raise RenderError(f"Tipe aset belum didukung prototipe: {asset.type}")

    if asset.type == "vector":
        try:
            png = cairosvg.svg2png(url=str(asset.path))
            return Image.open(BytesIO(png)).convert("RGBA")
        except Exception as error:  # CairoSVG dapat melempar beberapa tipe error.
            raise RenderError(
                f"Aset vektor gagal dibaca: {asset.source}: {error}"
            ) from error

    try:
        with Image.open(asset.path) as source:
            return source.convert("RGBA")
    except Exception as error:
        raise RenderError(f"Aset raster gagal dibaca: {asset.source}: {error}") from error


def render_scene(
    project: dict,
    scene: dict,
    project_root: Path,
) -> Image.Image:
    """Merender satu adegan menjadi frame RGBA secara deterministik.

    Registry menyelesaikan ID aset; model Scene menormalkan transformasi dan
    menetapkan urutan layer. Backend hanya memuat piksel dan mengomposisikannya.
    """
    width = project["project"]["width"]
    height = project["project"]["height"]
    background = project["project"].get("background")
    canvas = Image.new("RGBA", (width, height), background or (0, 0, 0, 0))

    try:
        registry = AssetRegistry.from_project(project, project_root)
    except AssetError as error:
        raise RenderError(str(error)) from error

    scene_model = Scene.from_dict(scene)
    for instance in scene_model.ordered_instances():
        asset = registry.get(instance.asset_id)
        image = _load_asset(asset)
        transform = instance.transform
        target_size = (
            max(1, round(image.width * transform.scale_x)),
            max(1, round(image.height * transform.scale_y)),
        )
        if target_size != image.size:
            image = image.resize(target_size, Image.Resampling.LANCZOS)

        if transform.rotation_deg % 360:
            image = image.rotate(
                -transform.rotation_deg,
                resample=Image.Resampling.BICUBIC,
                expand=True,
            )

        if transform.opacity < 1:
            alpha = image.getchannel("A").point(
                lambda value: round(value * transform.opacity)
            )
            image.putalpha(alpha)

        left = round(
            transform.x
            - transform.anchor_x * target_size[0]
            + (target_size[0] - image.width) / 2
        )
        top = round(
            transform.y
            - transform.anchor_y * target_size[1]
            + (target_size[1] - image.height) / 2
        )
        canvas.alpha_composite(image, (left, top))

    return canvas
