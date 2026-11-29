"""Validasi, dekode, dan mixing sumber audio berbasis Timeline."""

from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path, PurePosixPath
from typing import Any, Mapping

import numpy as np

from video2d.timeline import ProjectTimeline


OUTPUT_SAMPLE_RATE = 48_000


class AudioError(ValueError):
    """Kesalahan sumber, sinkronisasi, atau mixing audio."""


@dataclass(frozen=True, slots=True)
class AudioMarkerPosition:
    """Posisi marker audio pada sumbu sampel keluaran."""

    source_id: str
    marker_id: str
    sample_index: int
    kind: str
    label: str | None = None


@dataclass(frozen=True, slots=True)
class AudioMix:
    """PCM hasil mixing sebelum encoding lossy."""

    samples: np.ndarray
    sample_rate: int = OUTPUT_SAMPLE_RATE
    markers: tuple[AudioMarkerPosition, ...] = ()

    def __post_init__(self) -> None:
        if self.sample_rate != OUTPUT_SAMPLE_RATE:
            raise AudioError("Sample rate AudioMix harus 48.000 Hz.")
        if not isinstance(self.samples, np.ndarray) or self.samples.ndim != 2:
            raise AudioError("Sampel AudioMix harus berupa array dua dimensi.")
        if self.samples.shape[1] != 2:
            raise AudioError("AudioMix harus memiliki dua kanal.")
        if self.samples.dtype != np.float32:
            raise AudioError("Sampel AudioMix harus menggunakan float32.")
        if not np.isfinite(self.samples).all():
            raise AudioError("Sampel AudioMix mengandung nilai non-finite.")


def _decimal(value: Any, label: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise AudioError(f"{label} harus berupa angka finite.")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as error:
        raise AudioError(f"{label} tidak valid.") from error
    if not result.is_finite():
        raise AudioError(f"{label} harus berupa angka finite.")
    return result


def _seconds_to_samples(seconds: Decimal, sample_rate: int) -> int:
    return int((seconds * sample_rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _safe_source_path(root: Path, raw_path: Any) -> Path:
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise AudioError("Path audio wajib berupa teks relatif non-kosong.")
    if "\\" in raw_path or ":" in raw_path or raw_path.startswith(("/", "//")):
        raise AudioError("Path audio harus relatif dan tidak boleh berupa URL atau path absolut.")
    relative = PurePosixPath(raw_path)
    if any(part in {"", ".", ".."} for part in relative.parts):
        raise AudioError("Path audio tidak boleh memuat segmen traversal.")
    resolved_root = root.expanduser().resolve()
    resolved = resolved_root.joinpath(*relative.parts).resolve()
    if resolved_root not in resolved.parents:
        raise AudioError("Path audio keluar dari root proyek.")
    if not resolved.is_file():
        raise AudioError(f"Berkas audio tidak ditemukan: {raw_path}")
    return resolved


class AudioSystem:
    """Menghasilkan satu mix stereo 48 kHz tanpa mengubah Timeline."""

    def __init__(self, ffmpeg: str = "ffmpeg", ffprobe: str = "ffprobe") -> None:
        self.ffmpeg = shutil.which(ffmpeg)
        self.ffprobe = shutil.which(ffprobe)
        if self.ffmpeg is None:
            raise AudioError(f"FFmpeg tidak ditemukan: {ffmpeg}")
        if self.ffprobe is None:
            raise AudioError(f"FFprobe tidak ditemukan: {ffprobe}")

    def _decode(self, path: Path) -> np.ndarray:
        probe = subprocess.run(
            [
                self.ffprobe, "-v", "error", "-select_streams", "a:0",
                "-show_entries", "stream=channels", "-of", "json", str(path),
            ],
            capture_output=True, text=True, check=False,
        )
        if probe.returncode != 0:
            raise AudioError(f"FFprobe gagal membaca {path.name}: {probe.stderr.strip()}")
        try:
            streams = json.loads(probe.stdout).get("streams", [])
            if not streams:
                raise AudioError(f"Tidak ada stream audio pada {path.name}.")
            channels = int(streams[0]["channels"])
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
            raise AudioError(f"Metadata audio tidak valid pada {path.name}.") from error
        if channels not in {1, 2}:
            raise AudioError(f"Sumber {path.name} memiliki {channels} kanal; hanya mono/stereo didukung.")

        decode_command = [
            self.ffmpeg, "-hide_banner", "-loglevel", "error", "-i", str(path),
            "-map", "0:a:0", "-vn",
        ]
        if channels == 1:
            # Duplikasi kanal mono dengan level yang sama; jangan memakai
            # upmix bawaan FFmpeg yang dapat melemahkan amplitudo 3 dB.
            decode_command.extend(["-af", "pan=stereo|c0=c0|c1=c0"])
        decode_command.extend([
            "-ar", str(OUTPUT_SAMPLE_RATE), "-ac", "2",
            "-c:a", "pcm_f32le", "-f", "f32le", "pipe:1",
        ])
        decoded = subprocess.run(
            decode_command, capture_output=True, check=False,
        )
        if decoded.returncode != 0:
            diagnostic = decoded.stderr.decode("utf-8", errors="replace").strip()
            raise AudioError(f"FFmpeg gagal mendekode {path.name}: {diagnostic}")
        if len(decoded.stdout) == 0 or len(decoded.stdout) % 8:
            raise AudioError(f"Hasil dekode audio tidak utuh: {path.name}.")
        samples = np.frombuffer(decoded.stdout, dtype="<f4").reshape(-1, 2).copy()
        if not np.isfinite(samples).all():
            raise AudioError(f"Sumber audio mengandung sampel non-finite: {path.name}.")
        return samples

    def mix(
        self,
        audio_config: Mapping[str, Any],
        project_root: str | Path,
        timeline: ProjectTimeline,
    ) -> AudioMix:
        if not isinstance(audio_config, Mapping):
            raise AudioError("Bagian audio proyek harus berupa objek.")
        sources = audio_config.get("sources")
        if not isinstance(sources, list) or not sources:
            raise AudioError("audio.sources harus berupa array yang tidak kosong.")
        if not isinstance(timeline, ProjectTimeline):
            raise AudioError("AudioSystem memerlukan ProjectTimeline.")
        root = Path(project_root).expanduser().resolve()
        target_samples = timeline.frame_to_sample(timeline.total_frames, OUTPUT_SAMPLE_RATE)
        mixed = np.zeros((target_samples, 2), dtype=np.float64)
        projected_markers: list[AudioMarkerPosition] = []
        source_ids: set[str] = set()

        for index, source in enumerate(sources):
            location = f"audio.sources[{index}]"
            if not isinstance(source, Mapping):
                raise AudioError(f"{location} harus berupa objek.")
            source_id = source.get("id")
            if not isinstance(source_id, str) or not source_id.strip() or source_id in source_ids:
                raise AudioError(f"{location}.id harus unik dan tidak kosong.")
            source_ids.add(source_id)
            path = _safe_source_path(root, source.get("path"))
            source_in = _decimal(source.get("source_in_seconds"), f"{location}.source_in_seconds")
            source_out = _decimal(source.get("source_out_seconds"), f"{location}.source_out_seconds")
            if source_in < 0 or source_out <= source_in:
                raise AudioError(f"{location}: rentang sumber harus memenuhi 0 <= awal < akhir.")
            gain = _decimal(source.get("gain", 1.0), f"{location}.gain")
            if gain < 0:
                raise AudioError(f"{location}.gain tidak boleh negatif.")
            start_frame = source.get("start_frame")
            if isinstance(start_frame, bool) or not isinstance(start_frame, int) or start_frame < 0:
                raise AudioError(f"{location}.start_frame harus integer non-negatif.")

            decoded = self._decode(path)
            decoded_duration = Decimal(len(decoded)) / Decimal(OUTPUT_SAMPLE_RATE)
            if source_out > decoded_duration:
                raise AudioError(f"{location}.source_out_seconds melewati durasi sumber.")
            trim_start = _seconds_to_samples(source_in, OUTPUT_SAMPLE_RATE)
            trim_end = _seconds_to_samples(source_out, OUTPUT_SAMPLE_RATE)
            if trim_end <= trim_start:
                raise AudioError(f"{location}: rentang sumber terlalu pendek setelah kuantisasi sampel.")
            start_sample = timeline.frame_to_sample(start_frame, OUTPUT_SAMPLE_RATE)
            segment = decoded[trim_start:trim_end]
            if start_sample < target_samples:
                count = min(len(segment), target_samples - start_sample)
                if count:
                    mixed[start_sample:start_sample + count] += segment[:count].astype(np.float64) * float(gain)

            markers = source.get("markers", [])
            if not isinstance(markers, list):
                raise AudioError(f"{location}.markers harus berupa array.")
            marker_ids: set[str] = set()
            for marker_index, marker in enumerate(markers):
                marker_location = f"{location}.markers[{marker_index}]"
                if not isinstance(marker, Mapping):
                    raise AudioError(f"{marker_location} harus berupa objek.")
                marker_id = marker.get("id")
                kind = marker.get("kind")
                if not isinstance(marker_id, str) or not marker_id.strip() or marker_id in marker_ids:
                    raise AudioError(f"{marker_location}.id harus unik dan tidak kosong.")
                if not isinstance(kind, str) or not kind.strip():
                    raise AudioError(f"{marker_location}.kind wajib diisi.")
                marker_ids.add(marker_id)
                marker_time = _decimal(marker.get("source_time_seconds"), f"{marker_location}.source_time_seconds")
                if marker_time < 0 or marker_time > decoded_duration:
                    raise AudioError(f"{marker_location}.source_time_seconds di luar durasi sumber.")
                if source_in <= marker_time < source_out:
                    relative = marker_time - source_in
                    absolute_seconds = Decimal(start_frame) / Decimal(timeline.fps) + relative
                    marker_sample = _seconds_to_samples(absolute_seconds, OUTPUT_SAMPLE_RATE)
                    if marker_sample < target_samples:
                        label = marker.get("label")
                        if label is not None and not isinstance(label, str):
                            raise AudioError(f"{marker_location}.label harus berupa teks.")
                        projected_markers.append(
                            AudioMarkerPosition(source_id, marker_id, marker_sample, kind, label)
                        )

        if not np.isfinite(mixed).all():
            raise AudioError("Hasil mixing mengandung nilai non-finite.")
        if mixed.size and float(np.max(np.abs(mixed))) > 1.0:
            raise AudioError("Peak hasil mixing melewati full scale; turunkan gain sumber.")
        return AudioMix(
            samples=mixed.astype(np.float32),
            markers=tuple(sorted(projected_markers, key=lambda item: (item.sample_index, item.source_id, item.marker_id))),
        )
