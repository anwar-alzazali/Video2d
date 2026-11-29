import random

import pytest

from video2d.motion import Motion, MotionError, MotionEvaluator, interpolate


def _motion():
    return Motion.from_dict({
        "id": "jalan",
        "duration_frames": 21,
        "tracks": [{
            "target_instance": "bola",
            "property": "x",
            "keyframes": [
                {"frame": 0, "value": -10, "interpolation": "linear"},
                {"frame": 10, "value": 20, "interpolation": "ease_in_out"},
                {"frame": 20, "value": 40},
            ],
        }],
    })


@pytest.mark.parametrize("kind", ["step", "linear", "ease_in", "ease_out", "ease_in_out"])
def test_interpolasi_memenuhi_batas(kind):
    assert interpolate(-4, 8, 0, kind) == -4
    assert interpolate(-4, 8, 1, kind) == 8
    assert interpolate(-4, 8, -1, kind) == -4
    assert interpolate(-4, 8, 2, kind) == 8


def test_interpolasi_linear_titik_tengah():
    assert interpolate(-10, 10, 0.5, "linear") == 0


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_interpolasi_menolak_non_finite(bad):
    with pytest.raises(MotionError, match="finite"):
        interpolate(0, 1, bad, "linear")


def test_keyframe_tidak_berurutan_dan_duplikat_ditolak():
    for frames in (
        [{"frame": 5, "value": 1}, {"frame": 2, "value": 2}],
        [{"frame": 2, "value": 1}, {"frame": 2, "value": 2}],
    ):
        with pytest.raises(MotionError, match="berurutan"):
            Motion.from_dict({
                "id": "rusak", "duration_frames": 10,
                "tracks": [{"target_instance": "a", "property": "x", "keyframes": frames}],
            })


def test_keyframe_batas_dan_frame_tidak_berurutan_deterministik():
    evaluator = MotionEvaluator([_motion()])
    expected = evaluator.evaluate(10)
    sequence = [0, 20, 3, 10, 1, 10, 20, 0]
    random.Random(17).shuffle(sequence)
    results = {frame: evaluator.evaluate(frame) for frame in sequence}
    assert results[10] == expected
    assert evaluator.evaluate(0).tracks[0].value == -10
    assert evaluator.evaluate(20).tracks[0].value == 40


def test_data_sumber_tidak_dimutasi():
    motion = _motion()
    before = repr(motion)
    evaluator = MotionEvaluator([motion])
    for frame in (10, 2, 18, 0, 10):
        evaluator.evaluate(frame)
    assert repr(motion) == before


def test_properti_tidak_dikenal_ditolak():
    with pytest.raises(MotionError, match="tidak didukung"):
        Motion.from_dict({
            "id": "salah", "duration_frames": 10,
            "tracks": [{"target_instance": "a", "property": "warna",
                        "keyframes": [{"frame": 0, "value": 1}]}],
        })


def test_skala_opacity_dan_durasi_divalidasi():
    for prop, value in (("scale_x", 0), ("opacity", 1.1)):
        with pytest.raises(MotionError):
            Motion.from_dict({
                "id": "salah", "duration_frames": 10,
                "tracks": [{"target_instance": "a", "property": prop,
                            "keyframes": [{"frame": 0, "value": value}]}],
            })
    with pytest.raises(MotionError, match="duration_frames"):
        Motion.from_dict({
            "id": "salah", "duration_frames": 0,
            "tracks": [{"target_instance": "a", "property": "x",
                        "keyframes": [{"frame": 0, "value": 0}]}],
        })


def test_prioritas_tidak_membiarkan_urutan_track_mengubah_pemenang():
    motions = [
        Motion.from_dict({"id": "rendah", "duration_frames": 10, "tracks": [
            {"target_instance": "a", "property": "x", "priority": 1,
             "keyframes": [{"frame": 0, "value": 10}]}
        ]}),
        Motion.from_dict({"id": "tinggi", "duration_frames": 10, "tracks": [
            {"target_instance": "a", "property": "x", "priority": 2,
             "keyframes": [{"frame": 0, "value": 20}]}
        ]}),
    ]
    assert MotionEvaluator(motions).evaluate(0).by_target()[("a", None)]["x"] == 20
    assert MotionEvaluator(list(reversed(motions))).evaluate(0).by_target()[("a", None)]["x"] == 20


def test_konflik_replace_prioritas_sama_ditolak():
    pertama = _motion()
    kedua = Motion.from_dict({
        "id": "lain", "duration_frames": 21, "tracks": [{
            "target_instance": "bola", "property": "x",
            "keyframes": [{"frame": 0, "value": 3}],
        }],
    })
    with pytest.raises(MotionError, match="Konflik track"):
        MotionEvaluator([pertama, kedua])
