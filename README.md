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

Proyek sedang mengembangkan fondasi engine melalui PR bertingkat Tahap 0–4. Character System dan Universal Anchor masih dalam audit; Tahap 4 belum dinyatakan selesai karena koreksi pivot, validasi integrasi, dan aset sumber untuk bukti visual lintas aset masih harus diverifikasi.

## Dokumen

- [Visi Proyek](docs/VISI_PROYEK.md)
- [Arsitektur](docs/ARSITEKTUR.md)
- [Aturan Modul](docs/ATURAN_MODUL.md)
- [Kontrak JSON](docs/KONTRAK_JSON.md)
- [Roadmap](docs/ROADMAP.md)
- [Tahap 4 — Character System](docs/TAHAP_4_CHARACTER_SYSTEM.md)
- [Desain Geometri, Anchor, dan Rig](docs/DESAIN_GEOMETRI_ANCHOR_RIG.md)

## Batas lingkup

Video2d berfokus pada mesin animasi 2D. Pengarah cerita berbasis AI, bot, manajemen antrean produksi, paket genre, dan layanan distribusi video merupakan sistem eksternal yang dapat dibangun di atas engine setelah kontrak stabil.

## Status teknologi

Python ditetapkan sebagai bahasa utama untuk orkestrasi dan logika engine. Kandidat teknologi rendering, komposisi, serta encoding masih harus diuji sebelum dibakukan. FFmpeg menjadi kandidat encoder video dan bukan pengganti renderer.
