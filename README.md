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

**Baseline Character System, Motion System, dan Tahap 6 (Environment/Effects): TERIMPLEMENTASI DAN TERVERIFIKASI DI MAIN.** Character System PR #1–#10, Motion System PR #16, serta komponen Tahap 6 (PR #18–#22) telah digabung. Merge Tahap 6B berada pada commit `c149612caabca3395e70a831c1da55b6b3c7c3ff`; CI main run `46220658841` lulus untuk `test` dan `benchmark`. Tahap 6 mencakup Environment 6A, parallax 6B, bayangan/mask 6C, dan partikel deterministik 6D. Validasi aset produksi serta kualitas visual lintas aset tetap menjadi pekerjaan lanjutan. Tahap 7 (Timeline System) telah digabung melalui PR #24 pada commit `c7b2677550dd56ff73cf7b723a9cd654c363e507`; CI PR run `46223388743` lulus untuk job `test` dan `benchmark`. Tahap 8 (Video Output) telah digabung melalui PR #26 pada commit `70eea72cac82e95b6cdc4cd57d77fb8b7598c2d5`; CI PR run `46224159575` lulus dengan 260 pengujian serta benchmark. Prototipe 60 frame 320x180 menghasilkan MP4 H.264 30 FPS berdurasi 2 detik, throughput 249,74 frame/detik pada runner CI. Audio tetap di luar kontrak proyek saat ini.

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

## Ekspor video\n\nSetelah memasang FFmpeg pada sistem, ekspor proyek tervalidasi dengan:\n\n```bash\nvideo2d-export proyek.json hasil.mp4\n```\n\nGunakan `video2d-export --help` untuk opsi preset, CRF, executable FFmpeg, dan overwrite. Ekspor Tahap 8 menghasilkan video tanpa audio.\n\n## Batas lingkup

Video2d berfokus pada mesin animasi 2D. Pengarah cerita berbasis AI, bot, manajemen antrean produksi, paket genre, dan layanan distribusi video merupakan sistem eksternal yang dapat dibangun di atas engine setelah kontrak stabil.

## Status teknologi

Python ditetapkan sebagai bahasa utama untuk orkestrasi dan logika engine. Skia menjadi backend rasterisasi/komposisi yang diuji pada pipeline saat ini; keputusan perlu dievaluasi kembali bila workload produksi berubah. FFmpeg menjadi kandidat encoder video dan bukan pengganti renderer.
