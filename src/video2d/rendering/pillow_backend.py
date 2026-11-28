"""Backend prototipe Pillow dengan dekoder SVG berbasis CairoSVG."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any

import cairosvg
from PIL import Image


class RenderError(ValueError):
    """Kesalahan saat aset atau instance tidak dapat dirender."""


def _load_asset(asset: dict[str, Any], project_root: Path) -> Image.Image:
    if asset["type"] not in {"vector", "raster"}:
        raise RenderError(f"Tipe aset belum didukung prototipe: {asset['type']}")
    path = (project_root / asset["source"]).resolve()
    root = project_root.resolve()
    if not path.is_relative_to(root):
        raise RenderError(f"Path aset keluar dari root proyek: {asset['source']}")
    if not path.is_file():
        raise RenderError(f"Berkas aset tidak ditemukan: {asset['source']}")

    if asset["type"] == "vector":
        try:
            png = cairosvg.svg2png(url=str(path))
            return Image.open(BytesIO(png)).convert("RGBA")
        except Exception as error:  # CairoSVG dapat melempar beberapa tipe error.
            raise RenderError(f"Aset vektor gagal dibaca: {asset['source']}: {error}") from error
    if asset["type"] == "raster":
        try:
            with Image.open(path) as source:
                return source.convert("RGBA")
        except Exception as error:
            raise RenderError(f"Aset raster gagal dibaca: {asset['source']}: {error}") from error


def render_scene(
    project: dict[str, Any],
    scene: dict[str, Any],
    project_root: Path,
) -> Image.Image:
    """Merender satu adegan menjadi frame RGBA secara deterministik.

    x/y menunjuk posisi anchor dalam piksel kanvas. Rotasi dilakukan terhadap
    pusat aset; anchor menentukan penempatan sebelum rotasi.
    """
    width = project["project"]["width"]
    height = project["project"]["height"]
    background = project["project"].get("background")
    canvas = Image.new("RGBA", (width, height), background or (0, 0, 0, 0))
    assets = {asset["id"]: asset for asset in project["assets"]}

    ordered = sorted(enumerate(scene["instances"]), key=lambda item: (item[1]["layer"], item[0]))
    for _, instance in ordered:
        asset = assets.get(instance["asset"])
        if asset is None:
            raise RenderError(f"Referensi aset tidak ditemukan: {instance['asset']}")
        image = _load_asset(asset, project_root)
        transform = instance.get("transform", {})
        scale_x = float(transform.get("scale_x", 1))
        scale_y = float(transform.get("scale_y", 1))
        target_size = (max(1, round(image.width * scale_x)), max(1, round(image.height * scale_y)))
        if target_size != image.size:
            image = image.resize(target_size, Image.Resampling.LANCZOS)

        rotation = float(transform.get("rotation_deg", 0))
        if rotation % 360:
            image = image.rotate(-rotation, resample=Image.Resampling.BICUBIC, expand=True)

        opacity = float(transform.get("opacity", 1))
        if opacity < 1:
            alpha = image.getchannel("A").point(lambda value: round(value * opacity))
            image.putalpha(alpha)

        anchor_x = float(transform.get("anchor_x", 0.5))
        anchor_y = float(transform.get("anchor_y", 0.5))
        x = float(transform.get("x", 0))
        y = float(transform.get("y", 0))
        left = round(x - anchor_x * target_size[0] + (target_size[0] - image.width) / 2)
        top = round(y - anchor_y * target_size[1] + (target_size[1] - image.height) / 2)
        canvas.alpha_composite(image, (left, top))

    return canvas
