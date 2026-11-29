"""Benchmark terukur pipeline FrameSequence dan encoder FFmpeg."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from PIL import Image, ImageDraw

from video2d.encoding import FFmpegEncoder, FrameSequence

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise SystemExit("FFmpeg dan FFprobe wajib tersedia untuk benchmark Video Output.")

    with tempfile.TemporaryDirectory(prefix="video2d-output-benchmark-") as temporary:
        project_root = Path(temporary)
        gambar = Image.new("RGBA", (64, 64), (25, 115, 190, 255))
        ImageDraw.Draw(gambar).ellipse((8, 8, 56, 56), fill=(245, 180, 45, 255))
        gambar.save(project_root / "objek.png")

        project = {
            "version": "1.1.0",
            "project": {
                "width": 320, "height": 180, "fps": 30,
                "background": "#202938",
            },
            "assets": [{"id": "objek", "type": "raster", "source": "objek.png"}],
            "scenes": [{
                "id": "adegan-benchmark",
                "duration_frames": 60,
                "instances": [{
                    "id": "objek-bergerak", "asset": "objek", "layer": 0,
                    "transform": {"x": 32, "y": 58},
                }],
                "motions": [{
                    "id": "gerak-benchmark",
                    "duration_frames": 60,
                    "tracks": [{
                        "target_instance": "objek-bergerak",
                        "property": "x",
                        "keyframes": [
                            {"frame": 0, "value": 32},
                            {"frame": 59, "value": 256},
                        ],
                    }],
                }],
            }],
        }
        sequence = FrameSequence.from_project(project, project_root)
        output_dir = ROOT / "benchmark-output"
        output_dir.mkdir(parents=True, exist_ok=True)
        video_path = output_dir / "video-output-prototype.mp4"

        mulai = time.perf_counter()
        FFmpegEncoder(preset="ultrafast", crf=18).encode(
            sequence, video_path, overwrite=True,
        )
        elapsed = time.perf_counter() - mulai

    probe = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames:format=duration",
            "-of", "json", str(video_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    probe_data = json.loads(probe.stdout)
    stream = probe_data["streams"][0]
    duration_actual = float(probe_data["format"]["duration"])
    report = {
        "benchmark": "video2d-video-output-prototype",
        "runner": os.environ.get("RUNNER_NAME", "GitHub Actions ubuntu-latest"),
        "encoder": "FFmpeg libx264",
        "preset": "ultrafast",
        "crf": 18,
        "audio": False,
        "frames": 60,
        "fps": 30,
        "duration_seconds_expected": 2.0,
        "duration_seconds_actual": duration_actual,
        "encode_wall_seconds": round(elapsed, 4),
        "throughput_frames_per_second": round(60 / elapsed, 2),
        "output_bytes": video_path.stat().st_size,
        "output_sha256": hashlib.sha256(video_path.read_bytes()).hexdigest(),
        "probe": stream,
    }
    if (
        len(probe_data.get("streams", [])) != 1
        or stream.get("codec_type") != "video"
        or stream.get("codec_name") != "h264"
        or stream.get("width") != 320
        or stream.get("height") != 180
        or stream.get("r_frame_rate") != "30/1"
        or int(stream.get("nb_frames", 0)) != 60
        or abs(duration_actual - 2.0) > 0.02
    ):
        raise SystemExit(f"Metadata video tidak sesuai kontrak: {stream}")

    report_path = output_dir / "video-output-prototype.json"
    report_path.write_text(
        json.dumps(report, indent=2, allow_nan=False) + chr(10),
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
