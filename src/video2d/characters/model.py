"""Model data karakter 2D yang tidak bergantung pada backend gambar."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


class CharacterError(ValueError):
    """Kesalahan definisi karakter, hierarki, atau pose."""


@dataclass(frozen=True, slots=True)
class CharacterNode:
    """Satu bagian karakter atau simpul pivot tanpa geometri."""

    id: str
    parent_id: str | None = None
    asset_id: str | None = None
    draw_order: int = 0
    x: float = 0.0
    y: float = 0.0
    pivot_x: float = 0.0
    pivot_y: float = 0.0
    rotation_deg: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 1.0
    bounds_width: float | None = None
    bounds_height: float | None = None
    anchors: tuple[tuple[str, float, float], ...] = ()
    allow_external_pivot: bool = False
    external_pivot_reason: str | None = None

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "CharacterNode":
        geometry = values.get("geometry") or {}
        allow_external_pivot = values.get("allow_external_pivot", False)
        external_pivot_reason = values.get("external_pivot_reason")
        if not isinstance(allow_external_pivot, bool):
            raise CharacterError("allow_external_pivot node harus berupa boolean.")
        if external_pivot_reason is not None and not isinstance(external_pivot_reason, str):
            raise CharacterError("external_pivot_reason node harus berupa teks.")
        anchors = []
        for name, point in (geometry.get("anchors") or {}).items():
            raw_x = point.get("x") if isinstance(point, dict) else None
            raw_y = point.get("y") if isinstance(point, dict) else None
            try:
                anchor_x = float(raw_x)
                anchor_y = float(raw_y)
            except (TypeError, ValueError) as error:
                raise CharacterError(
                    f"Anchor '{name}' node '{values.get('id', '<tanpa-id>')}' "
                    f"memiliki koordinat tidak valid ({raw_x}, {raw_y}); "
                    f"bounds=(0, 0, {geometry.get('width')}, {geometry.get('height')})."
                ) from error
            anchors.append((str(name), anchor_x, anchor_y))

        return cls(
            id=str(values["id"]),
            parent_id=values.get("parent"),
            asset_id=values.get("asset"),
            draw_order=int(values.get("render_order", values.get("draw_order", 0))),
            x=float(values.get("x", 0)),
            y=float(values.get("y", 0)),
            pivot_x=float(values.get("pivot", {}).get("x", 0)),
            pivot_y=float(values.get("pivot", {}).get("y", 0)),
            rotation_deg=float(values.get("rotation_deg", 0)),
            scale_x=float(values.get("scale_x", 1)),
            scale_y=float(values.get("scale_y", 1)),
            bounds_width=(float(values["geometry"]["width"]) if values.get("geometry") and "width" in values["geometry"] else None),
            bounds_height=(float(values["geometry"]["height"]) if values.get("geometry") and "height" in values["geometry"] else None),
            anchors=tuple(anchors),
            allow_external_pivot=allow_external_pivot,
            external_pivot_reason=external_pivot_reason,
        )


@dataclass(frozen=True, slots=True)
class PoseTransform:
    """Delta transform lokal relatif terhadap pose dasar node."""

    x: float = 0.0
    y: float = 0.0
    rotation_deg: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 1.0

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "PoseTransform":
        return cls(
            x=float(values.get("x", 0)),
            y=float(values.get("y", 0)),
            rotation_deg=float(values.get("rotation_deg", 0)),
            scale_x=float(values.get("scale_x", 1)),
            scale_y=float(values.get("scale_y", 1)),
        )


@dataclass(frozen=True, slots=True)
class CharacterPose:
    """Pose bernama yang hanya menyimpan delta node yang berubah."""

    id: str
    transforms: tuple[tuple[str, PoseTransform], ...]

    @classmethod
    def from_dict(cls, pose_id: str, values: dict[str, Any]) -> "CharacterPose":
        transforms = tuple(
            (node_id, PoseTransform.from_dict(transform))
            for node_id, transform in values.items()
        )
        return cls(id=pose_id, transforms=transforms)


@dataclass(frozen=True, slots=True)
class CharacterDefinition:
    """Definisi rig karakter beserta pose-pose bernamanya."""

    id: str
    root_node: str
    nodes: tuple[CharacterNode, ...]
    poses: tuple[CharacterPose, ...] = ()
    connections: tuple[tuple[str, str, str, str], ...] = ()

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "CharacterDefinition":
        version = values.get("character_format_version", "1.0.0")
        if version != "1.0.0":
            raise CharacterError(f"Versi format karakter tidak didukung: {version}")

        poses = tuple(
            CharacterPose.from_dict(pose_id, transforms)
            for pose_id, transforms in values.get("poses", {}).items()
        )
        return cls(
            id=str(values["id"]),
            root_node=str(values["root_node"]),
            nodes=tuple(
                CharacterNode.from_dict(node) for node in values.get("nodes", [])
            ),
            poses=poses,
            connections=tuple(
                (str(item["parent_node"]), str(item["parent_anchor"]), str(item["child_node"]), str(item["child_anchor"]))
                for item in values.get("connections", [])
            ),
        )
