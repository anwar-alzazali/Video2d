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

- Transformasi berdasarkan waktu.
- Keyframe dan interpolasi.
- Gerak dasar karakter dan objek.
- Koordinat dunia dan kamera.
- Gerakan kamera dan framing.

**Gerbang:** keadaan adegan dapat dievaluasi pada waktu acak dan menghasilkan hasil yang konsisten.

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


### Bukti Universal Anchor — pembaruan 2026-11-28

- [x] Memuat metadata sidecar melalui AssetRegistry.
- [x] Mengonversi SceneInstance menjadi AnchorAsset dengan matriks dunia per instance.
- [x] Menambahkan pengujian integrasi karakter, properti, kursi, meja, dan lantai melalui satu kontrak.
- [x] Mempertahankan lima alias tubuh lama sebagai adapter kompatibilitas.
- [ ] Menjalankan ulang CI pada commit perbaikan dan memeriksa artefak visual terbaru.
- [ ] Memeriksa hasil render pegangan, duduk, sandaran, pijakan, permukaan, serta penggunaan ulang aset.

Gerbang Tahap 4 tetap terbuka sampai kedua butir pemeriksaan terakhir selesai. Status CI dari commit sebelumnya tidak dapat dipakai untuk menyatakan commit perbaikan telah lulus.


### Koreksi status audit Tahap 4 — 2026-11-29

Bukti visual fixture yang dibuat dengan menggambar karakter/properti melalui string SVG atau geometri dalam skrip Python tidak sah untuk gerbang Tahap 4 dan telah dikeluarkan dari CI. Butir berikut yang sebelumnya dicentang hanya berdasarkan fixture tersebut harus dianggap **belum terbukti**:
- [ ] Membuktikan rig dengan aset karakter sumber independen, bukan gambar pengganti yang dibuat skrip.
- [ ] Membuktikan Universal Anchor dengan sidecar aktual untuk karakter, properti, dan lingkungan melalui AssetRegistry dan SceneInstance.
- [ ] Membuktikan kontak lintas instance tanpa menurunkan transformasi properti dari anchor karakter.
- [ ] Memeriksa artefak visual Skia aktual dari `render_scene()`.

Catatan status: **BELUM LULUS** di atas merujuk pada validasi aset produksi dan bukti visual lintas aset, bukan pada kesiapan fondasi perangkat lunak. Gerbang baseline teknis Character System ditetapkan terpisah pada bagian keputusan baseline di bawah; ketersediaan aset produksi tidak menghalangi baseline tersebut.


### Keputusan baseline teknis Character System — 2026-11-29

Gerbang Tahap 4 dipisahkan menjadi dua hal agar pembangunan engine tidak tertahan oleh pekerjaan aset:

**Baseline teknis Character System (wajib sebelum merge):** validasi definisi dan hierarki rig, transformasi lokal/dunia, pivot, pose deterministik, render order, adapter anchor berbasis matriks, IK dua ruas beserta kasus degenerat/batas transformasi, integrasi renderer, seluruh tes, dan benchmark pada head terbaru.

**Validasi aset produksi (ditunda, bukan penghalang baseline):** audit kualitas ilustrasi, sidecar dari aset sumber eksternal, serta inspeksi visual kontak lintas karakter/properti/lingkungan. Fixture teknis hanya boleh membuktikan kontrak dan perilaku matematis; tidak boleh diklaim sebagai aset produksi.

**Status baseline teknis Character System: STABIL.** PR #1–#10 telah digabung berurutan. CI pada main pasca-merge, commit `4f218d9a3329cd9de4d25dd3d4a34915d580af0f`, lulus pada run `46200016284` (job test dan benchmark sukses). Status ini tidak menyatakan validasi aset produksi, Motion System, kamera, timeline, audio, atau ekspor video selesai.


## Catatan audit main — 2026-11-29

Audit menemukan inkonsistensi status roadmap lama. Bagian Tahap 4 di atas menjadi status otoritatif: baseline perangkat lunak Character System stabil, sedangkan validasi aset produksi belum selesai. Butir lama yang menyebut seluruh audit visual sebagai gerbang baseline tidak lagi berlaku.

Benchmark CI mengukur jalur produksi `video2d.rendering.render_scene()` dengan backend Skia. Benchmark ini bukan perbandingan Pillow dan Skia; Pillow hanya menjadi format keluaran RGBA. Klaim perbandingan backend memerlukan implementasi pembanding independen dan workload yang setara.
