# Roadmap Video2d

Roadmap ini mengurutkan pembangunan berdasarkan dependensi teknis. Tahap berikutnya tidak dianggap selesai hanya karena berkas atau kelas sudah dibuat.

## Tahap 0 — Fondasi arsitektur

- [x] Menetapkan visi Hybrid 2D.
- [x] Menetapkan batas lingkup engine.
- [x] Menetapkan tanggung jawab modul.
- [x] Menyusun rancangan awal kontrak JSON.
- [ ] Meninjau dan menyetujui keputusan koordinat, waktu, transformasi, dan rig.
- [ ] Menentukan kriteria prototipe renderer.

**Gerbang:** kontrak dan batas antarmodul cukup jelas untuk diimplementasikan tanpa keputusan tersembunyi.

## Tahap 1 — Kontrak dan validator

- [x] Membuat JSON Schema formal versi 1.0.0.
- [x] Menetapkan aturan waktu berbasis frame integer.
- [x] Menetapkan koordinat kanvas dan nilai efektif transformasi.
- [x] Membuat validator struktur dan konsistensi referensi.
- [x] Membuat fixture dan pengujian validasi.
- [x] Menambahkan perintah CLI untuk validasi.
- [x] Menjalankan dan meluluskan CI pada pull request.
- [ ] Meninjau kompatibilitas dan batas kontrak sebelum dinyatakan stabil.

**Gerbang:** spesifikasi dapat divalidasi secara deterministik tanpa melakukan rendering; seluruh pengujian Tahap 1 lulus di CI.

## Tahap 2 — Prototipe renderer dan komposisi

- [x] Membuat backend awal Pillow + CairoSVG.
- [x] Menggambar aset vektor SVG dan memuat aset raster.
- [x] Menyusun layer dengan urutan deterministik.
- [x] Menerapkan transformasi dasar dan opacity.
- [x] Menguji determinisme frame.
- [x] Membandingkan kandidat renderer kedua pada workload sintetis.
- [x] Mengukur waktu render dan penggunaan memori di GitHub Actions.
- [x] Meninjau bukti visual hasil render.

**Catatan historis Tahap 2:** pada commit `83b03376`, Skia unggul pada waktu render workload sintetis tetapi belum dipilih sebagai backend final. Keputusan itu kemudian diperbarui pada Tahap 4: Skia kini menjadi backend produksi untuk rasterisasi dan komposisi; Pillow hanya format pertukaran RGBA dan alat penyusunan lembar diagnostik.

## Tahap 3 — Scene dan Asset System

- [x] Membuat AssetRegistry dan resolver path lokal.
- [x] Memisahkan definisi aset dari instance adegan.
- [x] Membuat model Scene, SceneInstance, dan Transform bertipe.
- [x] Menetapkan pengurutan layer yang stabil.
- [x] Mengintegrasikan registry dan model scene ke renderer prototipe.
- [x] Menambahkan pengujian unit dan integrasi.
- [x] Meluluskan CI (run `46137549409`).
- [ ] Menyelesaikan audit integrasi dan menutup PR bertumpuk.

**Gerbang:** adegan dibangun dari model bertipe; semua ID aset diselesaikan melalui satu registry; path aset tidak dapat keluar dari root proyek; renderer tidak memiliki parser atau resolver aset sendiri.

## Tahap 4 — Character System

**Status baseline teknis: STABIL (PR #1–#10 telah digabung).**

- [x] Model karakter, node rig, pivot, dan pose.
- [x] Validasi hierarki, siklus, konektivitas, bounds, dan nilai numerik.
- [x] Transformasi lokal/dunia dan evaluasi pose deterministik.
- [x] Integrasi rig dan komposisi melalui backend Skia.
- [x] Universal Anchor backend-agnostik dan adapter matriks dunia.
- [x] Solver IK dua ruas beserta kasus degenerat dan batas transformasi.
- [x] Unit test, integrasi, dan benchmark jalur produksi pada baseline.

**Validasi aset produksi — belum selesai, bukan penghalang baseline teknis:**
- [ ] Menguji aset karakter, properti, dan lingkungan sumber independen beserta sidecar aktual.
- [ ] Memeriksa kontak lintas instance melalui AssetRegistry dan SceneInstance.
- [ ] Memeriksa artefak visual aktual dari `render_scene()`, bukan fixture ilustrasi sintetis.

**Gerbang:** baseline teknis dianggap stabil setelah seluruh tes dan benchmark lulus pada head terbaru. Validasi kualitas seni dan aset produksi tetap menjadi pekerjaan tersendiri. Interpolasi gerak, pemeliharaan hubungan sepanjang waktu, dan kamera berada di tahap berikutnya.

## Tahap 5 — Motion dan Camera System

**Status: implementasi Motion System sedang berjalan; belum dinyatakan selesai.**

- [x] Model motion, track, keyframe, dan validasi nilai.
- [x] Interpolasi step, linear, ease-in, ease-out, dan ease-in-out.
- [x] Evaluator frame absolut dan komposisi prioritas replace/add.
- [x] Adapter transformasi instance Scene dan delta node CharacterRig.
- [x] Jalur konsumsi hasil evaluasi oleh Renderer Skia.
- [x] Adapter Universal Anchor menerima transformasi rig hasil evaluasi.
- [x] Kontrak proyek 1.1.0; proyek 1.0.0 tetap kompatibel tanpa properti motions.
- [x] Unit dan integrasi awal serta benchmark motion.
- [ ] Uji penerimaan end-to-end memakai aset sumber independen.
- [ ] Bukti render awal/tengah/akhir dari workflow CI dan inspeksi artefak.
- [ ] Verifikasi benchmark pada runner CI dan bandingkan baseline.
- [ ] Audit seluruh hasil, merge ke main, dan verifikasi CI main.

Kamera dan framing tetap berada dalam ruang lingkup tahap ini hanya jika ditambahkan sebagai pekerjaan terpisah setelah Motion System stabil; bukan bagian dari kontrak gerakan saat ini.

**Gerbang:** seluruh uji penerimaan, bukti Skia aktual, benchmark, dan CI lulus; evaluasi frame acak menghasilkan hasil identik.

## Tahap 6 — Environment dan Effects

- Latar berlapis.
- Kedalaman dan parallax.
- Properti lingkungan.
- Bayangan, mask, partikel, dan efek yang terukur.

**Gerbang:** beberapa jenis lingkungan dapat dibuat dari aset dan parameter tanpa mengubah core.

## Tahap 7 — Timeline dan Video Output

- Timeline multiadegan.
- Penentuan durasi dan frame.
- Transisi.
- Pipeline frame sequence.
- Integrasi encoder video.
- Sinkronisasi audio sebagai kemampuan terpisah.

**Gerbang:** proyek multiadegan menghasilkan video dengan durasi dan frame rate yang sesuai spesifikasi.

## Tahap 8 — Validasi produksi

- Uji beberapa proyek dengan spesifikasi berbeda.
- Uji penggunaan ulang aset.
- Uji determinisme.
- Uji performa dan memori.
- Uji kegagalan dan pemulihan.
- Dokumentasi batas kemampuan engine.

**Gerbang:** engine terbukti dapat digunakan ulang, bukan hanya menjalankan satu demo.

## Aturan perpindahan tahap

- Setiap tahap harus memiliki bukti dan pengujian.
- Jangan mengerjakan fitur tahap lanjut dengan mengorbankan kontrak tahap sebelumnya.
- Jangan menambahkan sistem genre atau aplikasi produksi ke engine inti.
- Perubahan urutan harus disertai alasan teknis dan pembaruan roadmap.


## Catatan audit main — 2026-11-29

Baseline teknis Character System stabil dan PR #1–#10 telah digabung. Validasi aset produksi, sidecar independen, inspeksi kualitas ilustrasi, dan pembuktian kontak visual lintas aset masih tertunda; semuanya bukan bagian dari klaim baseline teknis.

Benchmark CI mengukur jalur produksi `video2d.rendering.render_scene()` dengan backend Skia. Benchmark ini bukan perbandingan Pillow dan Skia. Pillow hanya menjadi format keluaran RGBA. Klaim perbandingan backend memerlukan dua implementasi independen dan workload setara.
