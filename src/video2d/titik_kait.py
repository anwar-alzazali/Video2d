"""Kontrak anchor universal untuk karakter, benda, dan lingkungan."""

from __future__ import annotations

from dataclasses import dataclass, replace
from math import atan2, cos, degrees, hypot, isfinite, radians, sin
from typing import Any, Mapping, Sequence


Affine2D = tuple[float, float, float, float, float, float]
IDENTITAS_AFFINE: Affine2D = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


class UniversalAnchorError(ValueError):
    """Kesalahan definisi, transformasi, atau hubungan anchor universal."""


@dataclass(frozen=True, slots=True)
class AnchorDefinition:
    """Satu titik/area kait dalam ruang lokal aset, tanpa asumsi jenis aset."""

    id: str
    x: float
    y: float
    orientation_deg: float | None = None
    tags: tuple[str, ...] = ()
    compatibility: tuple[str, ...] = ()
    radius: float = 0.0
    max_connections: int | None = None
    metadata: tuple[tuple[str, Any], ...] = ()

    @classmethod
    def from_dict(cls, values: Mapping[str, Any]) -> "AnchorDefinition":
        position = values.get("position") or values
        try:
            result = cls(
                id=str(values["id"]),
                x=float(position["x"]),
                y=float(position["y"]),
                orientation_deg=(
                    None if values.get("orientation", values.get("orientation_deg")) is None
                    else float(values.get("orientation", values.get("orientation_deg")))
                ),
                tags=tuple(str(item) for item in values.get("tags", ())),
                compatibility=tuple(str(item) for item in values.get("compatibility", ())),
                radius=float(values.get("radius", 0.0)),
                max_connections=(
                    None if values.get("max_connections") is None
                    else int(values["max_connections"])
                ),
                metadata=tuple(sorted(
                    (str(key), value)
                    for key, value in (values.get("metadata") or {}).items()
                )),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise UniversalAnchorError(f"Definisi anchor tidak valid: {error}") from error
        _validate_anchor(result)
        return result


def _validate_anchor(anchor: AnchorDefinition) -> None:
    if not anchor.id.strip():
        raise UniversalAnchorError("ID anchor tidak boleh kosong.")
    numeric = (anchor.x, anchor.y, anchor.radius)
    if anchor.orientation_deg is not None:
        numeric += (anchor.orientation_deg,)
    if not all(isfinite(value) for value in numeric):
        raise UniversalAnchorError(f"Nilai anchor '{anchor.id}' harus finite.")
    if anchor.radius < 0:
        raise UniversalAnchorError(f"Radius anchor '{anchor.id}' tidak boleh negatif.")
    if anchor.max_connections is not None and anchor.max_connections < 1:
        raise UniversalAnchorError(
            f"Kapasitas anchor '{anchor.id}' harus minimal satu atau tidak dibatasi."
        )
    if any(not item.strip() for item in (*anchor.tags, *anchor.compatibility)):
        raise UniversalAnchorError(f"Tag anchor '{anchor.id}' tidak boleh kosong.")
    if len(set(anchor.tags)) != len(anchor.tags):
        raise UniversalAnchorError(f"Tag anchor '{anchor.id}' duplikat.")
    if len(set(anchor.compatibility)) != len(anchor.compatibility):
        raise UniversalAnchorError(f"Kompatibilitas anchor '{anchor.id}' duplikat.")


def _validate_matrix(matrix: Affine2D) -> None:
    if len(matrix) != 6 or not all(isfinite(float(value)) for value in matrix):
        raise UniversalAnchorError("Matriks dunia anchor harus enam nilai finite.")
    a, b, c, d, _, _ = matrix
    if abs(a * d - b * c) < 1e-12:
        raise UniversalAnchorError("Matriks dunia anchor tidak boleh singular.")


def _kali(kiri: Affine2D, kanan: Affine2D) -> Affine2D:
    a, b, c, d, tx, ty = kiri
    e, f, g, h, ux, uy = kanan
    return (
        a * e + c * f, b * e + d * f,
        a * g + c * h, b * g + d * h,
        a * ux + c * uy + tx, b * ux + d * uy + ty,
    )


def _titik_dunia(matrix: Affine2D, x: float, y: float) -> tuple[float, float]:
    a, b, c, d, tx, ty = matrix
    return a * x + c * y + tx, b * x + d * y + ty


def _orientasi_dunia(matrix: Affine2D, orientation_deg: float | None) -> float | None:
    if orientation_deg is None:
        return None
    a, b, c, d, _, _ = matrix
    angle = radians(orientation_deg)
    vx = a * cos(angle) + c * sin(angle)
    vy = b * cos(angle) + d * sin(angle)
    if hypot(vx, vy) < 1e-12:
        raise UniversalAnchorError("Orientasi anchor tidak dapat ditransformasikan.")
    return degrees(atan2(vy, vx))


@dataclass(frozen=True, slots=True)
class AnchorAsset:
    """Kumpulan anchor satu aset/komponen beserta transformasi instance dunianya."""

    id: str
    anchors: tuple[AnchorDefinition, ...]
    world_matrix: Affine2D = IDENTITAS_AFFINE

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise UniversalAnchorError("ID aset anchor tidak boleh kosong.")
        _validate_matrix(self.world_matrix)
        for anchor in self.anchors:
            _validate_anchor(anchor)
        ids = [anchor.id for anchor in self.anchors]
        if len(ids) != len(set(ids)):
            raise UniversalAnchorError(f"ID anchor aset '{self.id}' duplikat.")

    def get_anchor(self, anchor_id: str) -> AnchorDefinition:
        for anchor in self.anchors:
            if anchor.id == anchor_id:
                return anchor
        raise UniversalAnchorError(
            f"Anchor '{anchor_id}' tidak ditemukan pada aset '{self.id}'."
        )


@dataclass(frozen=True, slots=True)
class ResolvedAnchor:
    asset_id: str
    anchor_id: str
    x: float
    y: float
    orientation_deg: float | None
    tags: tuple[str, ...]
    compatibility: tuple[str, ...]
    radius: float
    max_connections: int | None
    metadata: tuple[tuple[str, Any], ...] = ()


def resolve_anchor(asset: AnchorAsset, anchor_id: str) -> ResolvedAnchor:
    """Evaluasi anchor lokal menjadi posisi dan orientasi ruang dunia."""
    anchor = asset.get_anchor(anchor_id)
    x, y = _titik_dunia(asset.world_matrix, anchor.x, anchor.y)
    orientation = _orientasi_dunia(asset.world_matrix, anchor.orientation_deg)
    a, b, c, d, _, _ = asset.world_matrix
    # Radius dunia memakai singular value terbesar agar area lingkaran lokal
    # tetap terwakili secara konservatif setelah skala non-uniform/shear.
    jumlah = a * a + b * b + c * c + d * d
    determinan = a * d - b * c
    diskriminan = max(0.0, jumlah * jumlah - 4.0 * determinan * determinan)
    faktor_radius = ((jumlah + diskriminan ** 0.5) / 2.0) ** 0.5
    radius = anchor.radius * faktor_radius
    if not all(isfinite(value) for value in (x, y, radius)):
        raise UniversalAnchorError(
            f"Transformasi anchor '{asset.id}.{anchor.id}' menghasilkan nilai non-finite."
        )
    return ResolvedAnchor(
        asset_id=asset.id, anchor_id=anchor.id, x=x, y=y,
        orientation_deg=orientation, tags=anchor.tags,
        compatibility=anchor.compatibility, radius=radius,
        max_connections=anchor.max_connections, metadata=anchor.metadata,
    )


def anchors_compatible(
    first: ResolvedAnchor,
    second: ResolvedAnchor,
    required_tags: Sequence[str] = (),
) -> bool:
    """Kompatibel bila kategori koneksi beririsan dan tag wajib ada di keduanya."""
    if not set(first.compatibility).intersection(second.compatibility):
        return False
    required = set(required_tags)
    return required.issubset(first.tags) and required.issubset(second.tags)


@dataclass(frozen=True, slots=True)
class AnchorConstraint:
    """Constraint dasar; tidak menjalankan simulasi atau penjadwalan gerak."""

    lock_position: bool = True
    lock_orientation: bool = False
    position_tolerance: float = 0.01
    orientation_tolerance_deg: float = 1.0
    use_contact_radius: bool = False

    def __post_init__(self) -> None:
        values = (self.position_tolerance, self.orientation_tolerance_deg)
        if not all(isfinite(value) and value >= 0 for value in values):
            raise UniversalAnchorError("Toleransi constraint harus finite dan non-negatif.")


@dataclass(frozen=True, slots=True)
class AnchorLink:
    source_asset_id: str
    source_anchor_id: str
    target_asset_id: str
    target_anchor_id: str
    constraint: AnchorConstraint = AnchorConstraint()
    required_tags: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class AnchorInteraction:
    """Satu interaksi dapat memuat satu atau banyak pasangan anchor."""

    id: str
    links: tuple[AnchorLink, ...]

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.links:
            raise UniversalAnchorError("Interaksi wajib memiliki ID dan minimal satu link.")
        for link in self.links:
            identifiers = (
                link.source_asset_id, link.source_anchor_id,
                link.target_asset_id, link.target_anchor_id,
            )
            if any(not value.strip() for value in identifiers):
                raise UniversalAnchorError("Referensi aset dan anchor pada link tidak boleh kosong.")
            if any(not tag.strip() for tag in link.required_tags):
                raise UniversalAnchorError("Tag wajib pada link tidak boleh kosong.")
            if len(set(link.required_tags)) != len(link.required_tags):
                raise UniversalAnchorError("Tag wajib pada link tidak boleh duplikat.")
        pairs = [
            (link.source_asset_id, link.source_anchor_id,
             link.target_asset_id, link.target_anchor_id)
            for link in self.links
        ]
        if len(pairs) != len(set(pairs)):
            raise UniversalAnchorError("Pasangan link anchor dalam interaksi duplikat.")


def validate_interaction(
    interaction: AnchorInteraction,
    assets: Mapping[str, AnchorAsset],
) -> tuple[tuple[ResolvedAnchor, ResolvedAnchor], ...]:
    """Validasi referensi, kompatibilitas, kapasitas, dan constraint setiap pasangan."""
    penggunaan: dict[tuple[str, str], int] = {}
    pasangan: list[tuple[ResolvedAnchor, ResolvedAnchor]] = []
    for link in interaction.links:
        if link.source_asset_id not in assets or link.target_asset_id not in assets:
            raise UniversalAnchorError(
                f"Interaksi '{interaction.id}' merujuk aset yang tidak ditemukan."
            )
        source = resolve_anchor(assets[link.source_asset_id], link.source_anchor_id)
        target = resolve_anchor(assets[link.target_asset_id], link.target_anchor_id)
        if not anchors_compatible(source, target, link.required_tags):
            raise UniversalAnchorError(
                f"Anchor tidak kompatibel: {source.asset_id}.{source.anchor_id} "
                f"({source.compatibility}) dengan {target.asset_id}.{target.anchor_id} "
                f"({target.compatibility})."
            )
        for item in (source, target):
            key = (item.asset_id, item.anchor_id)
            penggunaan[key] = penggunaan.get(key, 0) + 1
            if item.max_connections is not None and penggunaan[key] > item.max_connections:
                raise UniversalAnchorError(
                    f"Kapasitas anchor terlampaui: {item.asset_id}.{item.anchor_id}."
                )
        if link.constraint.lock_position:
            jarak = hypot(source.x - target.x, source.y - target.y)
            toleransi = link.constraint.position_tolerance
            if link.constraint.use_contact_radius:
                toleransi += source.radius + target.radius
            if jarak > toleransi:
                raise UniversalAnchorError(
                    f"Constraint posisi tidak terpenuhi pada {source.asset_id}.{source.anchor_id} "
                    f"dan {target.asset_id}.{target.anchor_id}: jarak={jarak:.6f}."
                )
        if link.constraint.lock_orientation:
            if source.orientation_deg is None or target.orientation_deg is None:
                raise UniversalAnchorError(
                    "Constraint orientasi memerlukan orientasi pada kedua anchor."
                )
            selisih = abs((source.orientation_deg - target.orientation_deg + 180) % 360 - 180)
            if selisih > link.constraint.orientation_tolerance_deg:
                raise UniversalAnchorError(
                    f"Constraint orientasi tidak terpenuhi: selisih={selisih:.6f} derajat."
                )
        pasangan.append((source, target))
    return tuple(pasangan)


def align_anchor_assets(
    source_asset: AnchorAsset,
    source_anchor_id: str,
    target_asset: AnchorAsset,
    target_anchor_id: str,
    constraint: AnchorConstraint = AnchorConstraint(),
) -> AnchorAsset:
    """Hitung transformasi target yang menyelaraskan satu pasangan anchor."""
    source = resolve_anchor(source_asset, source_anchor_id)
    target = resolve_anchor(target_asset, target_anchor_id)
    if not anchors_compatible(source, target):
        raise UniversalAnchorError(
            f"Anchor tidak kompatibel: {source.asset_id}.{source.anchor_id} "
            f"dan {target.asset_id}.{target.anchor_id}."
        )
    matrix = target_asset.world_matrix
    a, b, c, d, tx, ty = matrix
    posisi_target_awal = (target.x, target.y)
    if constraint.lock_orientation:
        if source.orientation_deg is None or target.orientation_deg is None:
            raise UniversalAnchorError("Penyelarasan orientasi memerlukan dua orientasi.")
        delta = radians(source.orientation_deg - target.orientation_deg)
        ca, sa = cos(delta), sin(delta)
        a, b, c, d = ca * a - sa * b, sa * a + ca * b, ca * c - sa * d, sa * c + ca * d
    anchor_lokal = target_asset.get_anchor(target_anchor_id)
    if constraint.lock_position:
        tx = source.x - (a * anchor_lokal.x + c * anchor_lokal.y)
        ty = source.y - (b * anchor_lokal.x + d * anchor_lokal.y)
    elif constraint.lock_orientation:
        # Rotasi dilakukan mengitari anchor target agar posisinya tidak bergeser.
        tx = posisi_target_awal[0] - (a * anchor_lokal.x + c * anchor_lokal.y)
        ty = posisi_target_awal[1] - (b * anchor_lokal.x + d * anchor_lokal.y)
    return replace(target_asset, world_matrix=(a, b, c, d, tx, ty))




def anchor_asset_from_rig(
    rig: Any,
    asset_id: str,
    node_id: str,
    *,
    pose_id: str | None = None,
    node_transforms: Mapping[str, Any] | None = None,
    instance_matrix: Affine2D = IDENTITAS_AFFINE,
    metadata: Mapping[str, AnchorDefinition] | None = None,
) -> AnchorAsset:
    """Adaptasi anchor geometri node CharacterRig ke kontrak anchor universal."""
    _validate_matrix(instance_matrix)
    node = next(
        (item for item in rig.definition.nodes if item.id == node_id),
        None,
    )
    if node is None:
        raise UniversalAnchorError(f"Node karakter tidak ditemukan: {node_id}.")
    evaluated = next(
        (item for item in rig.evaluate(pose_id, dict(node_transforms or {})) if item.id == node_id),
        None,
    )
    if evaluated is None:
        raise UniversalAnchorError(f"Node karakter tidak dievaluasi: {node_id}.")
    world = _kali(instance_matrix, evaluated.world_matrix)
    definitions: list[AnchorDefinition] = []
    for anchor_id, x, y in node.anchors:
        extra = (metadata or {}).get(anchor_id)
        if extra is None:
            definitions.append(AnchorDefinition(id=anchor_id, x=x, y=y))
        else:
            definitions.append(replace(extra, id=anchor_id, x=x, y=y))
    return AnchorAsset(id=asset_id, anchors=tuple(definitions), world_matrix=world)


def anchor_assets_from_rig(
    rig: Any,
    asset_id: str,
    *,
    pose_id: str | None = None,
    node_transforms: Mapping[str, Any] | None = None,
    instance_matrix: Affine2D = IDENTITAS_AFFINE,
    metadata_by_node: Mapping[str, Mapping[str, AnchorDefinition]] | None = None,
) -> dict[str, AnchorAsset]:
    """Buat satu AnchorAsset per node, memakai matriks dunia node yang benar.

    Anchor dari node berbeda tidak boleh digabung di bawah satu matriks:
    setiap ruas anatomi memiliki transformasi hasil evaluasi tersendiri.
    Kunci hasil memakai `asset_id:node_id` agar referensi link tetap unik.
    """
    _validate_matrix(instance_matrix)
    evaluated_nodes = {item.id: item for item in rig.evaluate(pose_id, dict(node_transforms or {}))}
    result: dict[str, AnchorAsset] = {}
    for node in rig.definition.nodes:
        evaluated = evaluated_nodes.get(node.id)
        if evaluated is None:
            raise UniversalAnchorError(
                f"Node karakter tidak dievaluasi: {node.id}."
            )
        world = _kali(instance_matrix, evaluated.world_matrix)
        definitions = []
        node_metadata = (metadata_by_node or {}).get(node.id, {})
        for anchor_id, x, y in node.anchors:
            extra = node_metadata.get(anchor_id)
            definitions.append(
                AnchorDefinition(id=anchor_id, x=x, y=y)
                if extra is None
                else replace(extra, id=anchor_id, x=x, y=y)
            )
        if definitions:
            key = f"{asset_id}:{node.id}"
            result[key] = AnchorAsset(
                id=key, anchors=tuple(definitions), world_matrix=world
            )
    return result
