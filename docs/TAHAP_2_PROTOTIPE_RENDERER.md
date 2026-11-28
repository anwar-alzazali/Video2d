# Tahap 2 — Prototipe Renderer dan Komposisi

## Tujuan

Membuktikan satu frame Hybrid 2D dapat dibentuk dari aset vektor dan raster, disusun menurut layer, lalu diberi transformasi dan opacity tanpa mencampur keputusan cerita ke dalam renderer.

## Implementasi awal

- Backend eksperimen pertama: Pillow untuk kanvas RGBA, transformasi bitmap, dan alpha compositing.
- Dekoder vektor: CairoSVG mengubah SVG menjadi bitmap RGBA sebelum komposisi.
- Urutan gambar: layer menaik; jika layer sama, urutan instance di JSON dipertahankan.
- Koordinat: x/y adalah posisi anchor dalam piksel kanvas; anchor default berada di pusat aset.
- Transformasi yang diuji: scale X/Y, rotasi terhadap pusat aset, opacity.
- Output: satu frame RGBA; encoding video belum termasuk tahap ini.
- Rig, keyframe, clipping, kamera, teks, dan efek tingkat lanjut belum didukung.

## Kandidat pembanding

Pillow + CairoSVG dibandingkan dengan Skia melalui workload sintetis yang sama secara konseptual: kanvas 1280x720, satu bentuk vektor kurva, satu aset raster, transformasi, rotasi, alpha, 3 iterasi pemanasan, dan 30 iterasi pengukuran. Skia menggambar kurva sebagai path native; Pillow merasterisasi SVG melalui CairoSVG. Karena jalur vektor keduanya berbeda, hasil visual dan checksum tidak harus identik. Perbandingan ini mengukur dua jalur implementasi yang layak, bukan kesetaraan piksel.

## Hasil benchmark GitHub Actions

Run CI: [46136194875](https://github.com/anwar-alzazali/Video2d/actions/runs/46136194875), commit `83b03376adba05f2971fc238353f7a73a140b00f`, 28 November 2026. Kedua job (`test` dan `benchmark`) berhasil.

| Metrik | Pillow + CairoSVG | Skia |
|---|---:|---:|
| Rata-rata per frame | 44,639 ms | 5,996 ms |
| Peak RSS | 48,63 MB | 78,19 MB |
| Peak alokasi Python (tracemalloc) | 0,13 MB | 0,01 MB |

Pada workload ini Skia sekitar 7,4 kali lebih cepat, dengan peak RSS sekitar 29,6 MB lebih tinggi. Angka ini hanya berlaku untuk runner dan workload tersebut; bukan klaim performa universal.

Bukti visual kedua backend diperiksa. Bentuk kurva, posisi, skala, rotasi, dan komposisi raster tampak selaras. Checksum piksel berbeda karena kedua backend menggunakan jalur rasterisasi yang berbeda. Artefak PNG dan laporan JSON disimpan pada artifact `benchmark-renderer-2c4310d165364a9b2a6c7c6dfcc1ef0a38409d46`.

## Protokol pengukuran

Benchmark berjalan di subprocess terpisah untuk setiap backend dan melaporkan waktu total/rata-rata per frame, peak RSS, peak alokasi Python (tracemalloc), dimensi kanvas, checksum piksel, dan PNG hasil render. Angka performa berlaku untuk runner pengujian tersebut, bukan klaim universal.

## Keterbatasan dan keputusan

- Workload masih sangat kecil: satu path kurva dan satu gambar raster.
- Pengujian belum mewakili scene graph kompleks, banyak layer, karakter ber-rig, keyframe, kamera, parallax, teks, filter, partikel, atau encoding video.
- Benchmark mengukur jalur implementasi yang secara visual sebanding, bukan dua implementasi yang identik pada tingkat instruksi.
- Peak RSS Skia lebih tinggi pada runner ini.
- Belum ada backend final yang dipilih. Skia layak diteruskan ke pengujian representatif, tetapi belum boleh dikunci sebagai backend produksi.
- Renderer harus tetap berada di belakang antarmuka agar pergantian backend tidak mengubah kontrak proyek.
- Cache aset dan pemisahan biaya pemuatan aset dari biaya menggambar perlu dievaluasi pada benchmark berikutnya.

Kontrak versi 1.0.0 belum memiliki properti clipping. Fitur tersebut menunggu revisi skema yang ditinjau terpisah.

## Status gerbang prototipe Tahap 2

- [x] Satu frame mencampur vektor dan raster pada backend pertama.
- [x] Urutan layer deterministik.
- [x] Transformasi dasar dan opacity bekerja.
- [x] Pengujian memastikan keluaran berulang identik.
- [x] Menyediakan workload pembanding Pillow dan Skia.
- [x] Benchmark kedua backend berhasil di GitHub Actions.
- [x] Hasil pengukuran dan bukti visual ditinjau.

Gerbang prototipe dasar Tahap 2 tercapai. Ini bukan persetujuan memilih backend final dan bukan bukti bahwa engine sudah siap untuk animasi produksi. Pengujian representatif harus dilanjutkan pada tahap Scene/Asset, Character, Motion/Camera, dan Environment.
