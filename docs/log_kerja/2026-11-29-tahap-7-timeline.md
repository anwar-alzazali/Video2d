# Log kerja — Tahap 7 Timeline System

Tanggal: 2026-11-29

## Baseline

- Branch kerja: `tahap-7-timeline`.
- Basis branch: main setelah PR dokumentasi Tahap 6 #23 digabung.
- Merge PR #23: `fbb89ae92630f48478d46fea2536818df4969059`.
- PR #23 CI run `46220887499`: job `test` dan `benchmark` sukses.
- JSON Schema 1.0.0/1.1.0 tetap menjadi kontrak sumber; tidak ada properti Timeline global.

## Audit arsitektur

- Scene sudah menyimpan `duration_frames`; urutan scene ditentukan array.
- MotionEvaluator menerima frame integer lokal dan deterministik.
- `render_scene` menerima `frame` untuk Motion dan `particle_frame` untuk Particle.
- Camera, Environment, Effects dan Particle memiliki model pemilik sendiri; Timeline tidak membuat evaluator duplikat.
- Renderer tetap Skia dan tidak menjadi pemilik pemetaan waktu.

## Implementasi awal

- Menambahkan `video2d.timeline` dengan ProjectTimeline, SceneSpan, ScenePosition, Transition, dan TimelineError.
- Menambahkan `ProjectTimeline.from_project()` serta ID proyek runtime opsional; JSON Schema 1.0.0/1.1.0 tidak berubah.
- Menambahkan pemetaan global/lokal, konversi detik-frame, pencarian rentang adegan, dan validasi metadata transisi.
- Menambahkan tes batas adegan, frame pertama/terakhir, konversi, input invalid, determinisme urutan acak, transisi, identitas proyek, dan integrasi frame lokal ke Motion/Particle.
- Menambahkan benchmark 50.000 pencarian frame acak pada proyek 1.000 adegan dan mengaitkannya ke job benchmark CI.

## Status validasi

PR #24 telah digabung ke `main` pada commit `c7b2677550dd56ff73cf7b723a9cd654c363e507`. CI PR run `46223388743` lulus untuk job `test` dan `benchmark`. Benchmark 50.000 pencarian frame acak pada 1.000 adegan/120.000 frame menghasilkan rata-rata 2,46 mikrodetik per pencarian pada runner CI.


## Awal Tahap 8 — Video Output

- Audit main: belum ada modul encoding atau perintah ekspor MP4.
- Renderer produksi `render_scene` menghasilkan frame RGBA Pillow melalui Skia.
- Timeline proyek sudah menyediakan pemetaan frame absolut ke frame lokal.
- Kontrak JSON 1.0.0/1.1.0 tidak memiliki properti audio; tidak diubah pada tahap ini.
- Dibuat modul `video2d.encoding`: FrameSequence lazy dan FFmpegEncoder streaming.
- FFmpeg dipilih sebagai kandidat encoder eksternal karena sudah ditetapkan sebagai kandidat di arsitektur; keputusan harus didukung benchmark CI.
- Encoder menggunakan stdin raw RGBA, libx264, MP4, tanpa audio, dan output sementara atomik.
- Ditambahkan CLI `video2d-export`, tes frame sequence, tes FFmpeg/FFprobe, dan benchmark 60 frame.
- Status tes/benchmark Tahap 8: menunggu hasil GitHub Actions; belum dinyatakan lulus.
