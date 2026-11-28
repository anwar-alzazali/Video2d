"""Inverse kinematics dua segmen untuk lengan dan kaki humanoid.

Solver ini mengadaptasi pendekatan ik2 NewMotion: panjang dua ruas tetap,
sudut sendi dihitung dengan hukum cosinus, dan arah tekukan ditentukan pole.
Modul ini tidak bergantung pada renderer atau mengubah definisi rig.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import acos, atan2, cos, degrees, hypot, isfinite, radians, sin

from video2d.characters.model import PoseTransform
from video2d.characters.rig import CharacterRig


class KinematicsError(ValueError):
    """Input inverse kinematics tidak valid."""


@dataclass(frozen=True, slots=True)
class TwoBoneSolution:
    """Hasil IK dalam koordinat lokal bidang 2D."""

    root: tuple[float, float]
    joint: tuple[float, float]
    target: tuple[float, float]
    requested_target: tuple[float, float]
    upper_angle: float
    lower_angle: float
    reachable: bool
    distance: float


def _point(value: tuple[float, float], label: str) -> tuple[float, float]:
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        raise KinematicsError(f"{label} harus memiliki dua koordinat.")
    try:
        x, y = float(value[0]), float(value[1])
    except (TypeError, ValueError):
        raise KinematicsError(f"Koordinat {label} harus berupa angka.") from None
    if not isfinite(x) or not isfinite(y):
        raise KinematicsError(f"Koordinat {label} harus finite.")
    return x, y


def solve_two_bone(
    root: tuple[float, float],
    target: tuple[float, float],
    upper_length: float,
    lower_length: float,
    *,
    pole: tuple[float, float] | None = None,
    bend_direction: int = 1,
) -> TwoBoneSolution:
    """Selesaikan IK dua ruas dengan hukum cosinus.

    bend_direction bernilai 1 atau -1 dan menentukan sisi tekukan jika
    pole tidak diberikan. Sasaran di luar jangkauan diproyeksikan ke batas
    jangkauan; hasil tetap finite dan reachable bernilai False.
    Sudut menggunakan radian, sumbu Y mengikuti koordinat layar (ke bawah).
    """
    rx, ry = _point(root, "root")
    tx, ty = _point(target, "target")
    try:
        l1, l2 = float(upper_length), float(lower_length)
    except (TypeError, ValueError):
        raise KinematicsError("Panjang kedua ruas harus berupa angka.") from None
    if not isfinite(l1) or not isfinite(l2) or l1 <= 0 or l2 <= 0:
        raise KinematicsError("Panjang kedua ruas harus finite dan positif.")
    if bend_direction not in (-1, 1):
        raise KinematicsError("bend_direction harus -1 atau 1.")

    dx, dy = tx - rx, ty - ry
    raw_distance = hypot(dx, dy)
    # NewMotion ik2() menyisakan margin 0.5 px agar sendi tidak tepat
    # terkunci pada konfigurasi lurus atau terlipat penuh. Skala kecil tetap aman.
    margin = min(0.5, min(l1, l2) * 0.5)
    minimum = abs(l1 - l2) + margin
    maximum = l1 + l2 - margin
    distance = min(max(raw_distance, minimum), maximum)
    reachable = minimum <= raw_distance <= maximum

    pole_point = _point(pole, "pole") if pole is not None else None
    if raw_distance <= 1e-12:
        if pole_point is not None and hypot(pole_point[0] - rx, pole_point[1] - ry) > 1e-12:
            # Saat sasaran tepat di root, garis root-target tidak memiliki arah.
            # Pilih garis sasaran tegak lurus arah pole; tekukan tetap mengarah
            # ke sisi pole dan tidak menghasilkan cross product nol palsu.
            pole_angle = atan2(pole_point[1] - ry, pole_point[0] - rx)
            direction_angle = pole_angle + radians(90.0)
            sign = -1
        else:
            direction_angle = radians(90.0 * bend_direction)
            sign = bend_direction
    else:
        direction_angle = atan2(dy, dx)
        if pole_point is not None:
            cross = dx * (pole_point[1] - ry) - dy * (pole_point[0] - rx)
            sign = 1 if cross >= 0 else -1
        else:
            sign = bend_direction

    target_x = rx + cos(direction_angle) * distance
    target_y = ry + sin(direction_angle) * distance
    cosine = (l1 * l1 + distance * distance - l2 * l2) / (2.0 * l1 * distance)
    offset = acos(max(-1.0, min(1.0, cosine)))

    upper_angle = direction_angle + sign * offset
    joint_x = rx + cos(upper_angle) * l1
    joint_y = ry + sin(upper_angle) * l1
    lower_angle = atan2(target_y - joint_y, target_x - joint_x)

    return TwoBoneSolution(
        root=(rx, ry),
        joint=(joint_x, joint_y),
        target=(target_x, target_y),
        requested_target=(tx, ty),
        upper_angle=upper_angle,
        lower_angle=lower_angle,
        reachable=reachable,
        distance=distance,
    )


def sudut_lokal(solution: TwoBoneSolution, parent_world_angle: float = 0.0) -> tuple[float, float]:
    """Kembalikan rotasi lokal ruas atas dan bawah dalam radian."""
    if not isfinite(parent_world_angle):
        raise KinematicsError("Sudut induk harus finite.")
    return solution.upper_angle - parent_world_angle, solution.lower_angle - solution.upper_angle


def pose_delta_for_limb(
    rig: CharacterRig,
    upper_node_id: str,
    lower_node_id: str,
    solution: TwoBoneSolution,
    pose_parent_id: str | None = None,
) -> dict[str, PoseTransform]:
    """Terjemahkan hasil IK menjadi delta rotasi lokal dua node pada satu rantai.

    Ruas bawah boleh dipisahkan dari ruas atas oleh simpul pivot transform-only
    seperti siku atau lutut. Solusi IK dihitung dalam ruang dunia lalu diubah
    menjadi rotasi lokal relatif terhadap orientasi dasar rig.
    """
    nodes = {node.id: node for node in rig.definition.nodes}
    upper = nodes.get(upper_node_id)
    lower = nodes.get(lower_node_id)
    if upper is None or lower is None:
        raise KinematicsError("Node ruas atas atau bawah tidak ditemukan.")
    evaluated = {node.id: node for node in rig.evaluate(pose_parent_id)}
    if upper_node_id not in evaluated or lower_node_id not in evaluated:
        raise KinematicsError("Transformasi ruas IK tidak ditemukan.")

    # Pastikan ruas bawah berada di dalam cabang ruas atas, walau terdapat
    # simpul pivot transform-only (misalnya siku) di antaranya.
    cursor = lower.parent_id
    while cursor is not None and cursor != upper_node_id:
        cursor = nodes[cursor].parent_id
    if cursor != upper_node_id:
        raise KinematicsError("Ruas bawah harus menjadi turunan ruas atas.")

    def sudut_parent(node_id: str) -> float:
        parent_id = nodes[node_id].parent_id
        if parent_id is None:
            return 0.0
        parent = evaluated.get(parent_id)
        if parent is None:
            raise KinematicsError("Transformasi parent ruas IK tidak ditemukan.")
        a, b, c, d = parent.world_matrix[:4]
        skala_x = hypot(a, b)
        skala_y = hypot(c, d)
        hasil_kali = a * c + b * d
        toleransi = 1e-6 * max(1.0, skala_x * skala_y)
        if (
            abs(skala_x - skala_y) > toleransi
            or abs(hasil_kali) > toleransi
        ):
            raise KinematicsError(
                "pose_delta_for_limb hanya mendukung parent dengan rotasi dan "
                "skala seragam. Skala non-uniform atau shear mengubah arah "
                "sumbu lokal sehingga tidak dapat diwakili oleh delta rotasi saja."
            )
        return atan2(b, a)

    upper_local_target = solution.upper_angle - sudut_parent(upper_node_id)
    upper_delta = upper_local_target - radians(upper.rotation_deg)
    # Parent ruas bawah ikut berputar bersama ruas atas. Koreksi ini penting
    # ketika node siku eksplisit berada di antara kedua geometri segmen.
    lower_parent_target = sudut_parent(lower_node_id) + upper_delta
    lower_local_target = solution.lower_angle - lower_parent_target

    return {
        upper_node_id: PoseTransform(
            rotation_deg=degrees(upper_delta),
        ),
        lower_node_id: PoseTransform(
            rotation_deg=degrees(lower_local_target) - lower.rotation_deg,
        ),
    }
