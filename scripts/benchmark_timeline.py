"""Benchmark pencarian frame Timeline pada proyek multiadegan."""

from __future__ import annotations

import json
import random
import time
from pathlib import Path

from video2d.timeline import ProjectTimeline


def main() -> None:
    timeline = ProjectTimeline.from_scenes(
        30,
        [
            {"id": f"adegan-{index:04d}", "duration_frames": 120}
            for index in range(1000)
        ],
    )
    generator = random.Random(20261129)
    frames = [generator.randrange(timeline.total_frames) for _ in range(50000)]

    mulai = time.perf_counter()
    checksum = 0
    for frame in frames:
        position = timeline.locate_frame(frame)
        checksum += position.scene_order + position.scene_frame
    elapsed = time.perf_counter() - mulai

    result = {
        "benchmark": "video2d-timeline",
        "python": "3.11+",
        "jumlah_adegan": len(timeline.scenes),
        "total_frame": timeline.total_frames,
        "jumlah_pencarian": len(frames),
        "total_detik": elapsed,
        "rata_rata_mikrodetik": elapsed / len(frames) * 1_000_000,
        "checksum": checksum,
        "catatan": "Pencarian frame acak langsung; tidak mengevaluasi frame sebelumnya.",
    }
    output = Path("benchmark-output")
    output.mkdir(parents=True, exist_ok=True)
    (output / "benchmark-timeline.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8"
    )
    print(
        f"Timeline: {result['rata_rata_mikrodetik']:.2f} us/pencarian "
        f"({result['jumlah_adegan']} adegan)"
    )


if __name__ == "__main__":
    main()
