# Tahap 4 — Character System

## Tujuan

Menyediakan model karakter 2D yang dapat disusun dari bagian-bagian terpisah, memiliki hierarki parent-child, pivot eksplisit, dan dapat dievaluasi menjadi transformasi dunia deterministik. Tahap ini membangun fondasi rig dan integrasi awal ke renderer Skia; belum membuat editor karakter atau sistem deformasi.

## Batas tanggung jawab

- `video2d.characters` memiliki definisi karakter, node rig, pose, validasi hierarki, dan evaluasi transformasi.
- `video2d.assets` memiliki resolusi ID aset. CharacterRig meminta metadata registry untuk memvalidasi referensi, tetapi tidak membuka berkas aset.
- `video2d.scene` tetap memiliki instance karakter di dalam adegan.
- Renderer memuat berkas rig, meminta evaluasi CharacterRig, lalu menggambar geometri node melalui AssetRegistry.
- Timeline dan interpolasi antar-pose menjadi tahap Motion System berikutnya.

## Model data internal

Definisi karakter menggunakan `character_format_version: 1.0.0` dan memuat `id`, `root_node`, `nodes`, dan `poses`.

Setiap node memiliki ID, parent opsional, asset ID opsional, draw order, posisi lokal, pivot, rotasi, dan skala. Node tanpa asset ID diperbolehkan sebagai simpul transformasi/pivot saja. Node dengan aset harus menunjuk aset terdaftar bertipe `vector` atau `raster`.

Pose bernama menyimpan delta lokal per node: perpindahan x/y, perubahan rotasi, dan pengali skala. Pose kosong berarti pose dasar. Evaluasi pose tidak mengubah definisi asli.

## Aturan hierarki dan transformasi

- Setiap ID node harus unik dan tidak kosong.
- Tepat satu node menjadi root dan root tidak memiliki parent.
- Semua parent harus ada; siklus dan node yang tidak terhubung ke root ditolak.
- Nilai transformasi harus finite; skala nol/negatif ditolak.
- Pivot dinyatakan dalam koordinat lokal node.
- Transformasi dunia dihitung dari root ke anak secara deterministik.
- Hasil evaluasi node visual diurutkan secara global berdasarkan `render_order` menaik, lalu urutan deklarasi node yang stabil untuk nilai setara. Kedalaman hierarki hanya menentukan transformasi parent-child, bukan urutan gambar.
- Pose yang merujuk node tidak dikenal ditolak.
- `validate_assets(registry)` memastikan referensi aset tersedia dan bertipe visual.

## Integrasi renderer Skia

- Instance Scene dengan aset bertipe `rig` dibaca sebagai dokumen karakter versi `1.0.0`.
- Setiap node visual dimuat melalui AssetRegistry; berkas rig tidak diperlakukan sebagai gambar.
- Matriks dunia node digabungkan dengan transformasi instance Scene, kemudian diterapkan ke kanvas melalui matriks affine pada Skia Canvas.
- Origin rig `(0, 0)` dipetakan ke posisi instance `x/y`. Anchor instance tidak digunakan untuk rig karena definisi karakter belum memiliki bounding box.
- Opacity instance diterapkan pada seluruh bagian karakter.
- Pose dapat dipilih melalui argumen runtime `character_poses` dengan kunci ID instance; ini belum menjadi properti kontrak JSON proyek.
- Integrasi ini adalah renderer awal berbasis Skia; belum mencakup cache, clipping, deformasi mesh, atau optimasi batching.

## Desain ulang geometri dan anchor

Fixture visual lama belum memenuhi gerbang visual: aset memakai kanvas SVG 96x96 seragam, anchor anatomi tidak eksplisit, lengan belum dipisah menjadi segmen bahu-siku-pergelangan, dan tangan dibangun dari potongan yang hanya bersentuhan. Revisi koordinat telapak/jari tidak menyelesaikan akar masalah.

Acuan implementasi berikutnya adalah [Desain Ulang Geometri dan Anchor Rig 2D](DESAIN_GEOMETRI_ANCHOR_RIG.md). Keputusan penting:
- geometri aset memakai viewBox/bounds rapat dan koordinat lokal yang eksplisit;
- anchor sambungan dibedakan dari pivot rotasi;
- sendi bahu, siku, pergelangan, pinggul, dan lutut direpresentasikan sebagai joint transform-only;
- bagian visual anggota tubuh memakai overlap geometri yang disengaja;
- metadata bounds, anchor, dan pivot divalidasi saat rig dimuat: wajib, finite, berada dalam batas wajar, serta referensi sambungan harus ada;
- pivot di luar bounds ditolak kecuali diizinkan secara eksplisit dengan alasan;
- pose hanya menggerakkan sendi, bukan menggeser telapak/jari secara manual untuk menutupi sambungan;
- render order global eksplisit dan terpisah dari hierarki transformasi; occlusion diuji saat lengan menyilang torso dan tangan mendekati wajah/leher;
- enam pose uji wajib: netral, tangan dekat dagu/kepala, menjangkau, mengepal/menunjuk, duduk, dan badan mencondong dengan tangan menyilang/terangkat.

Desain ini merupakan kontrak internal fixture/Character System. Tidak mengubah JSON Schema proyek publik 1.0.0. Implementasi tidak boleh mengklaim Tahap 4 selesai sebelum semua pose fixture lolos pemeriksaan visual dari artefak CI.

## Persyaratan validasi dan bukti visual tambahan

Validasi anchor/pivot wajib dijalankan saat pemuatan definisi rig, bukan di dalam render loop. Error harus menyebut ID node/aset, nama anchor, koordinat, dan bounds. Nilai kosong/null, non-finite, di luar bounds, atau referensi sambungan yang tidak dikenal harus ditolak sebelum komposisi frame.

Z-order harus memakai `render_order` eksplisit yang stabil. Kedalaman parent-child hanya menentukan transformasi; tidak otomatis menentukan urutan komposisi. Tes visual harus mencakup lengan/tangan di belakang dan di depan torso, serta tangan yang melintas dekat wajah/leher.

Enam kategori pose uji di atas wajib menghasilkan artefak CI. Setiap kategori harus diperiksa pada sudut sendi yang menantang, termasuk tekukan siku/lutut dan rotasi pergelangan. CI hijau saja tidak cukup tanpa inspeksi visual.

## Yang belum dikerjakan

- Integrasi pemilihan pose ke kontrak proyek dan Timeline/Motion System.
- Pembacaan format karakter otomatis oleh Project Loader.
- IK multi-segmen, constraint lanjutan, skinning, deformasi mesh, dan bone weighting.
- Pemilihan ekspresi sebagai kontrol runtime semantik; fixture membuktikan lima variasi mulut dengan pergantian aset modular.
- Interpolasi, easing, keyframe, dan sinkronisasi gerak dengan timeline.
- Ekspor video.

## Gerbang Tahap 4

- Model karakter dan node immutable.
- Validasi struktur, referensi aset, dan nilai numerik.
- Evaluasi transformasi parent-child, pivot, dan urutan gambar memiliki pengujian.
- Pose dapat dievaluasi tanpa memutasi definisi karakter.
- Integrasi visual membuktikan karakter berbagian dapat ditampilkan dalam beberapa pose.
- CI lulus. PR tetap draft dan tidak di-merge sebelum audit.


## Backend rendering

Skia (`skia-python`) menjadi backend utama untuk rasterisasi dan komposisi. Jalur CPU adalah baseline wajib; GPU merupakan optimasi opsional di tahap berikutnya. CharacterRig tetap backend-agnostik dan hanya menghasilkan matriks dunia serta urutan gambar.

- Aset raster didekode oleh Skia.
- SVG sementara dikonversi ke PNG melalui CairoSVG lalu didekode Skia; ini jalur transisi, bukan target akhir geometri vektor.
- Bagian karakter prosedural berikutnya sebaiknya digambar langsung menggunakan Skia Path agar kurva, joint cap, overlap, dan stroke tidak bergantung pada kanvas bitmap per bagian.
- Pillow hanya menjadi format pertukaran frame RGBA dan utilitas kompatibilitas.
- Benchmark sintetis Pillow-vs-Skia dipertahankan sebagai alat regresi historis, bukan sebagai penentu backend produksi. Pengukuran kinerja produksi harus mencatat jalur Skia yang benar-benar dipakai dan workload representatif.


## Revisi fixture visual dan sambungan rig — 2026-11-28

Fixture karakter dibangun ulang dengan SVG berukuran intrinsik dan `viewBox` spesifik, bukan kanvas 96×96 seragam. Aset uji kini memisahkan torso, leher, kepala, mata, iris, pupil, alis, hidung, mulut, bahu, segmen lengan, telapak, jari, paha, betis, dan sepatu. Skrip menghasilkan sepuluh render pose pada 480×480.

CharacterDefinition internal menerima daftar `connections` berisi `parent_node`, `parent_anchor`, `child_node`, dan `child_anchor`. CharacterRig memvalidasi keberadaan node/anchor, hubungan parent langsung, dan kesamaan posisi anchor di ruang dunia pada setiap evaluasi pose. Kontrak JSON proyek publik 1.0.0 tidak berubah.

Catatan: fixture ini merupakan tahap geometri prosedural awal, bukan aset karakter final produksi. Ekspresi mulut disediakan sebagai aset modular; pemilihan ekspresi runtime dan evaluasi visual seluruh ekspresi masih perlu dilengkapi. Render sepuluh pose wajib diperiksa pada artefak CI sebelum gerbang visual dinyatakan lulus.


### Bukti ekspresi dan penggunaan ulang

Skrip showcase menghasilkan lima artefak ekspresi (`netral`, `senang`, `sedih`, `takut`, `marah`) dengan mengganti aset mulut pada definisi rig internal yang sama. Ini membuktikan modularitas aset wajah, tetapi belum menyediakan API ekspresi runtime pada kontrak karakter publik. Pengujian rendering juga memastikan definisi karakter yang sama dapat dipakai oleh dua adegan dengan transformasi instance berbeda.


## Adopsi fondasi rig dan IK dari NewMotion — 2026-11-28

### Hasil pembacaan implementasi referensi

- `rangka()` menyusun anggota tubuh sebagai rantai titik sendi, lalu menggambar ruas dengan garis berujung bundar. Kaki memakai rantai pangkal-paha-lutut-telapak; pada kondisi tertentu posisi lutut dihitung ulang agar telapak mencapai titik pijak.
- `ik2(A, P, l1, l2, atas)` memakai hukum cosinus. Jarak sasaran dijepit ke rentang panjang dua ruas dengan margin 0,5 px, dua kandidat siku/lutut dihitung, lalu cabang dipilih berdasarkan sisi tekukan atas/bawah.
- `POSE` menyimpan pose dasar sebagai perubahan parameter sendi; `poseGerak()` mengevaluasi aksi berulang berdasarkan waktu dan `isiPose()` menggabungkan hasilnya dengan pose dasar.
- `boneka()` menyusun geometri tubuh dan meneruskan hasil pose ke `rangka()`; geometri dan evaluasi pose berada di renderer JavaScript, bukan pada adapter Python.
- `KAIT` dan `kaitDunia()` mengubah titik duduk, pijakan, serta pegangan relatif terhadap benda menjadi koordinat dunia. Ini adalah sistem kait interaksi benda, bukan pivot anatomi.
- `gerak.py` memvalidasi nama aksi dan menormalkan jadwal waktu. `integrasi.py` menerjemahkan atribut tampilan/gerak ke kontrak renderer tanpa menghitung geometri. `kemampuan_tokoh.py` membaca kemampuan yang benar-benar ada pada renderer, sedangkan `adapter_visual_tokoh.py` menerjemahkan arahan visual eksplisit menjadi data renderer.

### Keputusan adopsi

| Kelompok | Kemampuan | Keputusan Video2d |
|---|---|---|
| Adopsi konsep langsung | IK dua ruas berbasis hukum cosinus dan penjepitan jangkauan | Diimplementasikan pada `characters/kinematics.py`; solver mengembalikan siku/lutut, target efektif, sudut, dan status jangkauan |
| Adaptasi | Pemilihan sisi tekukan `atas` pada ik2 | Diganti dengan `bend_direction` atau `pole` agar dapat dipakai simetris pada tangan dan kaki |
| Adaptasi | Rantai sendi dari `rangka()` | Diterapkan pada hierarki node eksplisit Video2d; simpul siku/lutut tetap menjadi node transformasi tanpa aset |
| Adaptasi | Titik koordinat dunia | `resolve_body_anchors()` memetakan anchor lokal node ke nama kontrak tubuh dan mengevaluasinya melalui matriks rig |
| Adopsi prinsip | Pemisahan gerak, tampilan, dan geometri | IK menjadi modul karakter backend-agnostik; renderer tetap hanya menggambar transformasi rig |
| Ditunda | Jadwal gerak, `poseGerak()`, dan katalog aksi penuh | Menunggu Motion System dan kontrak waktu resmi |
| Ditunda | Deteksi kemampuan renderer dan adapter arahan visual | Belum ada kebutuhan katalog arahan/kemampuan pada fondasi rig ini |
| Tidak diadopsi | `KAIT` benda, ekspresi wajah, kostum, dan pengarah cerita | Di luar lingkup Tugas 1; titik kait tubuh tidak mengikat benda |

### Kontrak IK dan titik kait

- `solve_two_bone(root, target, upper_length, lower_length)` memakai koordinat 2D piksel dan sudut radian. `bend_direction` menentukan sisi tekukan; `pole` dapat menentukan sisi tekukan melalui cross product.
- Sasaran yang tidak terjangkau diproyeksikan ke batas jangkauan, tidak menghasilkan NaN, dan ditandai `reachable=False`.
- `pose_delta_for_limb()` mengubah sudut dunia menjadi delta rotasi lokal untuk dua node pada satu rantai, termasuk bila terdapat simpul pivot siku/lutut di antara geometri ruas.
- `resolve_body_anchors()` memerlukan lima nama baku: `hand_left`, `hand_right`, `foot_left`, `foot_right`, dan `body_center`. Setiap nama menunjuk anchor lokal pada node; satu referensi (node_id, anchor) tidak boleh dipakai ulang oleh nama lain. Hasilnya adalah koordinat dunia setelah seluruh transformasi rig.
- Pivot sendi tetap merupakan pusat transformasi node. Anchor tubuh merupakan titik referensi interaksi anatomi; keduanya tidak saling menggantikan.

### Bukti

Workflow CI menjalankan `scripts/render_character_rig_diagnostics.py` untuk lembar rangka, pivot, titik kait, dan target IK, serta `scripts/render_character_flexibility_diagnostics.py` untuk perbandingan stickman/humanoid, enam kategori pose humanoid, tangan, occlusion, dan pose stickman. Keduanya merender frame karakter melalui `render_scene()` (backend Skia); Pillow hanya menyusun panel dan label. Pemeriksaan forward kinematics memastikan anchor tangan dan kaki mencapai target sebelum artefak disimpan.

Lembar ini adalah fixture teknis fondasi rig, bukan karakter produksi final. Pemeriksaan visual tetap wajib dilakukan pada artefak CI sebelum tugas dinyatakan diterima.

## Fleksibilitas rupa dan bukti lintas karakter

CharacterRig tidak mengunci karakter pada anatomi humanoid. Definisi karakter memasok geometri, aset visual, proporsi, dan pemetaan node; sistem rig hanya mengevaluasi hierarki, pivot, transformasi, pose, dan IK. Fixture stickman dan humanoid harus memakai kontrak yang sama tanpa solver atau renderer khusus per rupa.

`render_order` adalah urutan komposisi global dan diprioritaskan bila hadir; `draw_order` tetap diterima sebagai nama lama untuk menjaga kompatibilitas. Urutan seri memakai urutan deklarasi node, bukan kedalaman traversal hierarki. Kedalaman parent-child hanya menentukan transformasi.

Lima titik kait tubuh baku adalah `hand_left`, `hand_right`, `foot_left`, `foot_right`, dan `body_center`. Titik ini merujuk anchor anatomi yang mengikuti transformasi dunia. Pivot tetap pusat rotasi, anchor tetap titik sambungan geometri, dan titik kait benda bukan bagian dari Character System.

Solver IK dua ruas dipakai bersama oleh semua bentuk karakter; panjang ruas dan posisi anchor menjadi parameter fixture. Motion System tetap bertanggung jawab atas interpolasi gerak dan timeline, bukan Character System.

Bukti fleksibilitas tambahan dibuat oleh `scripts/render_character_flexibility_diagnostics.py`. Skrip ini menggunakan `render_scene` sehingga seluruh frame karakter dirasterisasi oleh backend Skia. Pillow hanya menyusun panel, crop detail, dan label. Artefak yang diwajibkan:
- `character-flexibility-comparison.png` — stickman dan humanoid;
- `character-humanoid-six-poses.png` — enam kategori pose;
- `character-rig-anchors-ik.png` — rangka, pivot, anchor, dan target IK;
- `character-hands-fist-point.png` — siluet mengepal dan menunjuk;
- `character-occlusion-proof.png` — lengan menyilang dan tangan dekat wajah;
- `character-stickman-poses.png` — gerak pada geometri minimal.

Status kelulusan tetap menunggu CI pada commit terbaru dan inspeksi visual seluruh artefak. Keberhasilan menjalankan skrip atau CI hijau saja belum membuktikan kualitas pose, tangan, dan occlusion.


## Universal Anchor Foundation

Kontrak lintas aset berada pada modul `video2d.titik_kait`. `AnchorDefinition` menyimpan ID lokal aset, posisi lokal, orientasi opsional, tag semantik, kategori kompatibilitas, radius area kontak, kapasitas koneksi, dan metadata. `AnchorAsset` menggabungkan kumpulan anchor dengan matriks dunia instance. Kontrak ini tidak memuat `asset_type` dan tidak memiliki cabang untuk kursi, pedang, cangkir, atau jenis lingkungan tertentu.

Karakter menggunakan adapter `anchor_asset_from_rig`: matriks dunia node hasil CharacterRig digabungkan dengan matriks instance Scene. Benda dan lingkungan menyediakan `AnchorAsset` yang sama dengan anchor lokal dan matriks instance masing-masing. Semua posisi dihitung dari data eksplisit, tidak ditaksir dari bounding box transparan atau piksel renderer.

`resolve_anchor` mentransformasikan posisi dan orientasi ke ruang dunia. `anchors_compatible` memeriksa irisan kategori kompatibilitas dan tag yang diwajibkan. `AnchorInteraction` menyimpan satu atau banyak `AnchorLink`; setiap link dapat membawa constraint posisi/orientasi dan toleransi. Kapasitas per anchor diperiksa saat validasi interaksi. Radius merupakan metadata area kontak. Constraint dapat memilih `use_contact_radius` untuk memperluas toleransi kontak sebesar jumlah radius kedua anchor; collision detection umum tetap di luar lingkup.

`align_anchor_assets` menyediakan penyelarasan geometris dasar untuk satu pasangan anchor: orientasi target diselaraskan lebih dahulu bila diminta, kemudian posisi anchor target dipindahkan ke anchor sumber. Validasi interaksi multi-pasangan memeriksa setiap pasangan dan kapasitas, tetapi belum menyelesaikan sistem constraint global yang saling bertentangan. Penyelesaian multi-body, retensi koneksi selama gerak, collision, dan penjadwalan tetap pekerjaan Interaction/Motion System.

Pivot tetap pusat transformasi node; anchor tetap referensi koneksi; constraint tetap aturan hubungan. Tidak ada perubahan pada tanggung jawab CharacterRig atau backend Skia. Renderer hanya menerima transformasi yang telah dievaluasi dan tidak menentukan kompatibilitas.

### Kompatibilitas API lama

`KUNCI_TITIK_KAIT` dan `resolve_body_anchors` dipertahankan sebagai adapter legacy untuk lima alias `hand_left`, `hand_right`, `foot_left`, `foot_right`, dan `body_center`. Adapter tersebut hanya memetakan titik anatomi lama. Kontrak universal menerima ID anchor bebas dan tidak mensyaratkan lima alias tersebut pada benda, lingkungan, atau karakter baru.


## Kontrak Universal Anchor dan integrasi lintas aset

Universal Anchor berada di `video2d.titik_kait` dan memakai kontrak yang sama untuk karakter, properti, benda, lingkungan, serta komponen aset. ID anchor bebas dan ditentukan oleh metadata aset; tidak ada daftar nama anchor universal atau cabang logika berdasarkan jenis/nama benda.

Satu `AnchorDefinition` menyimpan ID, posisi lokal X/Y, orientasi opsional, semantic tags, kategori kompatibilitas, radius kontak opsional, kapasitas koneksi opsional, dan metadata tambahan. Anchor tetap berada dalam koordinat lokal sampai `resolve_anchor()` menghitung posisi/orientasi dunia menggunakan matriks instance.

Jalur sidecar adalah:
`<aset>.anchors.json` → `AssetRegistry` / `AssetRecord` → `SceneInstance` → `anchor_asset_for_instance()` → `AnchorAsset` → `ResolvedAnchor`.
Definisi aset tetap dapat digunakan oleh beberapa SceneInstance; setiap instance memperoleh ID dan matriks dunia independen. Karakter juga dapat memakai `anchor_asset_from_rig()` untuk mengadaptasi anchor node CharacterRig ke kontrak universal.

Pivot, anchor, dan constraint merupakan konsep berbeda:
- Pivot adalah pusat transformasi lokal.
- Anchor adalah referensi posisi/orientasi untuk koneksi atau kontak.
- Constraint adalah aturan hubungan antar-anchor, misalnya kunci posisi/orientasi, toleransi, dan pemakaian radius kontak.

Adapter `resolve_body_anchors()` mempertahankan lima alias tubuh lama (`hand_left`, `hand_right`, `foot_left`, `foot_right`, `body_center`) untuk kompatibilitas. Adapter ini bukan batas sistem Universal Anchor dan tidak membatasi anchor tambahan pada karakter, benda, atau lingkungan.

`validate_interaction()` memvalidasi referensi, kompatibilitas kategori/tag, kapasitas, dan constraint setiap pasangan pada interaksi yang dapat berisi banyak link. Fungsi ini tidak menyelesaikan semua constraint secara simultan. `align_anchor_assets()` hanya menyelaraskan satu pasangan anchor. Solver global multi-anchor, penyelesaian konflik, collision umum, dan pemeliharaan koneksi sepanjang waktu tetap berada pada Interaction/Motion System.

Fixture diagnostik universal harus memuat sidecar melalui AssetRegistry dan SceneInstance. Pembuatan AnchorAsset langsung dalam skrip bukan bukti integrasi aset. Render karakter dilakukan oleh Skia; Pillow hanya boleh menyusun lembar diagnostik.


## Revisi kontrak Universal Anchor — 2026-11-28

- ID anchor karakter bersifat bebas dan ditentukan oleh metadata geometri node. Nama `hand_left`, `hand_right`, `foot_left`, `foot_right`, dan `body_center` tetap dapat dipakai sebagai alias kompatibilitas, tetapi bukan daftar wajib maupun daftar tertutup.
- `resolve_body_anchors()` menerima pemetaan anchor tambahan tanpa mewajibkan lima alias lama.
- Implementasi utama adapter `anchor_asset_from_rig()` berada di `video2d.titik_kait`; fungsi pada `video2d.characters.anchors` hanya menjadi wrapper API kompatibilitas.
- Perubahan ini tidak mengubah format JSON publik karakter/proyek.
- Batas validasi kontak saat ini: `validate_interaction()` memeriksa referensi, kategori kompatibilitas, tag, kapasitas koneksi, jarak antar-anchor, radius kontak opsional, dan orientasi. Fungsi ini belum melakukan collision detection umum, pemeriksaan poligon permukaan, normal permukaan, atau penetrasi mesh.


### Konvensi koordinat aset, origin, dan pivot

Koordinat lokal citra memakai sistem piksel dengan titik `(0, 0)` di sudut kiri-atas. Koordinat anchor dan geometri renderer mengacu pada sistem lokal citra yang sama. `geometry.pivot` adalah titik lokal yang dipetakan ke posisi `SceneInstance.transform.x/y`; rotasi dan skala diterapkan mengitari pivot tersebut. `geometry.origin` dipertahankan sebagai metadata titik referensi lokal dan tidak menjadi translasi tambahan. Karena origin tidak menggeser citra, origin juga tidak boleh dikurangkan dari koordinat anchor. Adapter anchor dan renderer memakai fungsi matriks instance yang sama agar tidak terjadi perbedaan transformasi.


---

## Status audit Tahap 4 — 2026-11-29

Audit ulang menetapkan bahwa bukti visual dari skrip fixture yang menggambar SVG karakter, stickman, kursi, meja, cangkir, pedang, atau lantai melalui kode Python **tidak memenuhi aturan aset** dan tidak boleh dipakai sebagai bukti kelulusan. Skrip diagnostik sintetis tersebut telah dikeluarkan dari workflow dan branch perbaikan. Riwayat keputusan sebelumnya dipertahankan, tetapi klaim bukti visualnya tidak dianggap valid untuk gerbang Tahap 4.

Saat ini repository belum menyediakan aset sumber visual karakter, properti, dan lingkungan beserta sidecar anchor yang disiapkan sebagai berkas independen. Karena itu CI tidak boleh membuat atau mengklaim artefak visual pengganti. Bukti visual lintas aset berstatus **TERTUNDA — SUMBER ASET BELUM TERSEDIA**.

### Konvensi pivot yang mengikat

- `x/y`: posisi pivot lokal node di koordinat parent.
- `pivot_x/pivot_y`: posisi pivot dalam koordinat lokal node.
- Matriks lokal: `T(x,y) · R(θ) · S(sx,sy) · T(-pivot_x,-pivot_y)`.
- Titik pivot lokal harus selalu dipetakan tepat ke `(x,y)`.
- Transformasi parent-child dikomposisikan sebagai `M_parent · M_local`.
- Pose hanya menyimpan delta dan tidak memutasi definisi dasar.

### Gerbang yang masih terbuka

1. Menyediakan aset sumber terpisah untuk karakter, properti, dan lingkungan beserta sidecar aktual.
2. Menguji semua jalur sidecar → AssetRegistry → SceneInstance → AnchorAsset → ResolvedAnchor.
3. Membuktikan kontak menggunakan dua atau lebih instance independen yang masing-masing memuat metadata sendiri; tidak menghitung posisi properti dari anchor karakter.
4. Memeriksa transformasi orientasi anchor, kapasitas, kategori/tag, radius kontak, serta penggunaan ulang instance.
5. Merender bukti hanya melalui `render_scene()` dan memeriksa artefak aktual.
6. Menjalankan seluruh CI pada head terbaru dan memeriksa artefak, bukan hanya status workflow.

Catatan status: pernyataan BELUM SELESAI pada bagian audit visual merujuk pada validasi aset produksi dan bukti visual sumber independen. Itu bukan penghalang baseline teknis Character System yang didefinisikan pada keputusan gerbang baseline di bagian akhir dokumen. Tidak ada klaim kualitas seni yang diturunkan dari tes numerik atau CI hijau.


### Audit lanjutan IK dan geometri rig — 2026-11-29

Audit jalur produksi menemukan dua masalah yang diperbaiki pada cabang lanjutan:

- Solver IK dua ruas sebelumnya menghitung arah tekukan dari cross product antara garis root-target dan pole. Ketika target tepat berimpit dengan root, garis tersebut tidak memiliki arah; implementasi lama mengganti vektor target dengan vektor pole lalu menghitung cross product terhadap vektor yang sama, sehingga hasil selalu memilih sisi tekukan yang sama. Kasus degenerat kini memilih arah target bantu tegak lurus pole dan sisi tekukan yang mengarah ke pole. Jika pole juga berimpit dengan root, solver memakai bend_direction.
- Renderer rig sebelumnya langsung menggambar citra bagian tanpa memastikan geometry.width/height node sama dengan ukuran citra hasil dekode. Kini node visual wajib memiliki bounds eksplisit, bounds dibandingkan dengan metadata sidecar bila ada, dan ukuran citra aktual diperiksa sebelum gambar dikomposisikan.

Tes regresi baru meliputi target IK berimpit root dengan beberapa arah pole, pole berimpit root, pole non-finite, node visual tanpa bounds, serta kecocokan/ketidakcocokan dimensi citra. Perubahan ini belum menjadi bukti visual dan tetap menunggu CI cabang terbaru.


Audit tambahan pada definisi node menemukan coercion boolean yang sama seperti metadata sidecar: string `false` dapat menjadi izin pivot eksternal karena dibungkus bool(). Parser CharacterNode kini menolak allow_external_pivot selain boolean JSON dan menolak external_pivot_reason selain teks. Tes regresi ditambahkan agar izin tidak dapat aktif akibat coercion tipe.


### Batas transformasi untuk IK dua ruas

Adapter pose_delta_for_limb mengubah sudut solusi dunia menjadi delta rotasi lokal. Konversi sudut ini hanya valid bila parent node ruas terkait memiliki transformasi rotasi dan skala seragam tanpa shear. Skala non-uniform atau shear mengubah arah sumbu lokal secara non-linear terhadap sudut; adapter kini menolaknya secara eksplisit daripada menghasilkan pose yang tampak valid tetapi meleset dari target. Panjang ruas yang diberikan ke solve_two_bone harus dinyatakan dalam satuan ruang tempat solusi dihitung.


## Keputusan gerbang baseline teknis Character System — 2026-11-29

Bagian ini menggantikan gerbang lama yang mensyaratkan aset produksi eksternal untuk menyatakan fondasi perangkat lunak Character System stabil.

### Ruang lingkup baseline yang harus lulus

Baseline ini menguji kemampuan mesin, bukan kualitas ilustrasi atau kelengkapan pustaka aset.

- Definisi karakter, validasi node, root, parent, siklus, konektivitas, dan nilai numerik.
- Transformasi lokal/dunia, komposisi parent-child, pivot, skala, dan urutan gambar deterministik.
- Evaluasi pose tanpa mutasi definisi karakter.
- Rig yang sama menangani bentuk/proporsi berbeda melalui definisi geometri berbeda, tanpa cabang solver khusus per karakter.
- Anchor node dan adapter Universal Anchor menghasilkan koordinat dunia dari matriks node/instance yang sama dengan jalur renderer.
- IK dua ruas menangani target terjangkau/tidak terjangkau, target berimpit root, pole degenerat/non-finite, arah tekukan, serta batas transformasi parent. Kondisi yang tidak didukung harus ditolak eksplisit.
- Renderer Skia mengonsumsi transformasi hasil evaluasi dan memvalidasi bounds/dimensi sumber; renderer tidak mengambil alih logika rig atau IK.
- Unit test, integrasi, dan benchmark lulus pada commit head terakhir. Pengujian tidak boleh dilemahkan untuk memperoleh status hijau.

### Yang sengaja ditunda dan bukan penghalang baseline

- Pengadaan atau pembuatan aset karakter produksi.
- Audit kualitas anatomi, ekspresi, tekstur, dan gaya ilustrasi.
- Pembuktian kontak visual lintas karakter-properti-lingkungan memakai sidecar produksi.
- Pemeriksaan visual kesesuaian setiap aset sumber eksternal.

Hal-hal tersebut menjadi tahap validasi aset setelah baseline engine tersedia. Fixture geometris dan data uji boleh dipakai untuk pengujian matematis/kontrak, tetapi tidak boleh diklaim sebagai aset produksi atau bukti kualitas seni.

### Batas klaim

Jika seluruh tes dan benchmark pada head terakhir lulus serta rantai PR digabung berurutan, status yang boleh dinyatakan adalah **BASELINE TEKNIS CHARACTER SYSTEM STABIL**. Status tersebut tidak berarti aset produksi, Universal Anchor lintas aset nyata, Motion System, kamera, timeline, atau ekspor video telah selesai.

### Gerbang merge

1. Seluruh PR fondasi #1–#10 diperiksa dan digabung berurutan; PR #2 harus diselaraskan setelah PR #1 masuk main.
2. Setiap head akhir harus memiliki CI sukses untuk tes dan benchmark yang berlaku pada tahapnya.
3. Tidak ada konflik, review thread terbuka, atau perubahan yang belum diuji.
4. Setelah PR #10 masuk, jalankan CI pada main dan catat SHA baseline. Pekerjaan berikutnya harus bercabang dari SHA tersebut.


## Status penutupan baseline teknis — 2026-11-29

<badge>STABIL</badge> Baseline teknis Character System selesai. PR #1–#10 telah digabung ke main secara berurutan. CI main pasca-merge pada commit `4f218d9a3329cd9de4d25dd3d4a34915d580af0f` lulus pada run `46200016284`, dengan job test dan benchmark sukses.

Cakupan baseline: kontrak dan validasi, Scene/Asset Registry, renderer Skia, model rig, transformasi dan pivot, adapter anchor multi-node/Universal Anchor, validasi bounds dan dimensi citra, IK dua ruas, serta batas transformasi yang didukung.

Validasi aset karakter/properti/lingkungan produksi, audit kualitas seni, dan kontak visual lintas aset nyata tetap ditunda. Motion System, kamera, timeline, audio, dan ekspor video belum termasuk baseline ini.
