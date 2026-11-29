from decimal import Decimal
from fractions import Fraction
import random

import pytest

from video2d.scene import Scene
from video2d.timeline import ProjectTimeline, TimelineError, Transition


def _timeline():
    scenes = (
        Scene.from_dict({"id": "pembuka", "duration_frames": 30, "instances": []}),
        Scene.from_dict({"id": "inti", "duration_frames": 60, "instances": []}),
        Scene.from_dict({"id": "penutup", "duration_frames": 15, "instances": []}),
    )
    return ProjectTimeline.from_scenes(30, scenes)


def test_timeline_menghitung_urutan_dan_total_frame():
    timeline = _timeline()
    assert [scene.scene_id for scene in timeline.scenes] == ["pembuka", "inti", "penutup"]
    assert [(scene.start_frame, scene.end_frame) for scene in timeline.scenes] == [
        (0, 30), (30, 90), (90, 105),
    ]
    assert timeline.total_frames == 105
    assert timeline.duration_seconds == Fraction(7, 2)


def test_pemetaan_frame_global_ke_lokal_dan_batas_adegan():
    timeline = _timeline()
    assert timeline.locate_frame(0).scene_id == "pembuka"
    assert timeline.locate_frame(29).scene_frame == 29
    assert timeline.locate_frame(30).scene_id == "inti"
    assert timeline.locate_frame(30).scene_frame == 0
    assert timeline.locate_frame(89).scene_frame == 59
    assert timeline.locate_frame(90).scene_id == "penutup"
    assert timeline.locate_frame(104).scene_frame == 14
    assert timeline.locate_frame(104).scene_end_frame == 105


def test_pemetaan_frame_lokal_ke_global():
    timeline = _timeline()
    assert timeline.scene_frame_to_project_frame("inti", 0) == 30
    assert timeline.scene_frame_to_project_frame("inti", 59) == 89
    assert timeline.scene_frame_to_project_frame("penutup", 0) == 90


def test_konversi_detik_frame_eksak_dan_pembulatan_half_up():
    timeline = _timeline()
    assert timeline.frame_to_seconds(30) == Fraction(1, 1)
    assert timeline.frame_to_seconds(15) == Fraction(1, 2)
    assert timeline.seconds_to_frame(Decimal("1.0")) == 30
    assert timeline.seconds_to_frame(Decimal("0.05")) == 2
    assert timeline.seconds_to_frame(Decimal("0.0166666667")) == 1
    assert timeline.locate_seconds(1.0).scene_id == "inti"


def test_evaluasi_frame_acak_tidak_bergantung_urutan():
    timeline = _timeline()
    expected = timeline.locate_frame(100)
    sequence = [0, 104, 30, 20, 90, 100, 1, 100]
    random.Random(17).shuffle(sequence)
    for frame in sequence:
        timeline.locate_frame(frame)
    assert timeline.locate_frame(100) == expected


def test_scene_model_dan_sumber_tidak_dimutasi():
    scenes = [
        Scene.from_dict({"id": "a", "duration_frames": 10, "instances": []}),
        Scene.from_dict({"id": "b", "duration_frames": 20, "instances": []}),
    ]
    before = repr(scenes)
    timeline = ProjectTimeline.from_scenes(24, scenes)
    timeline.locate_frame(15)
    assert repr(scenes) == before


@pytest.mark.parametrize("fps", [0, 23, 29, 120, True, 30.0])
def test_fps_tidak_didukung_ditolak(fps):
    with pytest.raises(TimelineError, match="FPS"):
        ProjectTimeline.from_scenes(fps, [{"id": "a", "duration_frames": 1}])


@pytest.mark.parametrize("duration", [0, -1, 1.5, True, None])
def test_durasi_adegan_invalid_ditolak(duration):
    with pytest.raises(TimelineError):
        ProjectTimeline.from_scenes(30, [{"id": "a", "duration_frames": duration}])


def test_timeline_menolak_id_duplikat_dan_daftar_kosong():
    with pytest.raises(TimelineError, match="duplikat"):
        ProjectTimeline.from_scenes(30, [
            {"id": "a", "duration_frames": 1},
            {"id": "a", "duration_frames": 2},
        ])
    with pytest.raises(TimelineError, match="minimal satu"):
        ProjectTimeline.from_scenes(30, [])


@pytest.mark.parametrize("seconds", [-1, float("nan"), float("inf"), True, "1.0"])
def test_waktu_detik_invalid_ditolak(seconds):
    with pytest.raises(TimelineError):
        _timeline().seconds_to_frame(seconds)


def test_frame_invalid_dan_di_luar_durasi_ditolak():
    timeline = _timeline()
    for frame in (-1, 1.5, True, 105):
        with pytest.raises(TimelineError):
            timeline.locate_frame(frame)
    with pytest.raises(TimelineError):
        timeline.scene_frame_to_project_frame("inti", 60)
    with pytest.raises(TimelineError):
        timeline.scene_frame_to_project_frame("hilang", 0)
    with pytest.raises(TimelineError):
        timeline.locate_frame(105)


def test_transisi_validasi_dan_durasi():
    timeline = _timeline()
    transition = Transition.from_dict({
        "id": "pembuka-ke-inti",
        "from_scene_id": "pembuka",
        "to_scene_id": "inti",
        "start_frame": 25,
        "end_frame": 35,
    })
    assert transition.duration_frames == 10
    timeline.validate_transition(transition)


@pytest.mark.parametrize("values", [
    {"from_scene_id": "pembuka", "to_scene_id": "penutup",
     "start_frame": 25, "end_frame": 95},
    {"from_scene_id": "pembuka", "to_scene_id": "inti",
     "start_frame": 0, "end_frame": 30},
    {"from_scene_id": "inti", "to_scene_id": "pembuka",
     "start_frame": 25, "end_frame": 35},
    {"from_scene_id": "pembuka", "to_scene_id": "inti",
     "start_frame": 25, "end_frame": 100},
])
def test_transisi_invalid_ditolak(values):
    transition = Transition(id="transisi", **values)
    with pytest.raises(TimelineError):
        _timeline().validate_transition(transition)


def test_transisi_menolak_rentang_tidak_positif():
    with pytest.raises(TimelineError, match="lebih besar"):
        Transition("salah", "a", "b", 10, 10)



def test_timeline_meneruskan_frame_lokal_ke_motion_dan_particle(tmp_path):
    from PIL import Image

    from video2d.particles import ParticleEmitter
    from video2d.rendering import render_scene

    Image.new("RGBA", (2, 2), (220, 30, 40, 255)).save(tmp_path / "objek.png")
    project = {
        "project": {"width": 32, "height": 32, "fps": 30, "background": "#ffffff"},
        "assets": [{"id": "objek", "type": "raster", "source": "objek.png"}],
    }
    scenes = [
        {"id": "awal", "duration_frames": 10, "instances": []},
        {"id": "adegan-gerak", "duration_frames": 10, "instances": [{
            "id": "objek", "asset": "objek", "layer": 0,
        }], "motions": [{
            "id": "geser", "duration_frames": 10, "tracks": [{
                "target_instance": "objek", "property": "x",
                "keyframes": [
                    {"frame": 0, "value": 0},
                    {"frame": 5, "value": 10},
                    {"frame": 9, "value": 0},
                ],
            }],
        }]},
    ]
    timeline = ProjectTimeline.from_scenes(30, scenes)
    position = timeline.locate_frame(15)
    assert position.scene_id == "adegan-gerak"
    assert position.scene_frame == 5

    emitter = ParticleEmitter.from_dict({
        "id": "percik", "seed": 3, "count": 1,
        "x": 20, "y": 20, "velocity_x_min": 1, "velocity_x_max": 1,
        "velocity_y_min": 0, "velocity_y_max": 0,
        "lifetime_frames": 10, "radius": 1, "color": "#ff0000",
    })
    frame = render_scene(
        project, scenes[1], tmp_path,
        frame=position.scene_frame,
        particle_emitters=(emitter,),
        particle_frame=position.scene_frame,
    )
    assert frame.getpixel((10, 0)) == (220, 30, 40, 255)
    pixel_partikel = frame.getpixel((25, 20))
    assert pixel_partikel[0] > pixel_partikel[1]
    assert pixel_partikel[0] > pixel_partikel[2]


def test_timeline_dibangun_dari_proyek_dan_menyimpan_identitas_runtime():
    project = {
        "version": "1.0.0",
        "project": {"width": 1080, "height": 1920, "fps": 24},
        "assets": [],
        "scenes": [{"id": "satu", "duration_frames": 24, "instances": []}],
    }
    timeline = ProjectTimeline.from_project(project, project_id="proyek-uji")
    assert timeline.project_id == "proyek-uji"
    assert timeline.fps == 24
    assert timeline.total_frames == 24
    assert timeline.duration_seconds == Fraction(1, 1)


def test_timeline_tidak_mewajibkan_id_runtime_untuk_kompatibilitas_json_lama():
    timeline = ProjectTimeline.from_project({
        "project": {"fps": 25},
        "scenes": [{"id": "adegan", "duration_frames": 25}],
    })
    assert timeline.project_id is None
    assert timeline.total_frames == 25


def test_timeline_menolak_identitas_proyek_kosong():
    with pytest.raises(TimelineError, match="ID proyek"):
        ProjectTimeline.from_scenes(
            30, [{"id": "adegan", "duration_frames": 1}], project_id=" "
        )
