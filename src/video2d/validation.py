"""Validasi struktur dan konsistensi referensi spesifikasi Video2d."""

from __future__ import annotations

import json
from math import isfinite
from importlib.resources import files
from pathlib import Path, PurePosixPath
from typing import Any

from jsonschema import Draft202012Validator

from video2d.motion import Motion, MotionError, MotionEvaluator


def load_schema(schema_path: Path | None = None) -> dict[str, Any]:
    """Memuat JSON Schema resmi dari paket atau path yang diberikan."""
    if schema_path is not None:
        with schema_path.open("r", encoding="utf-8") as file:
            schema = json.load(file)
    else:
        schema_resource = files("video2d").joinpath("schema", "project.schema.json")
        with schema_resource.open("r", encoding="utf-8") as file:
            schema = json.load(file)
    Draft202012Validator.check_schema(schema)
    return schema


def _format_path(parts: Any) -> str:
    path = "$"
    for part in parts:
        path += f"[{part}]" if isinstance(part, int) else f".{part}"
    return path


def _duplicate_errors(values: list[str], location: str, label: str) -> list[str]:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for value in values:
        if value in seen:
            duplicates.add(value)
        seen.add(value)
    return [
        f"{location}: {label} '{value}' digunakan lebih dari sekali"
        for value in sorted(duplicates)
    ]


def _source_path_error(source: str) -> str | None:
    """Memastikan sumber aset berupa path relatif yang aman lintas platform."""
    if source.startswith(("http://", "https://", "//")):
        return "harus berupa path relatif lokal, bukan URL atau path jaringan"
    if "\\" in source or ":" in source:
        return "path tidak boleh memuat backslash atau awalan drive"
    path = PurePosixPath(source)
    if path.is_absolute() or any(part == ".." for part in path.parts):
        return "path tidak boleh absolut atau melakukan traversal"
    return None


def _non_finite_errors(value: Any, location: str = "$") -> list[str]:
    """Menolak NaN/Infinity di seluruh struktur sebelum JSON Schema memeriksanya."""
    errors: list[str] = []
    if isinstance(value, float) and not isfinite(value):
        return [f"{location}: angka harus finite, bukan NaN atau Infinity"]
    if isinstance(value, dict):
        for key, child in value.items():
            errors.extend(_non_finite_errors(child, f"{location}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            errors.extend(_non_finite_errors(child, f"{location}[{index}]"))
    return errors


def validate_project(
    project: dict[str, Any],
    schema_path: Path | None = None,
) -> list[str]:
    """Mengembalikan daftar kesalahan; daftar kosong berarti spesifikasi valid."""
    finite_errors = _non_finite_errors(project)
    if finite_errors:
        return sorted(finite_errors)

    if isinstance(project, dict) and project.get("version") == "1.0.0":
        scenes = project.get("scenes", [])
        if isinstance(scenes, list):
            for scene_index, scene in enumerate(scenes):
                if isinstance(scene, dict) and "motions" in scene:
                    return [
                        f"$.scenes[{scene_index}].motions: gerakan memerlukan kontrak 1.1.0"
                    ]

    validator = Draft202012Validator(load_schema(schema_path))
    errors = [
        f"{_format_path(error.absolute_path)}: {error.message}"
        for error in validator.iter_errors(project)
    ]
    if errors:
        return sorted(errors)

    for scene_index, scene in enumerate(project["scenes"]):
        motions = scene.get("motions", [])
        if motions and project.get("version") not in {"1.1.0", "1.2.0"}:
            errors.append(
                f"$.scenes[{scene_index}].motions: gerakan memerlukan kontrak 1.1.0 atau lebih baru"
            )
        parsed_motions = []
        known_instances = {item["id"]: item for item in scene["instances"]}
        asset_types = {item["id"]: item["type"] for item in project["assets"]}
        for motion_index, motion_data in enumerate(motions):
            try:
                motion = Motion.from_dict(motion_data)
                parsed_motions.append(motion)
                if motion.duration_frames > scene["duration_frames"]:
                    errors.append(
                        f"$.scenes[{scene_index}].motions[{motion_index}].duration_frames: "
                        "durasi gerakan melebihi durasi adegan"
                    )
                for track_index, track in enumerate(motion.tracks):
                    instance = known_instances.get(track.target_instance)
                    if instance is None:
                        errors.append(
                            f"$.scenes[{scene_index}].motions[{motion_index}]"
                            f".tracks[{track_index}].target_instance: "
                            f"instance '{track.target_instance}' tidak ditemukan"
                        )
                        continue
                    if track.target_node is not None:
                        if asset_types.get(instance["asset"]) != "rig":
                            errors.append(
                                f"$.scenes[{scene_index}].motions[{motion_index}]"
                                f".tracks[{track_index}].target_node: "
                                "target_node hanya didukung pada instance aset rig"
                            )
                        if track.property == "opacity":
                            errors.append(
                                f"$.scenes[{scene_index}].motions[{motion_index}]"
                                f".tracks[{track_index}].property: "
                                "opacity node rig belum didukung"
                            )
            except MotionError as error:
                errors.append(
                    f"$.scenes[{scene_index}].motions[{motion_index}]: {error}"
                )
        try:
            MotionEvaluator(parsed_motions)
        except MotionError as error:
            errors.append(f"$.scenes[{scene_index}].motions: {error}")

    if errors:
        return sorted(errors)

    asset_ids = [asset["id"] for asset in project["assets"]]
    scene_ids = [scene["id"] for scene in project["scenes"]]
    errors.extend(_duplicate_errors(asset_ids, "$.assets", "ID aset"))
    errors.extend(_duplicate_errors(scene_ids, "$.scenes", "ID adegan"))

    known_assets = set(asset_ids)
    for scene_index, scene in enumerate(project["scenes"]):
        instance_ids = [instance["id"] for instance in scene["instances"]]
        errors.extend(
            _duplicate_errors(
                instance_ids,
                f"$.scenes[{scene_index}].instances",
                "ID instance",
            )
        )
        for instance_index, instance in enumerate(scene["instances"]):
            if instance["asset"] not in known_assets:
                errors.append(
                    f"$.scenes[{scene_index}].instances[{instance_index}].asset: "
                    f"referensi aset '{instance['asset']}' tidak ditemukan"
                )

    for asset_index, asset in enumerate(project["assets"]):
        path_error = _source_path_error(asset["source"])
        if path_error:
            errors.append(f"$.assets[{asset_index}].source: {path_error}")

    audio = project.get("audio")
    if audio is not None:
        sources = audio.get("sources", []) if isinstance(audio, dict) else []
        source_ids: set[str] = set()
        for source_index, source in enumerate(sources):
            location = f"$.audio.sources[{source_index}]"
            source_id = source.get("id")
            if source_id in source_ids:
                errors.append(f"{location}.id: ID sumber audio '{source_id}' digunakan lebih dari sekali")
            source_ids.add(source_id)
            if source.get("source_out_seconds", 0) <= source.get("source_in_seconds", 0):
                errors.append(f"{location}: source_out_seconds harus lebih besar dari source_in_seconds")
            path_error = _source_path_error(source.get("path", ""))
            if path_error:
                errors.append(f"{location}.path: {path_error}")
            marker_ids: set[str] = set()
            for marker_index, marker in enumerate(source.get("markers", [])):
                marker_location = f"{location}.markers[{marker_index}]"
                marker_id = marker.get("id")
                if marker_id in marker_ids:
                    errors.append(f"{marker_location}.id: ID marker '{marker_id}' digunakan lebih dari sekali")
                marker_ids.add(marker_id)

    return sorted(errors)


def validate_file(project_path: Path) -> list[str]:
    """Membaca JSON proyek dan memvalidasinya."""
    try:
        with project_path.open("r", encoding="utf-8") as file:
            project = json.load(
                file,
                parse_constant=lambda value: (_ for _ in ()).throw(
                    ValueError(f"konstanta numerik {value} tidak diizinkan")
                ),
            )
    except json.JSONDecodeError as error:
        return [
            f"JSON tidak dapat dibaca: baris {error.lineno}, "
            f"kolom {error.colno}: {error.msg}"
        ]
    except ValueError as error:
        return [f"JSON tidak valid: {error}"]
    except OSError as error:
        return [f"Berkas tidak dapat dibaca: {error}"]

    if not isinstance(project, dict):
        return ["$: dokumen proyek harus berupa objek JSON"]
    return validate_project(project)
