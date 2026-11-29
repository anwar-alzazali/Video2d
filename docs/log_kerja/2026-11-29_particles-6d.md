# Log kerja — 2026-11-29 — Partikel deterministik 6D

## Perubahan
- Menambahkan ParticleEmitter dan ParticleState sebagai model backend-agnostik.
- Seed integer wajib; jumlah partikel dibatasi 1–1000 dan umur 1–10000 frame.
- Evaluasi menggunakan frame absolut dan generator acak lokal yang diinisialisasi dari seed, tanpa akumulasi delta waktu.
- Menambahkan validasi rentang kecepatan, posisi, radius, umur, jumlah, seed, dan warna.
- Mengintegrasikan gambar partikel sebagai lingkaran Skia melalui parameter particle_frame eksplisit.
- Menambahkan tes determinisme lintas urutan pemanggilan, variasi seed, batas umur, dan render ulang.
- Menambahkan demonstrasi CI pada frame 0, 15, 30, 45, dan 59.

## Batas
- Emitter saat ini adalah satu-tembakan: semua partikel lahir pada frame 0.
- Gerak berupa kecepatan konstan per partikel; belum ada gravitasi, percepatan, emitter berulang, atau collision.
- Partikel dirender sebagai overlay di atas komposisi Scene; pengurutan partikel terhadap layer Scene belum didukung.
- Data emitter diberikan melalui API Python; JSON Schema proyek tidak diubah.
- Penerimaan 6D menunggu CI, benchmark, dan inspeksi artefak frame.
