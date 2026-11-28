# Log Kerja — Integrasi CharacterRig ke Renderer

- **Tanggal:** 2026-11-28
- **Repositori:** `anwar-alzazali/Video2d`
- **Cabang kerja:** `fondasi/tahap-4-character-system`
- **PR:** [#5 — Tahap 4: Character System dan Rig 2D dasar](https://github.com/anwar-alzazali/Video2d/pull/5)
- **Status PR:** terbuka, draft, belum di-merge
- **Commit terakhir saat log dibuat:** `24d224e4572d96cb47deb5c8e66588cead178bbf`
- **CI terakhir:** [Run 46138521486](https://github.com/anwar-alzazali/Video2d/actions/runs/46138521486) — test dan benchmark berhasil

## 1. Ringkasan pekerjaan

Tahap 4 telah memiliki model karakter dan evaluasi rig dasar. Pekerjaan terbaru menghubungkan definisi karakter bertipe `rig` dengan backend Pillow agar bagian karakter yang terdaftar sebagai aset raster/vektor dapat dikomposisikan menjadi satu frame.

Perubahan utama:
- Renderer membaca berkas definisi karakter JSON versi `1.0.0`.
- Setiap node visual diselesaikan melalui `AssetRegistry`; berkas rig sendiri tidak dianggap sebagai gambar.
- `CharacterRig` memvalidasi referensi aset dan mengevaluasi pose dasar atau pose bernama.
- Matriks dunia node digabungkan dengan transformasi instance adegan, lalu diterapkan melalui inverse affine Pillow.
- Opacity instance diterapkan pada bagian karakter.
- Argumen runtime `character_poses` dapat memilih pose berdasarkan ID instance. Ini belum menjadi bagian dari kontrak JSON proyek atau Timeline.

## 2. Berkas yang disentuh

- `src/video2d/rendering/pillow_backend.py` — pemuatan rig dan komposisi node karakter.
- `tests/test_rendering.py` — pengujian komposisi aset dan karakter berbagian.
- `docs/TAHAP_4_CHARACTER_SYSTEM.md` — batas integrasi dan aturan origin rig.
- `docs/ROADMAP.md` — status pekerjaan Tahap 4.
- `docs/ARSITEKTUR.md` — pembaruan aliran tanggung jawab renderer.

## 3. Temuan dan perbaikan

Pengujian integrasi awal menemukan bagian karakter tidak muncul pada posisi piksel yang diharapkan. Penyebabnya adalah urutan koefisien affine yang dikirim ke `PIL.Image.transform` tidak mengikuti urutan yang diwajibkan Pillow.

Perbaikan dilakukan pada commit `24d224e`: pemetaan matriks internal `(a, b, c, d, tx, ty)` ke urutan koefisien Pillow telah dikoreksi.

Setelah perbaikan:
- Workflow test: **berhasil**.
- Workflow benchmark: **berhasil**.
- Run verifikasi: [46138521486](https://github.com/anwar-alzazali/Video2d/actions/runs/46138521486).

Catatan: CI hijau membuktikan pengujian otomatis yang ada lulus. Itu belum menggantikan pemeriksaan bukti visual dan uji karakter lintas adegan.

## 4. Batas implementasi saat ini

Hal-hal berikut belum boleh dianggap selesai:
- Belum ada bukti visual produksi yang memperlihatkan karakter lengkap dengan kepala, badan, kedua tangan, dan kedua kaki.
- Belum ada pembuktian karakter yang sama dipakai pada beberapa adegan dengan pose/transformasi berbeda.
- Pemilihan pose belum terhubung ke kontrak JSON proyek, Project Loader, Timeline, atau Motion System.
- Origin rig saat ini dipetakan ke posisi `x/y` instance; anchor instance tidak digunakan untuk rig karena bounding box karakter belum didefinisikan.
- Belum ada cache aset/rig, clipping, deformasi mesh, skinning, IK, constraint, atau ekspresi wajah semantik.
- Belum ada pipeline frame sequence dan ekspor MP4.

## 5. Instruksi kerja berikutnya

Kerjakan berurutan. Jangan melompat ke Tahap 5 sebelum gerbang visual Tahap 4 terbukti.

### Tugas 1 — Audit perilaku transformasi renderer

- [ ] Tinjau ulang konversi matriks internal ke koefisien inverse affine Pillow.
- [ ] Tambahkan pengujian untuk translasi, rotasi 90 derajat, skala nonuniform, pivot, opacity, dan transformasi gabungan.
- [ ] Pastikan hasil tidak bergeser setengah piksel secara tidak disengaja dan clipping tepi kanvas terdefinisi.
- [ ] Pastikan urutan gambar node konsisten dengan aturan hierarki dan `draw_order` yang dipilih CharacterRig.
- [ ] Pastikan kegagalan definisi rig/aset menghasilkan `RenderError` dengan pesan yang dapat ditindaklanjuti.

### Tugas 2 — Buat fixture karakter berbagian yang representatif

- [ ] Siapkan fixture karakter sederhana dari aset gambar terpisah: badan, kepala, lengan kiri/kanan, dan kaki kiri/kanan.
- [ ] Daftarkan seluruh bagian sebagai aset visual dan satu definisi karakter sebagai aset `rig`.
- [ ] Pastikan bagian tanpa geometri dapat berfungsi sebagai pivot/hubungan hierarki.
- [ ] Render pose dasar dan setidaknya dua pose berbeda, misalnya tangan turun dan tangan terangkat.
- [ ] Simpan frame hasil sebagai artefak CI agar dapat diperiksa, bukan hanya mengandalkan assert piksel.

### Tugas 3 — Buktikan penggunaan ulang lintas adegan

- [ ] Gunakan ID aset rig yang sama pada minimal dua adegan.
- [ ] Uji posisi, skala, rotasi instance, dan pilihan pose yang berbeda.
- [ ] Pastikan definisi karakter dan aset sumber tidak berubah setelah render.
- [ ] Pastikan output deterministik untuk input dan pose yang sama.
- [ ] Tambahkan uji regresi untuk dua instance karakter dalam satu adegan.

### Tugas 4 — Perjelas kontrak transformasi dan pose

- [ ] Dokumentasikan secara tegas ruang koordinat node, pivot, origin rig, dan transformasi instance.
- [ ] Tentukan apakah `draw_order` antar-node lintas kedalaman harus selalu depth-first atau memakai urutan gambar global. Jangan mengubah aturan diam-diam; tambahkan contoh dan tes.
- [ ] Rancang integrasi pose ke kontrak proyek hanya setelah kebutuhan runtime dan kompatibilitas versi dibahas.
- [ ] Jangan menambahkan keyframe/interpolasi ke Character System; itu tanggung jawab Motion System.

### Tugas 5 — Audit bertumpuk dan gerbang Tahap 4

- [ ] Audit perubahan PR #4 (Scene dan Asset System) sebagai dasar PR #5.
- [ ] Audit PR #5 dari sisi batas modul, validasi input, path aset, determinisme, dan kompatibilitas kontrak JSON.
- [ ] Pastikan seluruh CI PR #5 lulus pada commit terbaru.
- [ ] Perbarui roadmap dan log kerja berdasarkan bukti aktual.
- [ ] Minta audit/review sebelum mengubah status draft atau melakukan merge.

## 6. Kriteria selesai Tahap 4

Tahap 4 baru dapat dinyatakan selesai jika:
1. Karakter berbagian benar-benar terlihat pada hasil render, bukan hanya lolos evaluasi matriks.
2. Beberapa pose menghasilkan perbedaan visual yang benar dan konsisten.
3. Karakter yang sama dapat digunakan ulang pada beberapa adegan.
4. Transformasi parent-child, pivot, urutan gambar, opacity, dan determinisme memiliki tes.
5. Artefak frame dari GitHub Actions tersedia dan telah diperiksa.
6. CI hijau dan audit integrasi PR #4/#5 selesai.

## 7. Setelah Tahap 4

Jika seluruh gerbang di atas terpenuhi, lanjutkan ke **Tahap 5 — Motion dan Camera System**:
- evaluasi keadaan berdasarkan waktu/frame;
- keyframe dan interpolasi deterministik;
- gerak karakter/objek dengan pemisahan dari renderer;
- kamera, framing, zoom, dan gerak kamera;
- pengujian evaluasi pada waktu acak tanpa ketergantungan pada akumulasi delta waktu.

Jangan mulai encoder MP4, efek kompleks, atau fitur aplikasi produksi sebelum fondasi gerak, kamera, dan evaluasi adegan siap.

## 8. Aturan untuk pengembang penerus

- Lanjutkan dari cabang `fondasi/tahap-4-character-system` dan periksa commit terbaru terlebih dahulu.
- Gunakan GitHub Actions sebagai lingkungan pengujian; jangan menganggap tes lokal sebagai pengganti CI.
- Jangan merge PR #4 atau PR #5 tanpa audit dan persetujuan pemilik proyek.
- Jangan memilih backend renderer final hanya berdasarkan benchmark sintetis.
- Pertahankan Python sebagai bahasa utama logika engine dan jaga kontrak JSON tetap eksplisit.
- Hindari duplikasi tanggung jawab: Character System mengevaluasi rig, Asset System menyelesaikan aset, Scene menyimpan instance, Renderer mengubah keadaan menjadi piksel, Motion System kelak mengelola waktu/interpolasi.
## 9. Pembaruan bukti visual — 2026-11-28

- Commit workflow `42d6739` menjalankan fixture karakter multi-bagian sebagai bagian job benchmark.
- Kedua job CI pada run [46139129093](https://github.com/anwar-alzazali/Video2d/actions/runs/46139129093) berhasil.
- Artefak `benchmark-renderer-088f78e2fba157c4e4567929aadedaf2998ee3a7` berisi `karakter-pose-dasar.png` dan `karakter-pose-menyapa.png`.
- Pemeriksaan gambar membuktikan badan, kepala, lengan, dan kaki berhasil dikomposisikan. Namun pose menyapa pertama membuat lengan kanan melintas terlalu dekat dengan wajah; bukti ini belum memenuhi kualitas pose yang diharapkan.
- Tindak lanjut: parameter pose menyapa di fixture diubah pada commit `11b1e3d` untuk mengangkat lengan lebih tinggi. Hasil revisi wajib diperiksa ulang dari artefak CI sebelum dianggap benar.
- Catatan penting: fixture ini adalah bukti teknis renderer, bukan aset karakter produksi atau standar kualitas visual final.

## 10. Kelengkapan anatomi fixture — 2026-11-28

- Commit `41ff46e` memperbarui `scripts/render_character_showcase.py`.
- Leher kini menjadi node visual tersendiri di antara badan dan kepala; kepala menjadi anak leher sehingga transformasi leher diwariskan.
- Kedua tangan kini memiliki node telapak, ibu jari, telunjuk, jari tengah, jari manis, dan kelingking. Ruas jari dan ibu jari merupakan node terpisah dengan pivot lokal.
- Fixture menghasilkan tiga bukti pose: dasar, menyapa, dan menunjuk.
- Pose menyapa dan menunjuk memberi delta rotasi terpisah pada jari untuk membuktikan bahwa jari tidak lagi menjadi satu geometri telapak.
- Status verifikasi: menunggu GitHub Actions pada commit `41ff46e`. Struktur ini adalah rig demonstrasi; belum merupakan rig anatomi produksi, belum memiliki ruas jari bertingkat/fleksi multi-sendi, dan belum membuktikan kualitas visual akhir.


## 11. Pemeriksaan artefak dan penyempurnaan ruas jari — 2026-11-28

- Run [46139569322](https://github.com/anwar-alzazali/Video2d/actions/runs/46139569322) lulus pada job test dan benchmark.
- Artefak CI [15261665865](https://github.com/anwar-alzazali/Video2d/actions/runs/46139569322) telah diunduh dan diperiksa secara visual.
- Pose dasar memperlihatkan badan, kepala, leher, kedua lengan, telapak, jari, dan kaki. Pemeriksaan pose menyapa menemukan lengan kanan terangkat terlalu tinggi hingga melewati kepala; pose ini tidak diterima sebagai hasil final.
- Tindak lanjut pada commit `79b15bd`: sudut pose menyapa dikoreksi dan tiap jari diberi node anak untuk ruas ujung, sehingga rotasi ruas distal dapat diuji terpisah.
- Pose menunjuk juga diberi rotasi ruas ujung untuk tiga jari yang menekuk.
- Status perubahan terakhir: menunggu CI dan artefak baru. Jangan menyatakan kualitas pose final sebelum pemeriksaan visual ulang.
