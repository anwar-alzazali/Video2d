"""Render demonstrasi Motion System memakai aset CC0 yang sudah ada di repo."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

from video2d.assets import AssetRegistry, anchor_asset_for_instance
from video2d.characters import CharacterDefinition, CharacterRig, PoseTransform
from video2d.characters.anchors import anchor_assets_for_scene_instance
from video2d.motion import (
    Motion, MotionEvaluator, apply_motion_to_scene, node_motion_for_instance,
)
from video2d.scene import Scene
from video2d.titik_kait import resolve_anchor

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
    registry = AssetRegistry.from_project(project, ROOT)
    rig_record = registry.get("karakter-demo")
    rig_definition = CharacterDefinition.from_dict(
        json.loads(rig_record.path.read_text(encoding="utf-8"))
    )
    rig = CharacterRig(rig_definition)
    base_scene = Scene.from_dict(scene)
    OUTPUT.mkdir(parents=True, exist_ok=True)

    rendered = []
    evaluations = []
    for frame_number in FRAMES:
        motion_frame = evaluator.evaluate(frame_number)
        pose = "salam" if frame_number == 29 else "netral"
        evaluated_scene = apply_motion_to_scene(base_scene, motion_frame)
        character_instance = next(
            item for item in evaluated_scene.instances if item.id == "karakter-utama"
        )
        node_values = node_motion_for_instance(motion_frame, "karakter-utama")
        node_transforms = {
            node_id: PoseTransform(
                x=values.get("x", 0.0),
                y=values.get("y", 0.0),
                rotation_deg=values.get("rotation_deg", 0.0),
                scale_x=values.get("scale_x", 1.0),
                scale_y=values.get("scale_y", 1.0),
            )
            for node_id, values in node_values.items()
        }
        evaluated_nodes = rig.evaluate(pose, node_transforms)
        bench_instance = next(
            item for item in evaluated_scene.instances if item.id == "bangku-bergerak"
        )
        bench_anchor_asset = anchor_asset_for_instance(
            registry.get("bangku"), bench_instance
        )
        bench_anchor = resolve_anchor(bench_anchor_asset, "permukaan-duduk")
        character_anchor_assets = anchor_assets_for_scene_instance(
            rig,
            character_instance,
            pose_id=pose,
            node_transforms=node_transforms,
        )
        character_hip = resolve_anchor(
            character_anchor_assets["karakter-utama:badan"], "panggul"
        )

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
            "character_instance_transform": {
                "x": character_instance.transform.x,
                "y": character_instance.transform.y,
                "rotation_deg": character_instance.transform.rotation_deg,
                "scale_x": character_instance.transform.scale_x,
                "scale_y": character_instance.transform.scale_y,
                "opacity": character_instance.transform.opacity,
            },
            "character_node_world_matrices": {
                item.id: list(item.world_matrix) for item in evaluated_nodes
            },
            "bench_instance_transform": {
                "x": bench_instance.transform.x,
                "y": bench_instance.transform.y,
                "rotation_deg": bench_instance.transform.rotation_deg,
                "scale_x": bench_instance.transform.scale_x,
                "scale_y": bench_instance.transform.scale_y,
                "opacity": bench_instance.transform.opacity,
            },
            "character_hip_anchor_world": {
                "x": character_hip.x, "y": character_hip.y,
                "orientation_deg": character_hip.orientation_deg,
            },
            "bench_anchor_world": {
                "x": bench_anchor.x, "y": bench_anchor.y,
                "orientation_deg": bench_anchor.orientation_deg,
            },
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
