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

## Tahap 5 — Motion System

**Status: SELESAI DAN TERVERIFIKASI DI MAIN untuk ruang lingkup Motion System.**

PR #16 telah digabung ke `main` pada commit `59987f39563dca4ff02c2ec0717ed6c09ef257c1`. CI push ke `main` run `46216422667` sukses; job `test` dan `benchmark` sama-sama lulus.

- [x] Model motion, track, keyframe, dan validasi nilai.
- [x] Interpolasi step, linear, ease-in, ease-out, dan ease-in-out.
- [x] Evaluator frame absolut dan komposisi prioritas replace/add.
- [x] Adapter transformasi instance Scene dan delta node CharacterRig.
- [x] Jalur konsumsi hasil evaluasi oleh Renderer Skia.
- [x] Adapter Universal Anchor menerima transformasi rig hasil evaluasi.
- [x] Kontrak proyek 1.1.0; proyek 1.0.0 tetap kompatibel tanpa properti motions.
- [x] Unit dan integrasi serta benchmark motion lulus di CI.
- [x] Artefak demo CI untuk frame awal, tengah, dan akhir dihasilkan dan diperiksa; bukti ini memverifikasi jalur gerak demo, bukan kualitas aset produksi independen.
- [x] Benchmark Motion dan benchmark renderer jalur produksi tersedia dari CI dan diperiksa.
- [x] Audit implementasi, merge PR #16, dan verifikasi CI pada `main`.
- [x] Uji penerimaan end-to-end memakai aset sumber independen CC0, sidecar aktual, AssetRegistry, SceneInstance, dan render Skia; artefak CI telah diperiksa.

Kamera tidak termasuk implementasi Motion System pada PR #16 dan tetap menjadi pekerjaan terpisah. Jangan menganggap Camera System telah tersedia.

**Gerbang:** terpenuhi untuk Motion System: tes, benchmark, merge, CI `main`, dan penerimaan end-to-end dengan aset sumber independen telah lulus. Kamera tetap di luar cakupan Tahap 5 ini.

## Tahap 6 — Environment dan Effects

**Status: SELESAI DAN TERVERIFIKASI DI MAIN.** 6A melalui PR #18 (merge `8895ba429960107b38006a23e984c409c3961254`; CI PR `46217959663`, CI main `46218174859` sukses). 6C melalui PR #19 (merge `9a3d5f964d5c2abb644d46c3094ce840a1f8a9f5`; CI PR `46218550735`, CI main `46218664825` sukses; artefak bayangan/mask diperiksa). 6D melalui PR #20 (merge `0bd638cbb0a0950c1d6f6322ef3a3eb34e946ff7`; CI PR `46218873837`, CI main `46218975230` sukses; artefak partikel frame 0, 15, 30, 45, dan 59 diperiksa). 6B melalui PR #22 (merge `c149612caabca3395e70a831c1da55b6b3c7c3ff`; CI PR `46220093714` dan CI main `46220658841` sukses untuk `test` dan `benchmark`). Uji 6B memverifikasi faktor kedalaman, translasi kamera, batas nilai, dan tidak adanya mutasi Transform dunia. Belum ada klaim inspeksi artefak visual khusus parallax. Lihat `docs/TAHAP_6_ENVIRONMENT_EFFECTS.md` untuk kontrak dan batas kemampuan.

- [x] 6A — Environment System: bidang dan kedalaman statis.
- [x] 6B — Kedalaman tampilan dan parallax berbasis Camera.
- [x] 6C — Effects System: bayangan dan mask.
- [x] 6D — Effects System: partikel deterministik.

**Gerbang:** terpenuhi untuk ruang lingkup Tahap 6: Environment 6A, parallax 6B, bayangan/mask 6C, dan partikel deterministik 6D telah digabung ke `main`; CI `test` dan `benchmark` pada head Tahap 6B lulus. Pemeriksaan kualitas seni dan validasi aset produksi tetap menjadi pekerjaan Tahap 9.

## Tahap 7 — Timeline System

**Status: SELESAI DAN TERGABUNG DI MAIN melalui PR #24 pada commit `c7b2677550dd56ff73cf7b723a9cd654c363e507`.** CI PR run `46223388743` lulus untuk job `test` dan `benchmark`.

Ruang lingkup tahap ini hanya model waktu dan pemetaan frame. Timeline menjadi sumber waktu global/lokal, tanpa mengambil alih evaluator Motion, Camera, Environment, Effects, Particles, atau renderer.

- [x] Model identitas runtime proyek, rentang proyek, dan rentang adegan dari urutan Scene yang sudah ada, tanpa mengubah JSON Schema 1.0.0/1.1.0.
- [x] Konversi frame/detik eksak dengan aturan pembulatan tunggal.
- [x] Pemetaan frame absolut proyek ke frame lokal adegan dan sebaliknya.
- [x] Rentang adegan setengah terbuka serta validasi batas.
- [x] Metadata transisi dasar dengan validasi adegan bertetangga dan rentang frame.
- [x] Integrasi kontrak frame Timeline dengan Motion dan Particle pada jalur render melalui frame lokal.
- [x] Uji determinisme frame acak dan kompatibilitas model Scene; benchmark pencarian frame tersedia untuk CI.
- [x] Audit kode, CI PR, dan sinkronisasi dokumentasi; PR #24 telah digabung ke `main`.

**Gerbang: TERPENUHI.** Frame proyek dipetakan langsung ke adegan dan frame lokal; evaluasi acak deterministik tanpa mutasi Scene; CI PR `test` dan `benchmark` lulus. Benchmark 50.000 pencarian pada 1.000 adegan mencatat rata-rata 2,46 mikrodetik per pencarian pada runner CI.

## Tahap 8 — Video Output

**Status: SELESAI DAN TERGABUNG DI MAIN melalui PR #26 pada commit `70eea72cac82e95b6cdc4cd57d77fb8b7598c2d5`.** CI PR run `46224159575` lulus: 260 pengujian dan job benchmark.

- [x] FrameSequence membaca spesifikasi tervalidasi, membangun Timeline, dan menghasilkan frame satu per satu.
- [x] Setiap frame proyek dipetakan ke adegan/frame lokal; Motion menerima frame lokal.
- [x] Encoder FFmpeg menerima RGBA melalui stdin, menggunakan libx264, dan menghasilkan MP4 tanpa audio.
- [x] Output ditulis ke berkas sementara dan dipindahkan secara atomik hanya setelah encoding berhasil.
- [x] CLI ekspor `video2d-export` dengan opsi executable, preset, CRF, dan overwrite.
- [x] Uji integrasi FFmpeg/FFprobe dan metadata dasar video.
- [x] Benchmark prototipe encoding pada 60 frame dengan pengukuran durasi, throughput, ukuran, dan hash keluaran.
- [x] Audit hasil tes, benchmark, metadata FFprobe, dan artefak MP4 CI.
- [x] Sinkronisasi dokumentasi final dan merge PR #26 ke `main`.

**Batas:** audio, mixing, subtitle, efek transisi visual, dan ekspor multi-track tidak termasuk. Tidak ada properti JSON baru; proyek 1.0.0/1.1.0 tetap kompatibel.

**Gerbang: TERPENUHI.** 260 tes lulus; FFprobe memverifikasi H.264, 320x180, 30 FPS, 60 frame, durasi 2 detik, tanpa audio. Uji kegagalan menjaga output lama. Benchmark fixture 60 frame menghasilkan 249,74 frame/detik pada runner CI; artefak MP4 diunduh dan diperiksa.

## Tahap 9 — Validasi produksi

**Status: SELESAI DAN TERVERIFIKASI DI MAIN.** PR #28 digabung melalui commit `cad9cb5d777690614c563d9f1ec2e20486eb4d58`. CI `main` run `46227125945` (run #1058) sukses pada 29 November 2026; job `test` dan `benchmark` keduanya sukses. PR #29 kemudian menambahkan cache dekode aset dan digabung melalui commit `de9fec7905e7c52858fe8d4b3d292e24bbe631f1`; CI `main` run `46227016647` juga sukses.

- [x] Uji proyek 1.0.0 dan 1.1.0 dengan FPS serta ukuran kanvas berbeda.
- [x] Uji penggunaan satu ID aset pada instance dan adegan berbeda.
- [x] Uji determinisme iterasi frame dan hasil decode dua MP4.
- [x] Tambahkan dan jalankan benchmark streaming 300 frame / 10 detik.
- [x] Verifikasi hasil tes, metadata MP4, performa, dan laporan CI.
- [x] Audit jalur kegagalan encoder, perlindungan output lama, dan penghapusan berkas sementara.
- [x] Dokumentasikan batas pengukuran memori Python dan memori native yang belum diukur.

**Bukti benchmark produksi 300 frame (CI main run #1058):** dua adegan, satu ID aset bersama, 320x180, 30 FPS, 300 frame, durasi FFprobe 10,0 detik, H.264. Waktu encoding 1,0833 detik; throughput 276,92 frame/detik; peak alokasi Python menurut `tracemalloc` 7.077.576 byte; ukuran MP4 6.693 byte. Angka performa berlaku untuk runner CI yang tercatat, bukan jaminan perangkat lain.

**Audit kegagalan dan memori:** pengujian encoder memastikan output lama tidak berubah saat render gagal. Implementasi encoder menghapus berkas sementara dalam blok `finally`. `tracemalloc` hanya mengukur alokasi Python; laporan benchmark tidak mengukur seluruh RSS/memori native Skia, Pillow, atau proses FFmpeg. Karena itu belum ada klaim anggaran memori native atau batas RSS produksi.

**Batas kemampuan:** validasi ini membuktikan kompatibilitas proyek 1.0.0/1.1.0 pada matriks uji, penggunaan ulang ID aset lintas adegan, determinisme frame dan ekspor, serta ekspor beban 300 frame. Ini bukan sertifikasi kualitas artistik aset produksi, bukan pengukuran memori native menyeluruh, dan bukan validasi audio. Cache dekode aset per iterasi frame didokumentasikan terpisah di [CACHE_DEKODE_ASET.md](CACHE_DEKODE_ASET.md).

**Gerbang: TERPENUHI untuk ruang lingkup Tahap 9.** Tes dan benchmark 300 frame lulus di CI `main`; metadata MP4 diperiksa melalui FFprobe; laporan memori dibaca dengan batas pengukuran dinyatakan; jalur kegagalan dan cleanup ditinjau. Pengukuran RSS/native memory menyeluruh tetap menjadi keterbatasan terdokumentasi, bukan klaim yang sudah dipenuhi.


## Tahap 10 — Audio System

**Status: SELESAI DAN TERVERIFIKASI DI MAIN.** Implementasi digabung melalui PR #32; finalisasi tes dan dokumentasi melalui PR #33. CI main run `46230685302` (#1085) sukses: 285 tes dan job `benchmark` lulus. Kontrak dan bukti: [TAHAP_10_AUDIO.md](TAHAP_10_AUDIO.md).

- [x] Model sumber audio lokal, rentang sumber/proyek, offset frame, gain linear, dan marker generik.
- [x] Sinkronisasi ke Timeline melalui satu konversi terpusat frame-ke-sampel dengan pembulatan half-up dari batas absolut.
- [x] Aturan durasi: trim audio panjang, isi hening untuk audio pendek; jangan ubah sumber waktu visual.
- [x] Mixing dasar beberapa sumber dan encoding/mux audio ke MP4.
- [x] Kompatibilitas proyek 1.0.0/1.1.0; properti audio opsional pada proyek 1.2.0.
- [x] Verifikasi durasi, sample rate, FPS, jumlah frame, determinisme visual, metadata FFprobe, dan fixture audio CC0 terpisah dari kode produksi.

**Gerbang: TERPENUHI.** Audio AAC-LC berhasil di-mux; 285 tes lulus di CI main run #1085; FFprobe memverifikasi stream audio/video dan durasi sampel; seluruh FPS kontrak diuji; fixture sintetis CC0 tersedia; frame RGBA sebelum/sesudah penambahan audio identik.
## Aturan perpindahan tahap

- Setiap tahap harus memiliki bukti dan pengujian.
- Jangan mengerjakan fitur tahap lanjut dengan mengorbankan kontrak tahap sebelumnya.
- Jangan menambahkan sistem genre atau aplikasi produksi ke engine inti.
- Perubahan urutan harus disertai alasan teknis dan pembaruan roadmap.


## Catatan audit main — 2026-11-29

Baseline teknis Character System stabil dan PR #1–#10 telah digabung. Validasi aset produksi, sidecar independen, inspeksi kualitas ilustrasi, dan pembuktian kontak visual lintas aset masih tertunda; semuanya bukan bagian dari klaim baseline teknis.

Benchmark CI mengukur jalur produksi `video2d.rendering.render_scene()` dengan backend Skia. Benchmark ini bukan perbandingan Pillow dan Skia. Pillow hanya menjadi format keluaran RGBA. Klaim perbandingan backend memerlukan dua implementasi independen dan workload setara.

PR #16 Tahap 5 telah digabung ke `main`. CI main run `46216422667` pada commit merge `59987f39563dca4ff02c2ec0717ed6c09ef257c1` lulus untuk job `test` dan `benchmark`. Artefak demo motion awal/tengah/akhir serta laporan benchmark dari run tersebut telah diperiksa. Validasi Motion System juga dijalankan pada aset uji CC0 yang dipisahkan dari kode: tujuh SVG karakter/properti dengan sidecar anchor aktual, dimuat melalui AssetRegistry dan dirender oleh Skia pada frame 0, 15, dan 29. Artefak CI run `46217065044` diperiksa. Aset ini merupakan aset uji independen, bukan klaim kualitas aset produksi.
