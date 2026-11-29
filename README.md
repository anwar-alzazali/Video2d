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

**Tahap 4–10 telah terimplementasi dan terverifikasi di `main` sesuai ruang lingkup masing-masing.** Character System, Motion System, Environment/Effects, Timeline, Video Output, Validasi Produksi, dan Audio System telah melewati gerbang teknis yang tercatat pada [Roadmap](docs/ROADMAP.md). Tahap 9 memverifikasi ekspor 300 frame dan determinisme; Tahap 10 menambahkan audio AAC-LC opsional pada proyek 1.2.0 tanpa mengubah waktu atau byte frame visual. Validasi kualitas artistik aset produksi dan pengukuran RSS/memori native menyeluruh tetap merupakan pekerjaan terpisah.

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
- [Tahap 10 — Audio System](docs/TAHAP_10_AUDIO.md)

## Ekspor video

Setelah memasang FFmpeg pada sistem, ekspor proyek tervalidasi dengan:

```bash
video2d-export proyek.json hasil.mp4
```

Gunakan `video2d-export --help` untuk opsi preset, CRF, executable FFmpeg, dan overwrite. Proyek 1.0.0/1.1.0 tanpa properti audio tetap menghasilkan video tanpa audio. Proyek 1.2.0 dapat menyertakan sumber audio lokal opsional yang di-mux sebagai AAC-LC.

## Batas lingkup

Video2d berfokus pada mesin animasi 2D. Pengarah cerita berbasis AI, bot, manajemen antrean produksi, paket genre, dan layanan distribusi video merupakan sistem eksternal yang dapat dibangun di atas engine setelah kontrak stabil.

## Status teknologi

Python ditetapkan sebagai bahasa utama untuk orkestrasi dan logika engine. Skia menjadi backend rasterisasi/komposisi yang diuji pada pipeline saat ini; keputusan perlu dievaluasi kembali bila workload produksi berubah. FFmpeg menjadi kandidat encoder video dan bukan pengganti renderer.
