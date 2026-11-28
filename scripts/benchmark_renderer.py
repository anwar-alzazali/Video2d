"""Benchmark jalur produksi Skia melalui render_scene()."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import resource
import tempfile
import time
import tracemalloc
from pathlib import Path

from PIL import Image

from video2d.rendering import render_scene

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT, ITERATIONS, WARMUP = 1280, 720, 30, 3


def buat_fixture(folder: Path) -> tuple[dict, dict]:
    """Buat input benchmark deterministik untuk jalur renderer produksi."""
    (folder / "bentuk.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="360" height="260">'
        '<path d="M30 220 C20 80 120 10 180 40 C280 -10 350 100 330 220 Z" '
        'fill="#ffb000" stroke="#5d1717" stroke-width="12"/></svg>',
        encoding="utf-8",
    )
    Image.new("RGBA", (500, 360), (25, 115, 190, 210)).save(folder / "tekstur.png")
    project = {
        "project": {
            "width": WIDTH,
            "height": HEIGHT,
            "fps": 30,
            "background": "#202938",
        },
        "assets": [
            {"id": "bentuk", "type": "vector", "source": "bentuk.svg"},
            {"id": "tekstur", "type": "raster", "source": "tekstur.png"},
        ],
    }
    scene = {
        "id": "benchmark_produksi",
        "duration_frames": 1,
        "instances": [
            {
                "id": "bentuk_instance",
                "asset": "bentuk",
                "layer": 1,
                "transform": {"x": 470, "y": 340, "scale_x": 1.2, "scale_y": 1.2},
            },
            {
                "id": "tekstur_instance",
                "asset": "tekstur",
                "layer": 2,
                "transform": {
                    "x": 850, "y": 400, "scale_x": 1.1, "scale_y": 1.1,
                    "rotation_deg": -8, "opacity": 0.72,
                },
            },
        ],
    }
    return project, scene


def ukur(folder: Path) -> dict:
    project, scene = buat_fixture(folder)
    render = lambda: render_scene(project, scene, folder)

    for _ in range(WARMUP):
        hasil = render()

    tracemalloc.start()
    mulai = time.perf_counter()
    for _ in range(ITERATIONS):
        hasil = render()
    durasi = time.perf_counter() - mulai
    _, puncak_python = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    piksel = hasil.tobytes()
    keluaran = ROOT / "benchmark-output"
    keluaran.mkdir(exist_ok=True)
    pratinjau = keluaran / "skia-production.png"
    hasil.save(pratinjau)

    return {
        "backend": "skia-production",
        "pipeline": "video2d.rendering.render_scene",
        "iterations": ITERATIONS,
        "warmup": WARMUP,
        "canvas": [WIDTH, HEIGHT],
        "total_seconds": round(durasi, 4),
        "average_ms": round(durasi * 1000 / ITERATIONS, 3),
        "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 2),
        "peak_python_alloc_mb": round(puncak_python / 1048576, 2),
        "pixel_sha256": hashlib.sha256(piksel).hexdigest(),
        "preview": str(pratinjau.relative_to(ROOT)),
    }


def main() -> None:
    global ITERATIONS, WARMUP
    parser = argparse.ArgumentParser(description="Benchmark jalur produksi renderer Skia.")
    parser.add_argument("--iterations", type=int, default=ITERATIONS)
    parser.add_argument("--warmup", type=int, default=WARMUP)
    args = parser.parse_args()
    if args.iterations < 1 or args.warmup < 0:
        parser.error("iterations harus positif dan warmup tidak boleh negatif")

    ITERATIONS, WARMUP = args.iterations, args.warmup
    with tempfile.TemporaryDirectory() as sementara:
        hasil = ukur(Path(sementara))

    laporan = {
        "renderer": "skia-python",
        "benchmark_scope": "jalur produksi render_scene; bukan perbandingan backend",
        "runner": os.environ.get("RUNNER_NAME", "GitHub Actions ubuntu-latest"),
        "results": [hasil],
    }
    direktori = ROOT / "benchmark-output"
    direktori.mkdir(exist_ok=True)
    berkas = direktori / "report.json"
    berkas.write_text(json.dumps(laporan, indent=2, allow_nan=False) + chr(10), encoding="utf-8")
    # Baca ulang agar artefak yang diunggah terbukti merupakan JSON valid.
    json.loads(berkas.read_text(encoding="utf-8"))
    print(json.dumps(laporan, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
