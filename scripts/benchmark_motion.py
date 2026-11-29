"""Benchmark Motion System tanpa mengubah ketepatan evaluasi."""

from __future__ import annotations

import json
import time
from pathlib import Path

from video2d.characters import CharacterDefinition, CharacterRig, PoseTransform
from video2d.motion import Motion, MotionEvaluator


def ukur(label, callback, jumlah=500):
    mulai = time.perf_counter()
    for _ in range(jumlah):
        callback()
    elapsed = time.perf_counter() - mulai
    return {
        "nama": label,
        "jumlah_evaluasi": jumlah,
        "total_detik": elapsed,
        "rata_rata_mikrodetik": elapsed / jumlah * 1_000_000,
    }


def main():
    one = Motion.from_dict({
        "id": "satu-track", "duration_frames": 120,
        "tracks": [{
            "target_instance": "objek-0", "property": "x",
            "keyframes": [{"frame": 0, "value": 0},
                          {"frame": 60, "value": 100},
                          {"frame": 119, "value": 0}],
        }],
    })
    evaluator_one = MotionEvaluator([one])

    many_tracks = Motion.from_dict({
        "id": "banyak-track", "duration_frames": 120,
        "tracks": [
            {"target_instance": f"objek-{index}", "property": "x",
             "keyframes": [{"frame": 0, "value": 0},
                           {"frame": 60, "value": index + 1},
                           {"frame": 119, "value": 0}]}
            for index in range(200)
        ],
    })
    evaluator_many = MotionEvaluator([many_tracks])
    hundred_tracks = Motion.from_dict({
        "id": "seratus-track", "duration_frames": 120,
        "tracks": [
            {"target_instance": f"instance-{index}", "property": "x",
             "keyframes": [{"frame": 0, "value": 0},
                           {"frame": 60, "value": index + 1},
                           {"frame": 119, "value": 0}]}
            for index in range(100)
        ],
    })
    evaluator_hundred = MotionEvaluator([hundred_tracks])

    nodes = [{"id": "root"}]
    for index in range(199):
        nodes.append({
            "id": f"node-{index}", "parent": "root",
            "x": index % 20, "y": index // 20,
        })
    rig = CharacterRig(CharacterDefinition.from_dict({
        "character_format_version": "1.0.0",
        "id": "rig-benchmark", "root_node": "root", "nodes": nodes,
    }))
    node_overrides = {
        f"node-{index}": PoseTransform(rotation_deg=(index % 90) / 2)
        for index in range(199)
    }

    results = [
        ukur("satu-track", lambda: evaluator_one.evaluate(45)),
        ukur("200-track-plus-komposisi", lambda: evaluator_many.evaluate(45).by_target()),
        ukur("200-node-rig", lambda: rig.evaluate(node_transforms=node_overrides)),
        ukur("100-instance-plus-komposisi", lambda: evaluator_hundred.evaluate(75).by_target(), 250),
        ukur("frame-sama-berulang", lambda: evaluator_one.evaluate(45).by_target(), 1000),
    ]
    output = Path("benchmark-output")
    output.mkdir(parents=True, exist_ok=True)
    report = {
        "benchmark": "video2d-motion",
        "python": "3.11+",
        "hasil": results,
        "catatan": "Angka adalah pengukuran runtime runner CI; bukan target latensi universal.",
    }
    (output / "benchmark-motion.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    for item in results:
        print(f"{item['nama']}: {item['rata_rata_mikrodetik']:.2f} us/evaluasi")


if __name__ == "__main__":
    main()
