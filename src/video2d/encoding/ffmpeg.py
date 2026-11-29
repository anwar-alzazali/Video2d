"""Encoder MP4 berbasis FFmpeg dengan input frame RGBA streaming."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from math import isfinite
from pathlib import Path

import numpy as np

from video2d.audio import AudioMix
from video2d.encoding.frame_sequence import FrameSequence


class VideoOutputError(RuntimeError):
    """Kesalahan saat menyiapkan, mengirim frame, atau mengodekan video."""


class FFmpegEncoder:
    """Mengemas FrameSequence menjadi MP4, dengan audio PCM opsional.

    Frame RGBA dialirkan melalui stdin; mix audio disediakan sebagai PCM
    sementara. Output final hanya diganti setelah seluruh encoding sukses.
    """

    def __init__(
        self,
        executable: str = "ffmpeg",
        *,
        preset: str = "medium",
        crf: int = 18,
        timeout_seconds: float | None = 600,
    ) -> None:
        if not isinstance(executable, str) or not executable.strip():
            raise VideoOutputError("Nama executable FFmpeg wajib diisi.")
        if preset not in {"ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"}:
            raise VideoOutputError("Preset x264 tidak didukung.")
        if isinstance(crf, bool) or not isinstance(crf, int) or not 0 <= crf <= 51:
            raise VideoOutputError("CRF harus berupa integer pada rentang 0 sampai 51.")
        if timeout_seconds is not None and (
            isinstance(timeout_seconds, bool)
            or not isinstance(timeout_seconds, (int, float))
            or not isfinite(timeout_seconds)
            or timeout_seconds <= 0
        ):
            raise VideoOutputError("Batas waktu encoding harus berupa angka finite lebih besar dari nol.")
        self.executable = executable
        self.preset = preset
        self.crf = crf
        self.timeout_seconds = timeout_seconds

    def encode(
        self,
        sequence: FrameSequence,
        output_path: str | Path,
        *,
        overwrite: bool = False,
        audio: AudioMix | None = None,
    ) -> Path:
        if not isinstance(sequence, FrameSequence):
            raise VideoOutputError("Encoder hanya menerima FrameSequence.")
        output = Path(output_path).expanduser().resolve()
        if output.suffix.lower() != ".mp4":
            raise VideoOutputError("Berkas keluaran harus menggunakan ekstensi .mp4.")
        output.parent.mkdir(parents=True, exist_ok=True)
        if output.exists() and not overwrite:
            raise VideoOutputError(f"Berkas keluaran sudah ada: {output}")

        executable = shutil.which(self.executable)
        if executable is None:
            raise VideoOutputError(
                f"FFmpeg tidak ditemukan: {self.executable}. Pasang FFmpeg atau berikan path executable."
            )
        if sequence.total_frames < 1:
            raise VideoOutputError("FrameSequence tidak boleh kosong.")

        descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{output.stem}.", suffix=".mp4", dir=output.parent,
        )
        os.close(descriptor)
        temporary = Path(temporary_name)
        temporary.unlink(missing_ok=True)

        # yuv420p adalah format kompatibilitas umum, tetapi mensyaratkan
        # dimensi genap. Untuk kanvas ganjil gunakan yuv444p agar ukuran asli
        # tidak berubah akibat padding atau scaling.
        pixel_format = (
            "yuv420p"
            if sequence.width % 2 == 0 and sequence.height % 2 == 0
            else "yuv444p"
        )
        audio_temporary: Path | None = None
        if audio is not None:
            if not isinstance(audio, AudioMix):
                raise VideoOutputError("Audio harus berupa AudioMix.")
            expected_samples = sequence.timeline.frame_to_sample(
                sequence.total_frames, audio.sample_rate,
            )
            if len(audio.samples) != expected_samples:
                raise VideoOutputError(
                    f"Jumlah sampel audio tidak sesuai Timeline: {len(audio.samples)}, "
                    f"diharapkan {expected_samples}."
                )
            audio_descriptor, audio_name = tempfile.mkstemp(
                prefix=f".{output.stem}.", suffix=".f32", dir=output.parent,
            )
            os.close(audio_descriptor)
            audio_temporary = Path(audio_name)
            try:
                np.asarray(audio.samples, dtype="<f4").tofile(audio_temporary)
            except Exception:
                audio_temporary.unlink(missing_ok=True)
                raise

        command = [
            executable,
            "-hide_banner",
            "-loglevel", "error",
            "-y",
            "-f", "rawvideo",
            "-pixel_format", "rgba",
            "-video_size", f"{sequence.width}x{sequence.height}",
            "-framerate", str(sequence.fps),
            "-i", "pipe:0",
            *(
                [
                    "-f", "f32le", "-ar", str(audio.sample_rate), "-ac", "2",
                    "-i", str(audio_temporary), "-map", "0:v:0", "-map", "1:a:0",
                ]
                if audio is not None and audio_temporary is not None
                else ["-an"]
            ),
            "-frames:v", str(sequence.total_frames),
            "-c:v", "libx264",
            "-preset", self.preset,
            "-crf", str(self.crf),
            *(
                ["-c:a", "aac", "-b:a", "192k", "-ar", str(audio.sample_rate), "-ac", "2"]
                if audio is not None
                else []
            ),
            "-pix_fmt", pixel_format,
            "-movflags", "+faststart",
            "-f", "mp4",
            str(temporary),
        ]

        process: subprocess.Popen[bytes] | None = None
        try:
            with tempfile.TemporaryFile() as error_log:
                process = subprocess.Popen(
                    command,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.DEVNULL,
                    stderr=error_log,
                )
                if process.stdin is None:
                    raise VideoOutputError("Pipe input FFmpeg gagal dibuat.")
                sent = 0
                try:
                    for expected_frame, rendered in enumerate(sequence.iter_frames()):
                        if rendered.project_frame != expected_frame:
                            raise VideoOutputError(
                                "FrameSequence menghasilkan indeks tidak berurutan: "
                                f"{rendered.project_frame}, diharapkan {expected_frame}."
                            )
                        image = rendered.image
                        if image.size != (sequence.width, sequence.height):
                            raise VideoOutputError(
                                f"Ukuran frame {expected_frame} tidak konsisten."
                            )
                        rgba = image.convert("RGBA")
                        process.stdin.write(rgba.tobytes())
                        sent += 1
                    process.stdin.close()
                except Exception:
                    try:
                        process.stdin.close()
                    except OSError:
                        pass
                    raise

                try:
                    return_code = process.wait(timeout=self.timeout_seconds)
                except subprocess.TimeoutExpired as error:
                    process.kill()
                    process.wait()
                    raise VideoOutputError("Encoding FFmpeg melewati batas waktu.") from error

                error_log.seek(0)
                diagnostic = error_log.read().decode("utf-8", errors="replace").strip()
                if return_code != 0:
                    raise VideoOutputError(
                        f"FFmpeg gagal dengan kode {return_code}: {diagnostic or 'tanpa diagnostik'}"
                    )
                if sent != sequence.total_frames:
                    raise VideoOutputError(
                        f"Jumlah frame tidak sesuai: terkirim {sent}, "
                        f"diharapkan {sequence.total_frames}."
                    )
                if not temporary.is_file() or temporary.stat().st_size == 0:
                    raise VideoOutputError("FFmpeg tidak menghasilkan berkas MP4.")
            os.replace(temporary, output)
            return output
        except VideoOutputError:
            if process is not None and process.poll() is None:
                process.kill()
                process.wait()
            raise
        except Exception as error:
            if process is not None and process.poll() is None:
                process.kill()
                process.wait()
            raise VideoOutputError(f"Pipeline encoding gagal: {error}") from error
        finally:
            if process is not None and process.poll() is None:
                process.kill()
                process.wait()
            temporary.unlink(missing_ok=True)
            if audio_temporary is not None:
                audio_temporary.unlink(missing_ok=True)
