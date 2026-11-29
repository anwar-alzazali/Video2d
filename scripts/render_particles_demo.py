"""Membuat bukti visual partikel deterministik pada beberapa frame."""

from pathlib import Path

from video2d.particles import ParticleEmitter
from video2d.rendering import render_scene


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "particles-demo-output"


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    project = {
        "project": {"width": 320, "height": 180, "fps": 24, "background": "#101820"},
        "assets": [],
    }
    scene = {"id": "demo-partikel", "duration_frames": 60, "instances": []}
    emitter = ParticleEmitter.from_dict({
        "id": "percikan", "seed": 2026, "count": 120,
        "x": 160, "y": 130,
        "velocity_x_min": -2.2, "velocity_x_max": 2.2,
        "velocity_y_min": -4.0, "velocity_y_max": -0.5,
        "lifetime_frames": 60, "radius": 2.5, "color": "#ffd166",
    })
    for frame in (0, 15, 30, 45, 59):
        render_scene(
            project, scene, ROOT,
            particle_emitters=(emitter,), particle_frame=frame,
        ).save(OUTPUT / f"frame-{frame:02d}.png")


if __name__ == "__main__":
    main()
