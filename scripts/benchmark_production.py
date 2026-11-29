"""Benchmark validasi produksi: proyek multi-adegan 10 detik."""
from __future__ import annotations
import json
import shutil
import subprocess
import tempfile
import time
import tracemalloc
from pathlib import Path
from PIL import Image
from video2d.encoding import FFmpegEncoder, FrameSequence

def main() -> None:
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise SystemExit("FFmpeg dan FFprobe wajib tersedia.")
    with tempfile.TemporaryDirectory(prefix="video2d-produksi-") as temporary:
        root = Path(temporary)
        Image.new("RGBA", (32, 32), (30, 120, 210, 255)).save(root / "objek.png")
        project = {
            "version": "1.1.0",
            "project": {"width": 320, "height": 180, "fps": 30, "background": "#20242b"},
            "assets": [{"id": "objek", "type": "raster", "source": "objek.png"}],
            "scenes": [
                {"id": f"adegan-{index}", "duration_frames": 150, "instances": [
                    {"id": f"instance-{index}", "asset": "objek", "layer": 0,
                     "transform": {"x": 16 + index * 8, "y": 32}}
                ]}
                for index in range(2)
            ],
        }
        sequence = FrameSequence.from_project(project, root)
        tracemalloc.start()
        started = time.perf_counter()
        output = FFmpegEncoder(preset="ultrafast", crf=18).encode(sequence, root / "validasi-produksi.mp4")
        elapsed = time.perf_counter() - started
        _, python_peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        probe = subprocess.run([
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration",
            "-of", "json", str(output),
        ], check=True, capture_output=True, text=True)
        metadata = json.loads(probe.stdout)
        stream = metadata["streams"][0]
        duration = float(metadata["format"]["duration"])
        if (len(metadata["streams"]) != 1 or stream.get("codec_name") != "h264"
            or stream.get("width") != 320 or stream.get("height") != 180
            or stream.get("r_frame_rate") != "30/1" or int(stream.get("nb_frames", 0)) != 300
            or abs(duration - 10.0) > 0.02):
            raise SystemExit(f"Metadata hasil tidak sesuai: {metadata}")
        report = {
            "benchmark": "video2d-validasi-produksi", "frames": 300, "scenes": 2,
            "shared_asset_id": "objek", "fps": 30, "duration_seconds": duration,
            "encode_wall_seconds": round(elapsed, 4),
            "throughput_frames_per_second": round(300 / elapsed, 2),
            "python_tracemalloc_peak_bytes": python_peak, "output_bytes": output.stat().st_size,
            "probe": stream,
            "memory_note": "tracemalloc mengukur alokasi Python, bukan seluruh memori native Skia, Pillow, atau FFmpeg.",
        }
        print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
