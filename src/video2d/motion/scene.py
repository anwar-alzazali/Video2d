"""Adapter hasil Motion ke model Scene tanpa memutasi definisi sumber."""

from __future__ import annotations

from dataclasses import replace

from video2d.motion.evaluator import MotionFrame
from video2d.motion.model import MotionError
from video2d.scene import Scene, Transform


def apply_motion_to_scene(scene: Scene, motion_frame: MotionFrame) -> Scene:
    """Hasilkan Scene baru; transformasi instance dihitung dari nilai dasar."""
    values = motion_frame.by_target()
    instances = []
    known = {item.id for item in scene.instances}
    for (instance_id, node_id), properties in values.items():
        if instance_id not in known:
            raise MotionError(f"Target instance motion tidak ditemukan: {instance_id}.")
        if node_id is not None:
            continue
        allowed = {"x", "y", "rotation_deg", "scale_x", "scale_y", "opacity"}
        unknown = set(properties) - allowed
        if unknown:
            raise MotionError(f"Properti transformasi Scene tidak dikenal: {sorted(unknown)}.")
    for instance in scene.instances:
        properties = values.get((instance.id, None), {})
        if not properties:
            instances.append(instance)
            continue
        current = instance.transform
        transform_values = {
            "x": current.x, "y": current.y,
            "rotation_deg": current.rotation_deg,
            "scale_x": current.scale_x, "scale_y": current.scale_y,
            "opacity": current.opacity,
            "anchor_x": current.anchor_x, "anchor_y": current.anchor_y,
        }
        for prop, value in properties.items():
            if motion_frame.has_replace(instance.id, None, prop):
                transform_values[prop] = value
            else:
                transform_values[prop] += value
        instances.append(replace(instance, transform=Transform.from_dict(transform_values)))
    return replace(scene, instances=tuple(instances))


def node_motion_for_instance(
    motion_frame: MotionFrame,
    instance_id: str,
    values: dict[tuple[str, str | None], dict[str, float]] | None = None,
) -> dict[str, dict[str, float]]:
    """Ambil delta node; peta hasil komposisi dapat dipakai ulang antar-instance."""
    result = {}
    for (target_id, node_id), properties in (
        values if values is not None else motion_frame.by_target()
    ).items():
        if target_id == instance_id and node_id is not None:
            result[node_id] = properties
    return result
