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

CI Tahap 8 belum selesai pada saat log ini dibuat. Hasil test, benchmark, dan artefak video harus diperiksa sebelum PR dianggap stabil atau digabung.
