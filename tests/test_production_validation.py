from __future__ import annotations
import shutil
import subprocess
from pathlib import Path
import pytest
from PIL import Image
from video2d.encoding import FFmpegEncoder, FrameSequence

def _project(root: Path, *, version: str, width: int, height: int, fps: int) -> dict:
    Image.new("RGBA", (12, 12), (30, 120, 210, 255)).save(root / "bersama.png")
    return {
        "version": version,
        "project": {"width": width, "height": height, "fps": fps, "background": "#20242b"},
        "assets": [{"id": "aset-bersama", "type": "raster", "source": "bersama.png"}],
        "scenes": [
            {"id": "pembuka", "duration_frames": 3, "instances": [
                {"id": "instance-pembuka", "asset": "aset-bersama", "layer": 0, "transform": {"x": 4, "y": 5}}
            ]},
            {"id": "penutup", "duration_frames": 4, "instances": [
                {"id": "instance-penutup", "asset": "aset-bersama", "layer": 0, "transform": {"x": width - 16, "y": height - 16}}
            ]},
        ],
    }

@pytest.mark.parametrize(("version", "width", "height", "fps"), [
    ("1.0.0", 64, 48, 24), ("1.1.0", 96, 64, 30),
])
def test_proyek_berbeda_dan_aset_dipakai_ulang(tmp_path: Path, version: str, width: int, height: int, fps: int):
    project = _project(tmp_path, version=version, width=width, height=height, fps=fps)
    sequence = FrameSequence.from_project(project, tmp_path)
    frames = list(sequence)
    assert sequence.total_frames == 7
    assert (sequence.width, sequence.height, sequence.fps) == (width, height, fps)
    assert [frame.scene_id for frame in frames] == ["pembuka"] * 3 + ["penutup"] * 4
    assert frames[0].image.getpixel((5, 6)) == (30, 120, 210, 255)
    assert frames[-1].image.getpixel((width - 15, height - 15)) == (30, 120, 210, 255)

@pytest.mark.skipif(shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None, reason="FFmpeg dan FFprobe diperlukan")
def test_mp4_dari_proyek_sama_memiliki_frame_terdekode_identik(tmp_path: Path):
    project = _project(tmp_path, version="1.1.0", width=64, height=48, fps=24)
    sequence = FrameSequence.from_project(project, tmp_path)
    encoder = FFmpegEncoder(preset="ultrafast", crf=0)
    first = encoder.encode(sequence, tmp_path / "pertama.mp4")
    second = encoder.encode(sequence, tmp_path / "kedua.mp4")
    def decoded_frames(path: Path) -> bytes:
        return subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgba", "pipe:1"],
            check=True, capture_output=True,
        ).stdout
    assert decoded_frames(first) == decoded_frames(second)

def test_iterasi_tidak_bergantung_pada_iterasi_sebelumnya(tmp_path: Path):
    project = _project(tmp_path, version="1.1.0", width=64, height=48, fps=30)
    sequence = FrameSequence.from_project(project, tmp_path)
    first = [(item.project_frame, item.image.tobytes()) for item in sequence]
    second = [(item.project_frame, item.image.tobytes()) for item in sequence]
    assert first == second
