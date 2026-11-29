"""Antarmuka baris perintah Video2d."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from video2d.audio import AudioError, AudioSystem
from video2d.encoding import FFmpegEncoder, FrameSequence, VideoOutputError
from video2d.validation import validate_file


def main() -> int:
    parser = argparse.ArgumentParser(description="Validasi spesifikasi proyek Video2d.")
    parser.add_argument("project", type=Path, help="Path berkas JSON proyek")
    args = parser.parse_args()

    errors = validate_file(args.project)
    if errors:
        print("Spesifikasi tidak valid:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Spesifikasi valid.")
    return 0


def export_main() -> int:
    """Ekspor proyek tervalidasi menjadi MP4 dengan audio opsional."""
    parser = argparse.ArgumentParser(
        description="Render dan ekspor proyek Video2d menjadi MP4."
    )
    parser.add_argument("project", type=Path, help="Path berkas JSON proyek")
    parser.add_argument("output", type=Path, help="Path keluaran .mp4")
    parser.add_argument("--ffmpeg", default="ffmpeg", help="Path executable FFmpeg")
    parser.add_argument(
        "--preset",
        choices=("ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"),
        default="medium",
        help="Preset encoder libx264",
    )
    parser.add_argument("--crf", type=int, default=18, help="Kualitas libx264, 0-51")
    parser.add_argument("--overwrite", action="store_true", help="Izinkan mengganti output yang sudah ada")
    args = parser.parse_args()

    errors = validate_file(args.project)
    if errors:
        print("Spesifikasi tidak valid:")
        for error in errors:
            print(f"- {error}")
        return 1

    try:
        project_path = args.project.expanduser().resolve()
        with project_path.open("r", encoding="utf-8") as source:
            project = json.load(source)
        sequence = FrameSequence.from_project(project, project_path.parent)
        audio_mix = None
        if project.get("audio") is not None:
            audio_mix = AudioSystem(ffmpeg=args.ffmpeg).mix(
                project["audio"], project_path.parent, sequence.timeline,
            )
        output = FFmpegEncoder(
            args.ffmpeg, preset=args.preset, crf=args.crf,
        ).encode(sequence, args.output, overwrite=args.overwrite, audio=audio_mix)
    except (OSError, json.JSONDecodeError, ValueError, AudioError, VideoOutputError) as error:
        print(f"Ekspor video gagal: {error}", file=sys.stderr)
        return 1

    durasi = sequence.total_frames / sequence.fps
    print(
        f"Ekspor selesai: {output}\n"
        f"{sequence.total_frames} frame, {sequence.fps} fps, "
        f"{durasi:.3f} detik, "
        f"{'dengan audio AAC-LC' if audio_mix is not None else 'tanpa audio'}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
