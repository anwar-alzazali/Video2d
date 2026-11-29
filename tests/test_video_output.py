from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from PIL import Image

from video2d.encoding import (
    FFmpegEncoder,
    FrameSequence,
    FrameSequenceError,
    VideoOutputError,
)


def _project(root: Path) -> dict:
    Image.new("RGBA", (4, 4), (220, 30, 40, 255)).save(root / "objek.png")
    return {
        "version": "1.1.0",
        "project": {
            "width": 16,
            "height": 16,
            "fps": 30,
            "background": "#ffffff",
        },
        "assets": [{"id": "objek", "type": "raster", "source": "objek.png"}],
        "scenes": [
            {
                "id": "awal",
                "duration_frames": 2,
                "instances": [{
                    "id": "objek-awal", "asset": "objek", "layer": 0,
                    "transform": {"x": 2, "y": 2},
                }],
            },
            {
                "id": "akhir",
                "duration_frames": 3,
                "instances": [{
                    "id": "objek-akhir", "asset": "objek", "layer": 0,
                    "transform": {"x": 8, "y": 2},
                }],
                "motions": [{
                    "id": "gerak-objek",
                    "duration_frames": 3,
                    "tracks": [{
                        "target_instance": "objek-akhir",
                        "property": "x",
                        "keyframes": [
                            {"frame": 0, "value": 8},
                            {"frame": 2, "value": 12},
                        ],
                    }],
                }],
            },
        ],
    }


def test_frame_sequence_memakai_timeline_dan_frame_lokal(tmp_path: Path):
    project = _project(tmp_path)
    sequence = FrameSequence.from_project(project, tmp_path)

    assert len(sequence) == 5
    assert sequence.fps == 30
    assert sequence.width == 16
    assert sequence.height == 16

    frames = list(sequence)
    assert [(item.project_frame, item.scene_id, item.scene_frame) for item in frames] == [
        (0, "awal", 0),
        (1, "awal", 1),
        (2, "akhir", 0),
        (3, "akhir", 1),
        (4, "akhir", 2),
    ]


def test_frame_sequence_deterministik_dan_dapat_diiterasi_ulang(tmp_path: Path):
    project = _project(tmp_path)
    sequence = FrameSequence.from_project(project, tmp_path)

    pertama = [item.image.tobytes() for item in sequence]
    kedua = [item.image.tobytes() for item in sequence]

    assert pertama == kedua


def test_frame_sequence_menyalin_input_tanpa_mutasi(tmp_path: Path):
    project = _project(tmp_path)
    original = json.dumps(project, sort_keys=True)
    FrameSequence.from_project(project, tmp_path)
    assert json.dumps(project, sort_keys=True) == original


def test_frame_sequence_menolak_spesifikasi_invalid(tmp_path: Path):
    project = _project(tmp_path)
    project["project"]["fps"] = 29
    with pytest.raises(FrameSequenceError, match="tidak valid"):
        FrameSequence.from_project(project, tmp_path)


def test_frame_sequence_menolak_root_tidak_ada(tmp_path: Path):
    project = _project(tmp_path)
    with pytest.raises(FrameSequenceError, match="Direktori root"):
        FrameSequence.from_project(project, tmp_path / "hilang")


def test_encoder_menolak_ekstensi_bukan_mp4(tmp_path: Path):
    sequence = FrameSequence.from_project(_project(tmp_path), tmp_path)
    with pytest.raises(VideoOutputError, match=r"\.mp4"):
        FFmpegEncoder().encode(sequence, tmp_path / "hasil.mov")


def test_encoder_tidak_mengganti_output_tanpa_izin(tmp_path: Path):
    sequence = FrameSequence.from_project(_project(tmp_path), tmp_path)
    output = tmp_path / "sudah-ada.mp4"
    output.write_bytes(b"berkas-lama")
    with pytest.raises(VideoOutputError, match="sudah ada"):
        FFmpegEncoder().encode(sequence, output)
    assert output.read_bytes() == b"berkas-lama"


def test_encoder_melaporkan_ffmpeg_tidak_tersedia(tmp_path: Path, monkeypatch):
    sequence = FrameSequence.from_project(_project(tmp_path), tmp_path)
    monkeypatch.setattr("video2d.encoding.ffmpeg.shutil.which", lambda _: None)
    with pytest.raises(VideoOutputError, match="tidak ditemukan"):
        FFmpegEncoder().encode(sequence, tmp_path / "hasil.mp4")


@pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="FFmpeg dan FFprobe diperlukan untuk uji integrasi encoder",
)
def test_ekspor_mp4_terintegrasi_memiliki_fps_durasi_dan_dimensi_benar(tmp_path: Path):
    sequence = FrameSequence.from_project(_project(tmp_path), tmp_path)
    output = FFmpegEncoder(preset="ultrafast", crf=18).encode(
        sequence, tmp_path / "hasil.mp4",
    )

    assert output.is_file()
    assert output.stat().st_size > 0
    probe = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames:format=duration",
            "-of", "json", str(output),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    hasil_probe = json.loads(probe.stdout)
    assert len(hasil_probe["streams"]) == 1
    stream = hasil_probe["streams"][0]
    assert stream["codec_type"] == "video"
    assert stream["codec_name"] == "h264"
    assert (stream["width"], stream["height"]) == (16, 16)
    assert stream["r_frame_rate"] == "30/1"
    assert int(stream["nb_frames"]) == 5
    assert float(hasil_probe["format"]["duration"]) == pytest.approx(5 / 30, abs=0.01)


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="FFmpeg diperlukan")
def test_kegagalan_render_tidak_merusak_output_sebelumnya(tmp_path: Path, monkeypatch):
    sequence = FrameSequence.from_project(_project(tmp_path), tmp_path)
    output = tmp_path / "hasil.mp4"
    output.write_bytes(b"output-lama")
    iterasi_asli = FrameSequence.iter_frames

    def iterasi_gagal(self):
        for index, rendered in enumerate(iterasi_asli(self)):
            yield rendered
            if index == 0:
                raise RuntimeError("simulasi kegagalan render")

    monkeypatch.setattr(FrameSequence, "iter_frames", iterasi_gagal)
    with pytest.raises(VideoOutputError, match="simulasi kegagalan render"):
        FFmpegEncoder(preset="ultrafast").encode(sequence, output, overwrite=True)
    assert output.read_bytes() == b"output-lama"



@pytest.mark.parametrize("crf", [-1, 52, True, 18.0])
def test_encoder_menolak_crf_invalid(crf):
    with pytest.raises(VideoOutputError, match="CRF"):
        FFmpegEncoder(crf=crf)


@pytest.mark.parametrize("timeout", [0, -1, float("nan"), float("inf"), True])
def test_encoder_menolak_timeout_invalid(timeout):
    with pytest.raises(VideoOutputError, match="Batas waktu"):
        FFmpegEncoder(timeout_seconds=timeout)


@pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="FFmpeg dan FFprobe diperlukan untuk uji ukuran ganjil",
)
def test_encoder_mempertahankan_ukuran_kanvas_ganjil(tmp_path: Path):
    project = _project(tmp_path)
    project["project"]["width"] = 15
    project["project"]["height"] = 17
    sequence = FrameSequence.from_project(project, tmp_path)
    output = FFmpegEncoder(preset="ultrafast").encode(
        sequence, tmp_path / "ukuran-ganjil.mp4",
    )
    probe = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "stream=codec_name,width,height,pix_fmt",
            "-of", "json", str(output),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    stream = json.loads(probe.stdout)["streams"][0]
    assert (stream["width"], stream["height"]) == (15, 17)
    assert stream["codec_name"] == "h264"
    assert stream["pix_fmt"] == "yuv444p"
