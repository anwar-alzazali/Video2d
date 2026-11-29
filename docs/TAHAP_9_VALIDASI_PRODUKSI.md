# Tahap 9 — Validasi Produksi

## Tujuan

Membuktikan pipeline dapat dipakai pada lebih dari satu proyek, adegan, dan beban ekspor yang lebih panjang. Tahap ini memvalidasi sistem yang ada; bukan alasan menambah format JSON, plugin, audio, atau lapisan abstraksi baru.

## Matriks validasi

| Area | Bukti | Hasil |
|---|---|---|
| Variasi proyek | Proyek 1.0.0 dan 1.1.0, ukuran kanvas dan FPS berbeda | Lulus; frame, dimensi, FPS, dan urutan adegan sesuai kontrak |
| Penggunaan ulang aset | ID aset sama dipakai instance berbeda pada adegan berbeda | Lulus; isi visual muncul pada kedua adegan tanpa berbagi transformasi |
| Determinisme frame | Iterasi ulang FrameSequence | Lulus; indeks dan byte RGBA identik |
| Determinisme ekspor | Dua MP4 dari input sama didekode menjadi RGBA | Lulus; byte frame hasil decode identik |
| Beban panjang | 300 frame, dua adegan, 320x180, 30 FPS | Lulus; FFprobe melaporkan H.264, 300 frame, durasi 10 detik, dimensi dan FPS tepat |
| Memori Python | `tracemalloc` selama ekspor streaming | Diukur; peak alokasi Python 7.077.576 byte pada run yang dicatat |
| Kegagalan | Tes encoder Tahap 8 dan pemeriksaan implementasi | Output lama tetap utuh saat render gagal; berkas sementara dihapus melalui blok `finally` |

## Bukti CI dan benchmark

PR #28 telah digabung ke `main` pada commit `cad9cb5d777690614c563d9f1ec2e20486eb4d58`. CI push ke `main`, run #1058 dengan ID `46227125945`, selesai sukses pada 29 November 2026. Kedua job, `test` dan `benchmark`, sukses.

Log job benchmark pada run tersebut mencatat:

- Proyek 1.1.0, dua adegan, satu ID aset bersama.
- 300 frame pada 30 FPS, kanvas 320x180.
- FFprobe: H.264, 320x180, 30/1 FPS, 300 frame, durasi 10,0 detik.
- Waktu encoding: 1,0833 detik.
- Throughput: 276,92 frame/detik.
- Peak alokasi Python `tracemalloc`: 7.077.576 byte.
- Ukuran MP4: 6.693 byte.

Angka ini merupakan hasil satu runner GitHub Actions, bukan target latensi atau jaminan performa untuk semua perangkat. Laporan benchmark renderer yang disimpan sebagai artefak CI merupakan benchmark jalur `render_scene()` terpisah; jangan mencampur angkanya dengan benchmark ekspor 300 frame.

## Audit kegagalan dan memori

Pengujian `test_kegagalan_render_tidak_merusak_output_sebelumnya` memastikan output lama tidak berubah ketika render gagal meskipun `overwrite=True`. Implementasi `FFmpegEncoder.encode()` menempatkan penghapusan berkas sementara di blok `finally`, termasuk pada jalur kegagalan. Tes ini membuktikan perlindungan output; penghapusan sementara ditinjau dari jalur implementasi.

Batas pengukuran memori harus dibaca dengan tepat:

- `tracemalloc` hanya mengukur alokasi Python.
- Nilai peak 7.077.576 byte bukan total RSS proses.
- Memori native Skia/Pillow dan proses FFmpeg tidak seluruhnya tercakup oleh pengukuran tersebut.
- Belum ada pengukuran RSS/native memory menyeluruh atau anggaran memori produksi. Hal ini merupakan keterbatasan yang diketahui, bukan hasil yang sudah dibuktikan.

## Batas cakupan dan kemampuan

Validasi ini membuktikan kompatibilitas proyek 1.0.0/1.1.0 pada matriks uji, penggunaan ulang ID aset lintas adegan, determinisme frame dan ekspor, serta ekspor streaming 300 frame. Validasi ini tidak menyatakan kualitas artistik aset produksi, tidak mengukur seluruh memori native, dan tidak mencakup audio.

Cache dekode aset per iterasi frame ditambahkan secara terpisah melalui PR #29 dan telah digabung ke `main` pada commit `de9fec7905e7c52858fe8d4b3d292e24bbe631f1`. CI main run `46227016647` sukses. Kontrak cache dan asumsi bahwa aset tidak berubah selama satu iterasi dijelaskan di [CACHE_DEKODE_ASET.md](CACHE_DEKODE_ASET.md).

## Gerbang penyelesaian

**TERPENUHI untuk ruang lingkup Tahap 9.** Tes validasi produksi dan benchmark 300 frame lulus di CI `main`; metadata MP4 diverifikasi melalui FFprobe; laporan memori dibaca dengan batas pengukuran yang dinyatakan; jalur kegagalan encoder dan cleanup berkas sementara ditinjau. Pengukuran RSS/native memory menyeluruh tetap menjadi keterbatasan terdokumentasi dan tidak diklaim selesai.
