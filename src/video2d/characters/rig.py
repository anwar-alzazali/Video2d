"""Validasi hierarki dan evaluasi transformasi rig karakter 2D."""

from __future__ import annotations

from dataclasses import dataclass
from math import cos, isfinite, radians, sin
from typing import TYPE_CHECKING

from video2d.characters.model import (
    CharacterDefinition,
    CharacterError,
    CharacterNode,
    PoseTransform,
)

if TYPE_CHECKING:
    from video2d.assets import AssetRegistry

# Matriks affine 2D: (a, b, c, d, tx, ty).
Affine2D = tuple[float, float, float, float, float, float]


def _multiply(left: Affine2D, right: Affine2D) -> Affine2D:
    a, b, c, d, tx, ty = left
    e, f, g, h, ux, uy = right
    return (
        a * e + c * f,
        b * e + d * f,
        a * g + c * h,
        b * g + d * h,
        a * ux + c * uy + tx,
        b * ux + d * uy + ty,
    )


def _translation(x: float, y: float) -> Affine2D:
    return (1.0, 0.0, 0.0, 1.0, x, y)


def _local_matrix(node: CharacterNode, delta: PoseTransform) -> Affine2D:
    angle = radians(node.rotation_deg + delta.rotation_deg)
    sx = node.scale_x * delta.scale_x
    sy = node.scale_y * delta.scale_y
    a, b = cos(angle) * sx, sin(angle) * sx
    c, d = -sin(angle) * sy, cos(angle) * sy
    x, y = node.x + delta.x, node.y + delta.y
    px, py = node.pivot_x, node.pivot_y
    # x/y adalah posisi pivot dalam ruang parent. Karena itu pivot lokal
    # (pivot_x, pivot_y) harus dipetakan tepat ke (x, y), bukan (x+px, y+py).
    return _multiply(
        _multiply(_translation(x, y), (a, b, c, d, 0.0, 0.0)),
        _translation(-px, -py),
    )


@dataclass(frozen=True, slots=True)
class EvaluatedNode:
    """Node rig beserta transformasi dunia dan kedalaman hierarki."""

    id: str
    parent_id: str | None
    asset_id: str | None
    draw_order: int
    depth: int
    world_matrix: Affine2D


class CharacterRig:
    """Rig tervalidasi yang dapat dievaluasi ke pose dasar atau pose bernama."""

    def __init__(self, definition: CharacterDefinition) -> None:
        self.definition = definition
        self._nodes = {node.id: node for node in definition.nodes}
        if len({pose.id for pose in definition.poses}) != len(definition.poses):
            raise CharacterError("ID pose karakter duplikat.")
        self._poses = {pose.id: dict(pose.transforms) for pose in definition.poses}
        self._children: dict[str, list[CharacterNode]] = {
            node.id: [] for node in definition.nodes
        }
        for node in definition.nodes:
            if node.parent_id in self._children:
                self._children[node.parent_id].append(node)
        for children in self._children.values():
            children.sort(key=lambda child: (child.draw_order, definition.nodes.index(child)))
        self._validate()

    def _validate(self) -> None:
        nodes = self.definition.nodes
        if not self.definition.id.strip():
            raise CharacterError("ID karakter tidak boleh kosong.")
        if not self.definition.root_node.strip():
            raise CharacterError("root_node tidak boleh kosong.")
        if not nodes:
            raise CharacterError("Rig karakter harus memiliki setidaknya satu node.")
        if len(self._nodes) != len(nodes):
            raise CharacterError("ID node karakter duplikat.")
        if self.definition.root_node not in self._nodes:
            raise CharacterError("root_node tidak ditemukan.")
        root = self._nodes[self.definition.root_node]
        if root.parent_id is not None:
            raise CharacterError("Node root tidak boleh memiliki parent.")

        for node in nodes:
            if not node.id.strip():
                raise CharacterError("ID node tidak boleh kosong.")
            if node.asset_id is not None and not node.asset_id.strip():
                raise CharacterError(f"Referensi aset node '{node.id}' tidak boleh kosong.")
            if node.id != self.definition.root_node and node.parent_id is None:
                raise CharacterError(f"Node '{node.id}' terlepas dari root.")
            if node.parent_id is not None and node.parent_id not in self._nodes:
                raise CharacterError(
                    f"Parent '{node.parent_id}' untuk node '{node.id}' tidak ditemukan."
                )
            numeric_values = (
                node.x, node.y, node.pivot_x, node.pivot_y,
                node.rotation_deg, node.scale_x, node.scale_y,
            )
            if not all(isfinite(value) for value in numeric_values):
                raise CharacterError(f"Transformasi node '{node.id}' harus bernilai finite.")
            if node.scale_x <= 0 or node.scale_y <= 0:
                raise CharacterError(f"Skala node '{node.id}' harus lebih besar dari nol.")
            has_bounds = node.bounds_width is not None or node.bounds_height is not None
            if has_bounds:
                if node.bounds_width is None or node.bounds_height is None:
                    raise CharacterError(
                        f"Bounds node '{node.id}' harus memuat width dan height."
                    )
                bounds = (node.bounds_width, node.bounds_height)
                if not all(isfinite(value) and value > 0 for value in bounds):
                    raise CharacterError(
                        f"Bounds node '{node.id}' tidak valid: width/height={bounds}."
                    )
            else:
                bounds = None
                if node.anchors:
                    raise CharacterError(
                        f"Anchor node '{node.id}' wajib memiliki bounds geometri."
                    )

            anchor_names: set[str] = set()
            for name, anchor_x, anchor_y in node.anchors:
                if not name.strip() or name in anchor_names:
                    raise CharacterError(
                        f"Anchor '{name}' pada node '{node.id}' kosong atau duplikat."
                    )
                anchor_names.add(name)
                if not all(isfinite(value) for value in (anchor_x, anchor_y)):
                    raise CharacterError(
                        f"Anchor '{name}' node '{node.id}' koordinat "
                        f"({anchor_x}, {anchor_y}) tidak finite; bounds={bounds}."
                    )
                if bounds is not None and not (
                    -1e-6 <= anchor_x <= node.bounds_width + 1e-6
                    and -1e-6 <= anchor_y <= node.bounds_height + 1e-6
                ):
                    raise CharacterError(
                        f"Anchor '{name}' node '{node.id}' koordinat "
                        f"({anchor_x}, {anchor_y}) di luar bounds "
                        f"(0, 0, {node.bounds_width}, {node.bounds_height})."
                    )

            if bounds is not None:
                outside_pivot = not (
                    -1e-6 <= node.pivot_x <= node.bounds_width + 1e-6
                    and -1e-6 <= node.pivot_y <= node.bounds_height + 1e-6
                )
                if outside_pivot and not (
                    node.allow_external_pivot and node.external_pivot_reason
                    and node.external_pivot_reason.strip()
                ):
                    raise CharacterError(
                        f"Pivot node '{node.id}' ({node.pivot_x}, {node.pivot_y}) "
                        f"di luar bounds (0, 0, {node.bounds_width}, {node.bounds_height}); "
                        "pivot eksternal memerlukan allow_external_pivot dan alasan."
                    )
            if node.allow_external_pivot and not (
                node.external_pivot_reason and node.external_pivot_reason.strip()
            ):
                raise CharacterError(
                    f"Pivot eksternal node '{node.id}' wajib memiliki alasan."
                )

        state: dict[str, int] = {}

        def check_cycle(node_id: str) -> None:
            status = state.get(node_id, 0)
            if status == 1:
                raise CharacterError(f"Siklus hierarki terdeteksi pada node '{node_id}'.")
            if status == 2:
                return
            state[node_id] = 1
            parent_id = self._nodes[node_id].parent_id
            if parent_id is not None:
                check_cycle(parent_id)
            state[node_id] = 2

        for node in nodes:
            check_cycle(node.id)

        reachable: set[str] = set()

        def mark_reachable(node_id: str) -> None:
            if node_id in reachable:
                return
            reachable.add(node_id)
            for child in self._children[node_id]:
                mark_reachable(child.id)

        mark_reachable(self.definition.root_node)
        if len(reachable) != len(nodes):
            raise CharacterError("Ada node yang tidak terhubung ke root.")

        for parent_id, parent_anchor, child_id, child_anchor in self.definition.connections:
            if parent_id not in self._nodes or child_id not in self._nodes:
                raise CharacterError(
                    f"Sambungan anchor merujuk node yang tidak dikenal: "
                    f"{parent_id}.{parent_anchor} -> {child_id}.{child_anchor}."
                )
            parent_names = {name for name, _, _ in self._nodes[parent_id].anchors}
            child_names = {name for name, _, _ in self._nodes[child_id].anchors}
            if parent_anchor not in parent_names or child_anchor not in child_names:
                raise CharacterError(
                    f"Anchor sambungan tidak ditemukan: "
                    f"{parent_id}.{parent_anchor} -> {child_id}.{child_anchor}."
                )
            if self._nodes[child_id].parent_id != parent_id:
                raise CharacterError(
                    f"Node sambungan '{child_id}' harus menjadi child langsung dari '{parent_id}'."
                )

        for pose_id, transforms in self._poses.items():
            if not pose_id.strip():
                raise CharacterError("ID pose tidak boleh kosong.")
            unknown = set(transforms) - set(self._nodes)
            if unknown:
                raise CharacterError(
                    f"Pose '{pose_id}' merujuk node yang tidak dikenal: {sorted(unknown)}"
                )
            for node_id, delta in transforms.items():
                numeric_values = (
                    delta.x, delta.y, delta.rotation_deg, delta.scale_x, delta.scale_y,
                )
                if not all(isfinite(value) for value in numeric_values):
                    raise CharacterError(
                        f"Transformasi pose '{pose_id}' pada node '{node_id}' harus finite."
                    )
                if delta.scale_x <= 0 or delta.scale_y <= 0:
                    raise CharacterError(
                        f"Skala pose '{pose_id}' pada node '{node_id}' harus positif."
                    )

    def validate_assets(self, registry: AssetRegistry) -> None:
        """Pastikan aset node memiliki bounds lokal yang eksplisit dan konsisten."""
        for node in self.definition.nodes:
            if node.asset_id is None:
                continue
            record = registry.get(node.asset_id)
            if record.type not in {"vector", "raster"}:
                raise CharacterError(
                    f"Aset node '{node.id}' harus bertipe vector atau raster, "
                    f"bukan '{record.type}'."
                )
            if node.bounds_width is None or node.bounds_height is None:
                raise CharacterError(
                    f"Node visual '{node.id}' wajib memiliki geometry.width dan "
                    "geometry.height agar pivot/anchor memakai ruang piksel aset."
                )
            if record.geometry is not None and (
                abs(node.bounds_width - record.geometry.width) > 1e-6
                or abs(node.bounds_height - record.geometry.height) > 1e-6
            ):
                raise CharacterError(
                    f"Bounds node '{node.id}' ({node.bounds_width}x{node.bounds_height}) "
                    f"tidak cocok dengan sidecar aset '{record.id}' "
                    f"({record.geometry.width}x{record.geometry.height})."
                )

    @staticmethod
    def validate_asset_dimensions(
        node: CharacterNode, image_width: int, image_height: int
    ) -> None:
        """Cocokkan bounds lokal node dengan ukuran citra hasil dekode renderer."""
        if node.bounds_width is None or node.bounds_height is None:
            raise CharacterError(
                f"Node visual '{node.id}' wajib memiliki geometry.width dan geometry.height."
            )
        if (
            not isfinite(float(image_width)) or not isfinite(float(image_height))
            or image_width <= 0 or image_height <= 0
        ):
            raise CharacterError(f"Ukuran citra node '{node.id}' tidak valid.")
        if (
            abs(node.bounds_width - image_width) > 1e-6
            or abs(node.bounds_height - image_height) > 1e-6
        ):
            raise CharacterError(
                f"Bounds node '{node.id}' ({node.bounds_width}x{node.bounds_height}) "
                f"tidak cocok dengan citra aktual ({image_width}x{image_height})."
            )

    def evaluate(
        self,
        pose_id: str | None = None,
        node_transforms: dict[str, PoseTransform] | None = None,
    ) -> tuple[EvaluatedNode, ...]:
        """Hitung transformasi dunia dari pose dan delta node tanpa mutasi rig."""
        if pose_id is None:
            pose: dict[str, PoseTransform] = {}
        elif pose_id in self._poses:
            pose = dict(self._poses[pose_id])
        else:
            raise CharacterError(f"Pose tidak ditemukan: {pose_id}")

        for node_id, delta in (node_transforms or {}).items():
            if node_id not in self._nodes:
                raise CharacterError(f"Gerakan merujuk node tidak dikenal: {node_id}")
            values = (delta.x, delta.y, delta.rotation_deg, delta.scale_x, delta.scale_y)
            if not all(isfinite(value) for value in values):
                raise CharacterError(f"Gerakan node '{node_id}' harus finite.")
            if delta.scale_x <= 0 or delta.scale_y <= 0:
                raise CharacterError(f"Skala gerakan node '{node_id}' harus positif.")
            base = pose.get(node_id, PoseTransform())
            pose[node_id] = PoseTransform(
                x=base.x + delta.x,
                y=base.y + delta.y,
                rotation_deg=base.rotation_deg + delta.rotation_deg,
                scale_x=base.scale_x * delta.scale_x,
                scale_y=base.scale_y * delta.scale_y,
            )

        evaluated: list[tuple[int, int, int, EvaluatedNode]] = []
        declaration_order = {node.id: index for index, node in enumerate(self.definition.nodes)}

        def walk(node_id: str, parent_world: Affine2D, depth: int) -> None:
            node = self._nodes[node_id]
            local = _local_matrix(node, pose.get(node_id, PoseTransform()))
            world = _multiply(parent_world, local)
            evaluated.append((
                depth, node.draw_order, declaration_order[node.id],
                EvaluatedNode(
                    id=node.id,
                    parent_id=node.parent_id,
                    asset_id=node.asset_id,
                    draw_order=node.draw_order,
                    depth=depth,
                    world_matrix=world,
                ),
            ))
            for child in self._children[node_id]:
                walk(child.id, world, depth + 1)

        walk(self.definition.root_node, (1.0, 0.0, 0.0, 1.0, 0.0, 0.0), 0)
        by_id = {item[3].id: item[3] for item in evaluated}
        local_nodes = self._nodes

        def world_anchor(node_id: str, anchor_name: str) -> tuple[float, float]:
            node = local_nodes[node_id]
            point = next((x, y) for name, x, y in node.anchors if name == anchor_name)
            a, b, c, d, tx, ty = by_id[node_id].world_matrix
            x, y = point
            return (a * x + c * y + tx, b * x + d * y + ty)

        for parent_id, parent_anchor, child_id, child_anchor in self.definition.connections:
            start = world_anchor(parent_id, parent_anchor)
            end = world_anchor(child_id, child_anchor)
            if abs(start[0] - end[0]) > 0.01 or abs(start[1] - end[1]) > 0.01:
                raise CharacterError(
                    f"Sambungan anchor terputus pada pose '{pose_id or 'dasar'}': "
                    f"{parent_id}.{parent_anchor}={start}, "
                    f"{child_id}.{child_anchor}={end}."
                )
        # draw_order adalah urutan gambar global; depth hanya informasi hierarki.
        evaluated.sort(key=lambda item: (item[1], item[2]))
        return tuple(item[3] for item in evaluated)
