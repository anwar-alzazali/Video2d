# Video2d

**Video2d** adalah proyek fondasi mesin animasi 2D modular dengan pendekatan visual **Hybrid 2D**. Mesin menerima spesifikasi proyek berbentuk JSON, menyusun adegan, mengevaluasi gerakan berdasarkan waktu, merender frame, lalu menghasilkan video.

## Tujuan
Membangun engine animasi 2D yang dapat menggabungkan:
- grafis vektor;
- gambar raster dan ilustrasi berlapis;
- karakter berbasis bagian tubuh dan rig 2D;
- lingkungan, properti, serta efek visual;
- gerakan, kamera, dan timeline yang tersinkronisasi.

Engine harus dapat menjalankan spesifikasi tanpa memerlukan LLM pada saat rendering. AI atau aplikasi pengarah berada di luar engine dan hanya menghasilkan spesifikasi yang mengikuti kontrak resmi.

## Prinsip utama

1. Satu modul memiliki satu tanggung jawab utama.
2. Format JSON menjadi kontrak antara pengarah dan engine.
3. Renderer menggambar hasil evaluasi; renderer tidak mengambil keputusan cerita.
4. Sistem gerakan menghitung transformasi; sistem karakter mendefinisikan struktur karakter.
5. Aset dapat digunakan ulang lintas adegan dan proyek.
6. Hasil render harus deterministik untuk input, aset, konfigurasi, dan versi engine yang sama.
7. Teknologi dipilih melalui prototipe terukur, bukan asumsi.
8. Fitur genre dan alur produksi tidak dimasukkan ke inti engine.

## Status pembangunan

**Baseline Character System, Motion System, Tahap 6 (Environment/Effects), Tahap 7 (Timeline), dan Tahap 8 (Video Output): TERIMPLEMENTASI DAN TERVERIFIKASI DI MAIN.** Character System PR #1–#10, Motion System PR #16, komponen Tahap 6 (PR #18–#22), Timeline PR #24, dan Video Output PR #26 telah digabung. CI untuk baseline dan tahap-tahap tersebut lulus sesuai catatan di [Roadmap](docs/ROADMAP.md). Tahap 6 mencakup Environment 6A, parallax 6B, bayangan/mask 6C, dan partikel deterministik 6D. Tahap 8 menghasilkan MP4 H.264 tanpa audio; audio tetap di luar kontrak proyek saat ini.

**Tahap 9 — Validasi Produksi: SELESAI untuk ruang lingkup yang ditetapkan.** PR #28 telah digabung ke `main`; CI main run #1058 (`46227125945`) sukses untuk job `test` dan `benchmark`. Validasi ekspor 300 frame menghasilkan MP4 H.264 320x180, 30 FPS, berdurasi 10 detik; throughput terukur 276,92 frame/detik pada runner CI. Peak alokasi Python `tracemalloc` tercatat 7.077.576 byte. Nilai ini bukan total RSS/native memory; pengukuran memori native menyeluruh belum dilakukan. PR #29 menambahkan cache dekode aset yang hidup selama satu iterasi FrameSequence dan juga telah digabung ke `main`; CI main run `46227016647` sukses. Rincian bukti dan batas validasi tersedia di [Tahap 9 — Validasi Produksi](docs/TAHAP_9_VALIDASI_PRODUKSI.md) dan [Cache Dekode Aset](docs/CACHE_DEKODE_ASET.md).

## Dokumen

- [Visi Proyek](docs/VISI_PROYEK.md)
- [Arsitektur](docs/ARSITEKTUR.md)
- [Aturan Modul](docs/ATURAN_MODUL.md)
- [Kontrak JSON](docs/KONTRAK_JSON.md)
- [Roadmap](docs/ROADMAP.md)
- [Tahap 4 — Character System](docs/TAHAP_4_CHARACTER_SYSTEM.md)
- [Desain Geometri, Anchor, dan Rig](docs/DESAIN_GEOMETRI_ANCHOR_RIG.md)
- [Motion System](docs/MOTION_SYSTEM.md)
- [Tahap 7 — Timeline System](docs/TAHAP_7_TIMELINE.md)
- [Tahap 8 — Video Output](docs/TAHAP_8_VIDEO_OUTPUT.md)
- [Tahap 9 — Validasi Produksi](docs/TAHAP_9_VALIDASI_PRODUKSI.md)
- [Cache Dekode Aset](docs/CACHE_DEKODE_ASET.md)

## Ekspor video

Setelah memasang FFmpeg pada sistem, ekspor proyek tervalidasi dengan:

```bash
video2d-export proyek.json hasil.mp4
```

Gunakan `video2d-export --help` untuk opsi preset, CRF, executable FFmpeg, dan overwrite. Ekspor Tahap 8 menghasilkan video tanpa audio.

## Batas lingkup

Video2d berfokus pada mesin animasi 2D. Pengarah cerita berbasis AI, bot, manajemen antrean produksi, paket genre, dan layanan distribusi video merupakan sistem eksternal yang dapat dibangun di atas engine setelah kontrak stabil.

## Status teknologi

Python ditetapkan sebagai bahasa utama untuk orkestrasi dan logika engine. Skia menjadi backend rasterisasi/komposisi yang diuji pada pipeline saat ini; keputusan perlu dievaluasi kembali bila workload produksi berubah. FFmpeg menjadi kandidat encoder video dan bukan pengganti renderer.
