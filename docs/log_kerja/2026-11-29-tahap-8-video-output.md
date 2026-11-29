# Log kerja — Tahap 8 Video Output

Tanggal: 2026-11-29

## Baseline dan audit

- Branch kerja: `tahap-8-video-output`, dibuat dari `main` setelah Tahap 7.
- Baseline Tahap 7: PR #24 telah digabung; Timeline adalah sumber waktu tunggal.
- Renderer produksi `render_scene` menghasilkan RGBA Pillow melalui backend Skia.
- Tidak ada modul encoding atau perintah ekspor MP4 pada main.
- Kontrak JSON 1.0.0/1.1.0 tidak memiliki properti audio; tidak diubah.
- FFmpeg telah ditetapkan sebagai kandidat encoder pada `docs/ARSITEKTUR.md`; implementasi harus dibuktikan dengan uji integrasi dan benchmark.

## Implementasi

- Menambahkan `video2d.encoding.FrameSequence` yang memvalidasi proyek, membangun Timeline, dan merender frame secara lazy.
- Setiap frame global dipetakan ke adegan dan frame lokal; frame lokal diteruskan ke renderer/Motion.
- Menambahkan `FFmpegEncoder` yang mengalirkan raw RGBA ke stdin FFmpeg dan menghasilkan MP4 H.264 tanpa audio.
- Output sementara berada di direktori tujuan dan hanya menggantikan output akhir setelah encoding sukses.
- Menambahkan perintah `video2d-export` dengan opsi FFmpeg, preset, CRF, dan overwrite.
- Menambahkan tes unit/integrasi FFmpeg dan FFprobe, termasuk metadata codec, dimensi genap/ganjil, FPS, jumlah frame, durasi, dan ketiadaan audio.
- Menambahkan benchmark 60 frame pada 320x180 dengan gerakan Motion; mengukur waktu encode, throughput, ukuran, dan hash output.
- Menambahkan FFmpeg ke lingkungan CI test dan benchmark.

## Status validasi

PR #26 telah digabung ke `main` pada commit `70eea72cac82e95b6cdc4cd57d77fb8b7598c2d5`. GitHub Actions run `46224159575`: job `test` sukses dengan 260 passed dalam 1,81 detik; job `benchmark` sukses. FFprobe memverifikasi satu stream video H.264, 320x180, 30/1 FPS, 60 frame, durasi 2,000 detik, tanpa audio. Benchmark 60 frame 320x180 pada preset ultrafast/CRF 18 mencatat 0,2402 detik, 249,74 frame/detik, dan output 26.232 byte. Artefak MP4 diunduh, metadata diperiksa, dan frame hasil ekstraksi diperiksa secara visual.
