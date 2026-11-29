"""Membuat bukti visual deterministik untuk bayangan dan mask 6C."""

from pathlib import Path

from PIL import Image

from video2d.effects import EffectsDefinition, EffectsInstance
from video2d.rendering import render_scene


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "effects-demo-output"


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    Image.new("RGBA", (64, 64), (220, 50, 35, 255)).save(OUTPUT / "objek.png")
    mask = Image.new("RGBA", (64, 64), (255, 255, 255, 0))
    for x in range(32):
        for y in range(64):
            mask.putpixel((x, y), (255, 255, 255, 255))
    mask.save(OUTPUT / "mask.png")

    project = {
        "project": {"width": 160, "height": 128, "fps": 24, "background": "#eeeeee"},
        "assets": [
            {"id": "objek", "type": "raster", "source": "effects-demo-output/objek.png"},
            {"id": "mask", "type": "raster", "source": "effects-demo-output/mask.png"},
        ],
    }
    scene = {
        "id": "demo-efek",
        "duration_frames": 1,
        "instances": [{
            "id": "target", "asset": "objek", "layer": 0,
            "transform": {"x": 80, "y": 64},
        }],
    }

    bayangan = EffectsDefinition.from_dict({
        "id": "bayangan",
        "shadow": {
            "offset_x": 12, "offset_y": 10, "blur_radius": 5,
            "color": "#202020", "opacity": 0.65,
        },
    })
    terapan_bayangan = EffectsInstance.from_dict({
        "id": "bayangan-target", "effects": "bayangan", "target": "target",
    })
    render_scene(
        project, scene, ROOT, effects=((bayangan, terapan_bayangan),)
    ).save(OUTPUT / "bayangan.png")

    mask_definition = EffectsDefinition.from_dict({
        "id": "mask-separuh",
        "mask": {"asset": "mask", "mode": "alpha"},
    })
    terapan_mask = EffectsInstance.from_dict({
        "id": "mask-target", "effects": "mask-separuh", "target": "target",
    })
    render_scene(
        project, scene, ROOT, effects=((mask_definition, terapan_mask),)
    ).save(OUTPUT / "mask-alpha.png")


if __name__ == "__main__":
    main()
