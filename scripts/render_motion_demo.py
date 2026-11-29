"""Render demonstrasi Motion System memakai aset CC0 yang sudah ada di repo."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

from video2d.motion import Motion, MotionEvaluator
from video2d.rendering import render_scene
from video2d.validation import validate_project


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "motion-demo-output"
FRAMES = (0, 15, 29)


def main() -> None:
    project_path = ROOT / "examples" / "motion_demo" / "project.json"
    project = json.loads(project_path.read_text(encoding="utf-8"))
    scene = project["scenes"][0]
    errors = validate_project(project)
    if errors:
        raise SystemExit("Spesifikasi demo tidak valid:\n- " + "\n- ".join(errors))

    motions = tuple(Motion.from_dict(item) for item in scene.get("motions", []))
    evaluator = MotionEvaluator(motions)
    OUTPUT.mkdir(parents=True, exist_ok=True)

    rendered = []
    evaluations = []
    for frame_number in FRAMES:
        motion_frame = evaluator.evaluate(frame_number)
        pose = "salam" if frame_number == 29 else "netral"
        image = render_scene(
            project,
            scene,
            ROOT,
            character_poses={"karakter-utama": pose},
            motion_frame=motion_frame,
        )
        frame_path = OUTPUT / f"frame-{frame_number:03d}.png"
        image.save(frame_path, format="PNG")
        rendered.append(image.copy())
        evaluations.append({
            "frame": frame_number,
            "character_pose": pose,
            "tracks": [
                {
                    "target_instance": item.target_instance,
                    "target_node": item.target_node,
                    "property": item.property,
                    "value": item.value,
                    "priority": item.priority,
                    "blend": item.blend,
                }
                for item in motion_frame.tracks
            ],
        })

    sheet = Image.new("RGBA", (rendered[0].width * len(rendered), rendered[0].height), (255, 255, 255, 255))
    for index, image in enumerate(rendered):
        sheet.alpha_composite(image.convert("RGBA"), (index * image.width, 0))
    sheet.save(OUTPUT / "motion-comparison.png", format="PNG")
    (OUTPUT / "evaluations.json").write_text(
        json.dumps(evaluations, indent=2), encoding="utf-8"
    )
    print(f"Demo Skia selesai: {OUTPUT}")


if __name__ == "__main__":
    main()
