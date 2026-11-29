# Kontrak Tahap 7 — Timeline System

## Tujuan dan batas

Timeline adalah sumber waktu tunggal proyek. Modul ini menentukan urutan adegan, rentang frame absolut, frame lokal, dan konversi waktu. Timeline tidak merender, mengubah Scene, menginterpolasi gerakan, menggerakkan kamera, atau menjalankan partikel.

Tahap ini tidak mengubah JSON Schema proyek 1.0.0 atau 1.1.0. Data Timeline dibangun dari `project.project.fps` dan daftar `scenes` yang sudah ada. Urutan array tetap menjadi urutan resmi.

## Satuan dan interval

- FPS harus salah satu nilai kontrak saat ini: 24, 25, 30, 48, 50, atau 60.
- Durasi adegan adalah integer positif `duration_frames`.
- Rentang adegan adalah `[start_frame, end_frame)`.
- Frame pertama proyek adalah 0; frame terakhir yang dapat dievaluasi adalah `total_frames - 1`.
- `total_frames` adalah jumlah durasi semua adegan.
- Durasi detik eksak adalah pecahan `total_frames / fps`.

## API Python

`ProjectTimeline.from_project(project, project_id=None)` membangun Timeline dari `project.project.fps` dan array `scenes`. `project_id` adalah identitas runtime opsional dari pemanggil karena kontrak JSON lama tidak memiliki ID proyek. Alternatif `ProjectTimeline.from_scenes(fps, scenes, project_id=None)` menerima urutan model `Scene` atau mapping yang memiliki `id` dan `duration_frames`.

- `total_frames`: jumlah frame proyek.
- `duration_seconds`: durasi sebagai `fractions.Fraction`.
- `frame_to_seconds(frame)`: konversi ke detik eksak.
- `seconds_to_frame(seconds)`: konversi waktu absolut ke frame memakai pembulatan decimal half-up.
- `scene_frame_to_project_frame(scene_id, scene_frame)`: pemetaan lokal ke absolut.
- `locate_frame(project_frame)`: hasil `ScenePosition` dengan ID/urutan adegan, frame proyek, frame lokal, batas rentang, FPS, dan waktu sebagai Fraction.
- `locate_seconds(seconds)`: konversi waktu lalu pencarian adegan.

Frame evaluasi harus berada dalam `[0, total_frames)`. Frame tepat pada batas adegan menjadi frame 0 adegan berikutnya. Frame `total_frames` adalah batas akhir dan tidak dapat dievaluasi.

## Kontrak integrasi

Panggil `locate_frame(project_frame)`, ambil `ScenePosition.scene_id` untuk memilih data adegan, lalu teruskan `ScenePosition.scene_frame` sebagai waktu lokal:

- Motion/Skia: `render_scene(..., frame=scene_frame)`.
- Particle: `render_scene(..., particle_frame=scene_frame)`.
- Jangan mengirim frame proyek absolut sebagai frame lokal adegan.
- Camera, Environment, dan Effects tetap memakai API pemiliknya. Model saat ini belum memiliki evaluator temporal tersendiri.
- Scene, model aset, definisi gerakan, dan emitter tidak dimutasi oleh Timeline.

## Transisi dasar

`Transition` menyimpan ID, adegan sumber/tujuan, `start_frame`, dan `end_frame`. Durasi selalu dihitung sebagai `end_frame - start_frame`. `validate_transition` memastikan adegan berurutan dan rentang transisi melintasi batas keduanya tanpa keluar dari rentang adegan yang terhubung.

Transisi hanya metadata. Tahap ini tidak melakukan blending gambar, overlap render, easing visual, atau mengubah durasi proyek.

## Kegagalan

Input FPS, durasi, ID, frame, waktu, atau rentang transisi yang tidak valid menghasilkan `TimelineError`. Tidak ada clamp diam-diam pada frame yang berada di luar proyek/adegan.

## Di luar Tahap 7

Audio, mixing, frame sequence, FFmpeg/encoder, ekspor MP4, editor visual, dan efek transisi visual dikerjakan pada Tahap 8 atau tahap lanjutan.
