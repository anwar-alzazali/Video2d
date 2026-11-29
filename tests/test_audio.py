from __future__ import annotations

import json
import shutil
import struct
import subprocess
import wave
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from video2d.audio import AudioError, AudioSystem
from video2d.encoding import FFmpegEncoder, FrameSequence
from video2d.timeline import ProjectTimeline
from video2d.validation import validate_project


def _wav(
    path: Path, amplitude: float = 0.2, duration: float = 1.0,
    sample_rate: int = 48_000,
) -> None:
    count = int(sample_rate * duration)
    values = [
        int(amplitude * 32767 * np.sin(2 * np.pi * 440 * index / sample_rate))
        for index in range(count)
    ]
    with wave.open(str(path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(b"".join(struct.pack("<h", value) for value in values))


def _project(root: Path, *, audio_sources: list[dict] | None = None) -> dict:
    Image.new("RGBA", (4, 4), (220, 30, 40, 255)).save(root / "objek.png")
    project = {
        "version": "1.2.0",
        "project": {"width": 16, "height": 16, "fps": 30, "background": "#ffffff"},
        "assets": [{"id": "objek", "type": "raster", "source": "objek.png"}],
        "scenes": [{
            "id": "adegan",
            "duration_frames": 30,
            "instances": [{"id": "objek-1", "asset": "objek", "layer": 0}],
        }],
    }
    if audio_sources is not None:
        project["audio"] = {"sources": audio_sources}
    return project


def _source(path: str = "suara.wav", *, start_frame: int = 0, gain: float = 1.0) -> dict:
    return {
        "id": "narasi",
        "path": path,
        "source_in_seconds": 0.0,
        "source_out_seconds": 1.0,
        "start_frame": start_frame,
        "gain": gain,
        "markers": [{
            "id": "kata-1",
            "source_time_seconds": 0.25,
            "kind": "word_start",
            "label": "awal kata",
        }],
    }


def test_timeline_frame_ke_sampel_menghitung_batas_absolut():
    timeline = ProjectTimeline.from_scenes(
        24, [{"id": "adegan", "duration_frames": 24}],
    )
    assert [timeline.frame_to_sample(frame, 44_100) for frame in (1, 2, 3)] == [
        1838, 3675, 5513,
    ]
    assert timeline.frame_to_sample(24, 48_000) == 48_000
    assert timeline.seconds_to_sample(0.5, 44_100) == 22_050



@pytest.mark.parametrize("fps", [24, 25, 30, 48, 50, 60])
def test_timeline_pemetaan_sampel_mendukung_semua_fps(fps: int):
    timeline = ProjectTimeline.from_scenes(
        fps, [{"id": "satu_detik", "duration_frames": fps}],
    )
    assert timeline.frame_to_sample(fps, 44_100) == 44_100
    assert timeline.frame_to_sample(fps, 48_000) == 48_000

def test_validator_menerima_audio_hanya_di_proyek_1_2(tmp_path: Path):
    project = _project(tmp_path, audio_sources=[_source()])
    assert validate_project(project) == []
    project["version"] = "1.1.0"
    assert any("audio" in error for error in validate_project(project))


def test_validator_menerima_motions_bersama_audio_di_proyek_1_2(tmp_path: Path):
    project = _project(tmp_path, audio_sources=[_source()])
    project["scenes"][0]["motions"] = [{
        "id": "gerak",
        "duration_frames": 30,
        "tracks": [{
            "target_instance": "objek-1",
            "property": "x",
            "keyframes": [
                {"frame": 0, "value": 0},
                {"frame": 29, "value": 10},
            ],
        }],
    }]

    assert validate_project(project) == []


def test_validator_menolak_rentang_audio_terbalik(tmp_path: Path):
    source = _source()
    source["source_out_seconds"] = 0.0
    project = _project(tmp_path, audio_sources=[source])
    assert any("source_out_seconds" in error for error in validate_project(project))


def test_audio_system_mix_sinkron_gain_marker_dan_padding(tmp_path: Path):
    _wav(tmp_path / "suara.wav", amplitude=0.2)
    project = _project(tmp_path, audio_sources=[_source(start_frame=15, gain=0.5)])
    timeline = ProjectTimeline.from_project(project)
    mixed = AudioSystem().mix(project["audio"], tmp_path, timeline)

    assert mixed.sample_rate == 48_000
    assert mixed.samples.shape == (48_000, 2)
    assert np.count_nonzero(mixed.samples[:24_000]) == 0
    assert float(np.max(np.abs(mixed.samples[24_000:]))) == pytest.approx(0.1, abs=0.002)
    assert len(mixed.markers) == 1
    assert mixed.markers[0].sample_index == 36_000



def test_audio_system_resample_44100_dan_padding_audio_pendek(tmp_path: Path):
    _wav(tmp_path / "suara.wav", amplitude=0.2, duration=0.25, sample_rate=44_100)
    source = _source()
    source["source_out_seconds"] = 0.25
    source["markers"] = []
    project = _project(tmp_path, audio_sources=[source])
    mixed = AudioSystem().mix(
        project["audio"], tmp_path, ProjectTimeline.from_project(project),
    )

    assert mixed.samples.shape == (48_000, 2)
    assert np.count_nonzero(mixed.samples[:12_000]) > 0
    assert np.count_nonzero(mixed.samples[12_000:]) == 0


def test_audio_system_memotong_sumber_yang_melewati_durasi_video(tmp_path: Path):
    _wav(tmp_path / "suara.wav", amplitude=0.1, duration=2.0)
    source = _source()
    source["source_out_seconds"] = 2.0
    source["markers"] = []
    project = _project(tmp_path, audio_sources=[source])
    mixed = AudioSystem().mix(
        project["audio"], tmp_path, ProjectTimeline.from_project(project),
    )

    assert mixed.samples.shape == (48_000, 2)
    assert np.count_nonzero(mixed.samples) > 0

def test_audio_system_menolak_peak_mix_di_atas_full_scale(tmp_path: Path):
    _wav(tmp_path / "suara.wav", amplitude=0.7)
    first = _source()
    second = {**_source(), "id": "efek", "markers": []}
    project = _project(tmp_path, audio_sources=[first, second])
    with pytest.raises(AudioError, match="full scale"):
        AudioSystem().mix(project["audio"], tmp_path, ProjectTimeline.from_project(project))



@pytest.mark.parametrize("gain", [-0.5, float("nan"), float("inf")])
def test_validator_menolak_gain_audio_invalid(tmp_path: Path, gain: float):
    source = _source(gain=gain)
    project = _project(tmp_path, audio_sources=[source])
    assert validate_project(project)

def test_audio_system_menolak_path_keluar_root(tmp_path: Path):
    _wav(tmp_path / "suara.wav")
    source = _source(path="../suara.wav")
    project = _project(tmp_path, audio_sources=[source])
    with pytest.raises(AudioError, match="Path audio"):
        AudioSystem().mix(project["audio"], tmp_path, ProjectTimeline.from_project(project))


@pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="FFmpeg dan FFprobe diperlukan untuk uji mux audio",
)
def test_mux_audio_aac_tidak_mengubah_frame_visual(tmp_path: Path):
    _wav(tmp_path / "suara.wav", amplitude=0.1)
    source = _source()
    project = _project(tmp_path, audio_sources=[source])
    sequence = FrameSequence.from_project(project, tmp_path)
    frames_before = [frame.image.tobytes() for frame in sequence]
    audio = AudioSystem().mix(project["audio"], tmp_path, sequence.timeline)
    output = FFmpegEncoder(preset="ultrafast").encode(
        sequence, tmp_path / "hasil.mp4", audio=audio,
    )
    frames_after = [frame.image.tobytes() for frame in sequence]
    assert frames_before == frames_after

    probe = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,codec_name,sample_rate,channels,nb_frames,r_frame_rate,duration_ts,time_base",
            "-of", "json", str(output),
        ],
        check=True, capture_output=True, text=True,
    )
    streams = json.loads(probe.stdout)["streams"]
    video = next(stream for stream in streams if stream["codec_type"] == "video")
    sound = next(stream for stream in streams if stream["codec_type"] == "audio")
    assert video["codec_name"] == "h264"
    assert video["r_frame_rate"] == "30/1"
    assert int(video["nb_frames"]) == 30
    assert sound["codec_name"] == "aac"
    assert sound["sample_rate"] == "48000"
    assert int(sound["channels"]) == 2
    assert Fraction(int(sound["duration_ts"])) * Fraction(sound["time_base"]) == Fraction(1, 1)

    decoded = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", str(output), "-map", "0:a:0",
            "-t", str(sequence.total_frames / sequence.fps),
            "-f", "f32le", "-acodec", "pcm_f32le", "pipe:1",
        ],
        check=True, capture_output=True,
    )
    assert len(decoded.stdout) // 8 == sequence.timeline.frame_to_sample(
        sequence.total_frames, 48_000,
    )
