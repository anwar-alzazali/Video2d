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

- [x] Membuat model karakter, node rig, pivot, dan pose internal.
- [x] Memvalidasi ID node, root, parent, siklus, dan konektivitas.
- [x] Mengevaluasi transformasi parent-child menjadi matriks dunia.
- [x] Menerapkan delta pose secara deterministik tanpa mutasi definisi.
- [x] Menghubungkan referensi node ke AssetRegistry.
- [x] Mengintegrasikan evaluasi rig dan komposisi karakter melalui backend Skia; Pillow hanya format pertukaran RGBA.
- [x] Memisahkan pivot, anchor geometri, dan titik kait tubuh; mempertahankan lima titik kait baku.
- [x] Menyediakan kontrak anchor universal backend-agnostik untuk karakter, benda, lingkungan, dan komponen aset.
- [x] Menyediakan resolusi posisi/orientasi dunia, pencocokan kompatibilitas, kapasitas, constraint dasar, dan representasi interaksi multi-anchor.
- [x] Menyediakan solver IK dua ruas yang tidak bergantung pada bentuk geometri karakter.
- [ ] Membuktikan satu kontrak rig dengan aset sumber aktual melalui artefak visual yang dirender jalur produksi.
- [ ] Memeriksa artefak visual universal anchor dan demonstrasi koneksi lintas aset dari CI setelah inspeksi visual.
- [ ] Memeriksa enam kategori pose humanoid, artikulasi tangan, IK tangan/kaki, dan occlusion pada artefak CI.
- [ ] Meluluskan seluruh tes proyek dan audit visual.

**Gerbang:** satu implementasi CharacterRig dapat mengevaluasi geometri/proporsi karakter yang berbeda; transformasi dan IK tetap sama, render order eksplisit, anchor universal dapat dipakai lintas aset serta koneksi dan transformasi dunianya dibuktikan. Seluruh bukti visual diperiksa. Interpolasi dan pemeliharaan hubungan sepanjang waktu tetap menjadi tanggung jawab Motion/Interaction System.

### Integrasi Universal Anchor dengan Asset dan Scene

- [x] Menetapkan sidecar metadata anchor tanpa mengubah skema proyek 1.0.0.
- [x] Memuat dan memvalidasi metadata geometri serta anchor melalui AssetRegistry.
- [x] Menyediakan adapter SceneInstance menjadi AnchorAsset dengan transformasi dunia.
- [x] Menyamakan pivot renderer dengan pivot metadata aset.
- [ ] Meluluskan tes integrasi dan CI pada branch PR.

**Gerbang:** metadata dari berkas aset dapat dipakai oleh Universal Anchor melalui AssetRegistry dan SceneInstance; definisi aset dapat digunakan oleh banyak instance dengan transformasi berbeda.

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
