"""Backend Skia untuk komposisi aset raster, vektor, dan rig karakter."""

from __future__ import annotations

import json
from io import BytesIO
from video2d.characters.model import PoseTransform
from math import cos, radians, sin
from pathlib import Path

import cairosvg
import skia
from PIL import Image, ImageColor

from video2d.assets import AssetError, AssetRecord, AssetRegistry, instance_world_matrix
from video2d.characters import CharacterDefinition, CharacterRig
from video2d.scene import Scene, scene_transform_matrix
from video2d.environment import (
    EnvironmentDefinition, EnvironmentInstance, environment_scene_instances,
)
from video2d.effects import (
    EffectsDefinition, EffectsInstance, EffectsError, validate_effects,
)
from video2d.particles import ParticleEmitter, ParticleError
from video2d.camera import Camera
from video2d.motion import Motion, MotionEvaluator, apply_motion_to_scene, node_motion_for_instance


class RenderError(ValueError):
    """Kesalahan saat aset atau instance tidak dapat dirender."""


Affine2D = tuple[float, float, float, float, float, float]


def _multiply(left: Affine2D, right: Affine2D) -> Affine2D:
    a, b, c, d, tx, ty = left
    e, f, g, h, ux, uy = right
    return (
        a * e + c * f, b * e + d * f,
        a * g + c * h, b * g + d * h,
        a * ux + c * uy + tx, b * ux + d * uy + ty,
    )


def _scene_matrix(transform) -> Affine2D:
    """Gunakan matriks SceneInstance yang sama dengan adapter anchor karakter."""
    return scene_transform_matrix(transform)


def _warna(nilai):
    if isinstance(nilai, str):
        merah, hijau, biru, alfa = ImageColor.getcolor(nilai, "RGBA")
        return skia.ColorSetARGB(alfa, merah, hijau, biru)
    merah, hijau, biru, alfa = nilai
    return skia.ColorSetARGB(alfa, merah, hijau, biru)


def _load_asset(
    asset: AssetRecord,
    asset_cache: dict[tuple[str, str], skia.Image] | None = None,
) -> skia.Image:
    """Dekode aset; hasil sukses dapat dipakai ulang selama umur cache."""
    cache_key = (asset.type, str(asset.path))
    if asset_cache is not None and cache_key in asset_cache:
        return asset_cache[cache_key]
    try:
        if asset.type == "vector":
            data = cairosvg.svg2png(url=str(asset.path))
        elif asset.type == "raster":
            data = asset.path.read_bytes()
        else:
            raise RenderError(
                f"Tipe aset belum didukung sebagai geometri: {asset.type}"
            )
        # Data eksplisit dimiliki Skia agar buffer bytes lokal tidak berumur pendek.
        encoded_data = skia.Data.MakeWithCopy(data)
        image = skia.Image.MakeFromEncoded(encoded_data)
        if image is None:
            raise RenderError(f"Aset gagal didekode Skia: {asset.source}")
        if asset_cache is not None:
            asset_cache[cache_key] = image
        return image
    except RenderError:
        raise
    except Exception as error:
        raise RenderError(
            f"Aset gagal dibaca: {asset.source}: {error}"
        ) from error


def _matriks(matrix: Affine2D) -> skia.Matrix:
    a, b, c, d, tx, ty = matrix
    return skia.Matrix.MakeAll(
        a, c, tx,
        b, d, ty,
        0.0, 0.0, 1.0,
    )


def _gambar(
    canvas: skia.Canvas,
    image: skia.Image,
    matrix: Affine2D,
    opacity: float = 1.0,
    blend_mode=None,
) -> None:
    a, b, c, d, _, _ = matrix
    if abs(a * d - b * c) < 1e-12:
        raise RenderError("Transformasi menghasilkan matriks singular.")
    paint = skia.Paint(AntiAlias=True)
    paint.setAlphaf(max(0.0, min(1.0, opacity)))
    if blend_mode is not None:
        paint.setBlendMode(blend_mode)
    canvas.save()
    canvas.concat(_matriks(matrix))
    canvas.drawImage(image, 0, 0, skia.SamplingOptions(), paint)
    canvas.restore()


def _load_rig(asset: AssetRecord) -> CharacterRig:
    try:
        with asset.path.open("r", encoding="utf-8") as source:
            definition = CharacterDefinition.from_dict(json.load(source))
        return CharacterRig(definition)
    except (OSError, json.JSONDecodeError, KeyError, TypeError, AttributeError) as error:
        raise RenderError(
            f"Definisi rig gagal dibaca: {asset.source}: {error}"
        ) from error


def _render_character(
    canvas: skia.Canvas,
    registry: AssetRegistry,
    rig_asset: AssetRecord,
    scene_transform,
    pose_id: str | None,
    node_transforms: dict[str, PoseTransform] | None = None,
    asset_cache: dict[tuple[str, str], skia.Image] | None = None,
) -> None:
    rig = _load_rig(rig_asset)
    try:
        rig.validate_assets(registry)
        evaluated = rig.evaluate(pose_id, node_transforms)
    except (AssetError, ValueError) as error:
        raise RenderError(
            f"Rig karakter '{rig.definition.id}' tidak valid: {error}"
        ) from error

    root_matrix = _scene_matrix(scene_transform)
    for node in evaluated:
        if node.asset_id is None:
            continue
        visual = _load_asset(registry.get(node.asset_id), asset_cache)
        definition_node = next(
            item for item in rig.definition.nodes if item.id == node.id
        )
        try:
            rig.validate_asset_dimensions(
                definition_node, visual.width(), visual.height()
            )
        except ValueError as error:
            raise RenderError(
                f"Geometri aset node '{node.id}' pada rig "
                f"'{rig.definition.id}' tidak konsisten: {error}"
            ) from error
        _gambar(
            canvas, visual, _multiply(root_matrix, node.world_matrix),
            scene_transform.opacity,
        )



def _pose_deltas(values: dict[str, dict[str, float]]) -> dict[str, PoseTransform]:
    """Ubah track node menjadi delta pose lokal yang dikonsumsi CharacterRig."""
    result = {}
    for node_id, properties in values.items():
        unsupported = set(properties) - {"x", "y", "rotation_deg", "scale_x", "scale_y"}
        if unsupported:
            raise RenderError(
                f"Properti gerak node '{node_id}' belum didukung: {sorted(unsupported)}"
            )
        result[node_id] = PoseTransform(
            x=properties.get("x", 0.0),
            y=properties.get("y", 0.0),
            rotation_deg=properties.get("rotation_deg", 0.0),
            scale_x=properties.get("scale_x", 1.0),
            scale_y=properties.get("scale_y", 1.0),
        )
    return result

def render_scene(
    project: dict,
    scene: dict,
    project_root: Path,
    *,
    character_poses: dict[str, str] | None = None,
    motion_frame=None,
    frame: int | None = None,
    environments: tuple[tuple[EnvironmentDefinition, EnvironmentInstance], ...] = (),
    effects: tuple[tuple[EffectsDefinition, EffectsInstance], ...] = (),
    particle_emitters: tuple[ParticleEmitter, ...] = (),
    particle_frame: int | None = None,
    camera: Camera | None = None,
    asset_cache: dict[tuple[str, str], skia.Image] | None = None,
) -> Image.Image:
    """Render satu adegan dengan Skia, lalu kembalikan frame RGBA Pillow.

    Pillow hanya menjadi format pertukaran hasil untuk kompatibilitas API.
    Transformasi, rasterisasi bitmap, dan komposisi layer dikerjakan Skia.
    """
    width = int(project["project"]["width"])
    height = int(project["project"]["height"])
    surface = skia.Surface(width, height)
    canvas = surface.getCanvas()
    background = project["project"].get("background")
    canvas.clear(_warna(background) if background else skia.ColorSetARGB(0, 0, 0, 0))
    if camera is not None:
        canvas.concat(_matriks(camera.matrix(width, height)))

    try:
        registry = AssetRegistry.from_project(project, project_root)
    except AssetError as error:
        raise RenderError(str(error)) from error

    if motion_frame is not None and frame is not None:
        raise RenderError("Gunakan motion_frame atau frame, bukan keduanya.")
    if frame is not None and scene.get("motions"):
        try:
            motions = tuple(Motion.from_dict(item) for item in scene["motions"])
            motion_frame = MotionEvaluator(motions).evaluate(frame)
        except ValueError as error:
            raise RenderError(f"Spesifikasi gerakan adegan tidak valid: {error}") from error
    scene_model = Scene.from_dict(scene)
    faktor_parallax = {
        f"{environment_instance.id}.{plane.id}": plane.depth_factor
        for definition, environment_instance in environments
        for plane in definition.planes
    }
    if environments:
        tambahan = tuple(
            scene_instance
            for definition, instance in environments
            for scene_instance in environment_scene_instances(definition, instance, registry)
        )
        id_ada = {item.id for item in scene_model.instances}
        id_baru = [item.id for item in tambahan]
        if len(id_baru) != len(set(id_baru)) or id_ada.intersection(id_baru):
            raise RenderError("ID instance lingkungan bertabrakan dengan instance Scene.")
        scene_model = Scene(
            id=scene_model.id,
            duration_frames=scene_model.duration_frames,
            instances=scene_model.instances + tambahan,
        )
    efek_target = {}
    if effects:
        ids_scene = {item.id: item for item in scene_model.instances}
        for definition, instance in effects:
            try:
                validate_effects(definition, instance, registry)
            except EffectsError as error:
                raise RenderError(str(error)) from error
            if instance.target_instance_id not in ids_scene:
                raise RenderError(
                    f"Target efek tidak ditemukan di Scene: {instance.target_instance_id}"
                )
            if registry.get(ids_scene[instance.target_instance_id].asset_id).type == "rig":
                raise RenderError("Efek bayangan dan mask belum mendukung target rig karakter.")
            if instance.target_instance_id in efek_target:
                raise RenderError(
                    f"Lebih dari satu definisi efek diterapkan ke instance: {instance.target_instance_id}"
                )
            efek_target[instance.target_instance_id] = definition
    if motion_frame is not None:
        try:
            scene_model = apply_motion_to_scene(scene_model, motion_frame)
        except ValueError as error:
            raise RenderError(f"Hasil gerakan tidak dapat diterapkan ke Scene: {error}") from error
    poses = character_poses or {}
    composed_motion = motion_frame.by_target() if motion_frame is not None else {}
    for instance in scene_model.ordered_instances():
        asset = registry.get(instance.asset_id)
        canvas.save()
        if camera is not None:
            faktor = faktor_parallax.get(instance.id, 1.0)
            # Faktor kedalaman mengurangi perpindahan pusat kamera relatif
            # terhadap pusat viewport, bukan relatif terhadap titik dunia nol.
            canvas.translate(
                (1.0 - faktor) * (camera.center_x - width / 2),
                (1.0 - faktor) * (camera.center_y - height / 2),
            )
        node_values = (
            node_motion_for_instance(motion_frame, instance.id, composed_motion)
            if motion_frame is not None else {}
        )
        if asset.type == "rig":
            _render_character(
                canvas, registry, asset, instance.transform, poses.get(instance.id),
                _pose_deltas(node_values), asset_cache,
            )
            canvas.restore()
            continue
        if node_values:
            raise RenderError(
                f"Target node gerakan hanya dapat digunakan pada instance rig: "
                f"'{instance.id}'."
            )

        visual = _load_asset(asset, asset_cache)
        transform = instance.transform
        effect = efek_target.get(instance.id)
        # Matriks ini juga dipakai adapter Universal Anchor; tidak ada
        # transformasi gambar dan anchor yang dihitung secara terpisah.
        matrix = instance_world_matrix(
            asset, instance, image_size=(visual.width(), visual.height())
        )
        if effect is not None and effect.shadow is not None:
            bayangan = effect.shadow
            shadow_paint = skia.Paint(AntiAlias=True)
            shadow_paint.setAlphaf(bayangan.opacity * transform.opacity)
            shadow_paint.setImageFilter(skia.ImageFilters.DropShadow(
                bayangan.offset_x, bayangan.offset_y,
                bayangan.blur_radius, bayangan.blur_radius,
                _warna(bayangan.color),
            ))
            canvas.save()
            canvas.concat(_matriks(matrix))
            canvas.drawImage(visual, 0, 0, skia.SamplingOptions(), shadow_paint)
            canvas.restore()

        if effect is not None and effect.mask is not None:
            mask_asset = registry.get(effect.mask.asset_id)
            mask_image = _load_asset(mask_asset, asset_cache)
            canvas.saveLayer(None, None)
            _gambar(canvas, visual, matrix, transform.opacity)
            mode = (
                skia.BlendMode.kDstIn
                if effect.mask.mode == "alpha"
                else skia.BlendMode.kDstOut
            )
            _gambar(canvas, mask_image, matrix, 1.0, blend_mode=mode)
            canvas.restore()
        else:
            _gambar(canvas, visual, matrix, transform.opacity)
        canvas.restore()

    if particle_emitters and particle_frame is None:
        raise RenderError("particle_frame wajib ditentukan saat emitter partikel digunakan.")
    if particle_emitters:
        ids_emitter = [emitter.id for emitter in particle_emitters]
        if len(ids_emitter) != len(set(ids_emitter)):
            raise RenderError("ID emitter partikel harus unik pada satu pemanggilan render.")
        for emitter in particle_emitters:
            try:
                states = emitter.evaluate(particle_frame)
            except ParticleError as error:
                raise RenderError(str(error)) from error
            for state in states:
                paint = skia.Paint(AntiAlias=True)
                paint.setColor(_warna(state.color))
                paint.setAlphaf(state.opacity)
                canvas.drawCircle(state.x, state.y, state.radius, paint)

    snapshot = surface.makeImageSnapshot()
    png = snapshot.encodeToData()
    if png is None:
        raise RenderError("Skia gagal mengodekan frame hasil render.")
    return Image.open(BytesIO(bytes(png))).convert("RGBA")
