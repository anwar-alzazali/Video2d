# Kontrak JSON Video2d

## 1. Status

Kontrak proyek versi `1.0.0`, `1.1.0`, dan `1.2.0` tersedia sebagai JSON Schema Draft 2020-12 di `src/video2d/schema/project.schema.json`. Skema ini adalah sumber kebenaran untuk struktur data ketiga versi. Dokumen ini menjelaskan aturan semantik dan batas dukungan.

Versi `1.0.0` tetap dipertahankan tanpa properti gerakan. Versi `1.1.0` menambahkan `motions` pada setiap adegan. Versi `1.2.0` mempertahankan `motions` dan mengizinkan properti tingkat atas `audio` yang opsional. Proyek yang memakai gerakan wajib menyatakan versi minimal `1.1.0`; proyek yang memakai audio wajib menyatakan versi `1.2.0`; tidak ada migrasi diam-diam.

## 2. Prinsip

- JSON adalah format pertukaran antara pengarah dan engine.
- Engine tidak membutuhkan LLM untuk membaca atau menjalankan spesifikasi.
- Properti yang tidak dikenal ditolak.
- ID aset, adegan, dan instance harus unik pada ruang lingkupnya.
- Referensi aset harus menunjuk ke ID yang terdaftar.
- Perubahan yang tidak kompatibel memerlukan versi kontrak baru.
- Skema yang berada dalam paket Python menjadi sumber kebenaran tunggal; jangan membuat salinan skema yang dapat berbeda.

## 3. Struktur tingkat atas

Dokumen berisi:
- `version`: `1.0.0`, `1.1.0`, atau `1.2.0`;
- `project`: ukuran kanvas, frame rate, dan warna latar opsional;
- `assets`: daftar definisi aset;
- `scenes`: daftar adegan yang dieksekusi berurutan sesuai urutan array.

Versi `1.0.0` belum memiliki properti `timeline`, `audio`, atau gerakan. Versi `1.1.0` menambahkan `motions` pada objek adegan. Versi `1.2.0` mempertahankan `motions` dan menambahkan properti `audio` opsional; timeline global eksplisit tetap belum menjadi properti JSON.

## 4. Waktu dan frame

- `fps` adalah bilangan bulat yang diizinkan: 24, 25, 30, 48, 50, atau 60.
- Durasi adegan ditulis sebagai `duration_frames`, bilangan bulat positif.
- Adegan berjalan berurutan sesuai urutan dalam `scenes`.
- Rentang frame adegan bersifat setengah terbuka: `[awal, akhir)`. Frame awal termasuk, frame akhir tidak termasuk.
- Total frame proyek adalah jumlah `duration_frames` seluruh adegan.
- Durasi detik dapat dihitung sebagai total frame dibagi FPS; angka detik bukan sumber kebenaran timeline pada kontrak versi ini.

## 5. Koordinat dan transformasi

- Satuan posisi adalah piksel kanvas.
- Titik asal layar berada di kiri atas.
- Sumbu X bertambah ke kanan dan Y bertambah ke bawah.
- `x` dan `y` menentukan posisi anchor instance.
- `scale_x` dan `scale_y` harus lebih besar dari nol.
- `rotation_deg` menggunakan derajat.
- `opacity` berada pada rentang 0 sampai 1.
- `anchor_x` dan `anchor_y` menggunakan koordinat ternormalisasi 0 sampai 1.

Properti transformasi yang tidak ditulis memiliki nilai efektif: posisi 0, skala 1, rotasi 0, opacity 1, dan anchor 0.5 pada kedua sumbu. Implementasi normalisasi nilai efektif menjadi tanggung jawab model adegan, bukan validator JSON. Nilai `default` dalam JSON Schema merupakan metadata dan tidak otomatis mengubah data masukan.

## 6. Jenis aset Hybrid 2D

- `vector`: sumber grafis vektor.
- `raster`: sumber gambar bitmap.
- `rig`: berkas deskripsi karakter atau objek berbagian.

Setiap aset memiliki `id`, `type`, dan `source`. Sumber harus berupa path relatif lokal terhadap root proyek. URL, path absolut, backslash, awalan drive, dan segmen traversal `..` ditolak.

Format file spesifik, struktur internal rig, dan aturan keamanan pembukaan SVG akan ditetapkan oleh Asset System pada tahap berikutnya. Komposisi beberapa aset dilakukan pada tingkat adegan; `composite` bukan jenis aset pada kontrak awal.

## 7. Instance adegan

Setiap instance memiliki `id`, `asset`, `layer`, dan `transform` opsional. Angka layer yang lebih kecil digambar lebih dahulu; angka lebih besar berada di atasnya. Tie-break untuk dua instance dengan layer sama harus stabil dan akan ditetapkan oleh renderer.

## 8. Contoh valid

```json
{
  "version": "1.0.0",
  "project": {
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "background": "#20242B"
  },
  "assets": [
    {"id": "latar_utama", "type": "raster", "source": "assets/backgrounds/latar.webp"},
    {"id": "tokoh_utama", "type": "rig", "source": "assets/characters/tokoh/rig.json"}
  ],
  "scenes": [
    {
      "id": "adegan_001",
      "duration_frames": 150,
      "instances": [
        {"id": "latar_instance", "asset": "latar_utama", "layer": 0},
        {
          "id": "tokoh_instance",
          "asset": "tokoh_utama",
          "layer": 10,
          "transform": {
            "x": 540,
            "y": 1200,
            "scale_x": 1,
            "scale_y": 1,
            "rotation_deg": 0,
            "opacity": 1,
            "anchor_x": 0.5,
            "anchor_y": 0.5
          }
        }
      ]
    }
  ]
}
```

## 9. Validasi tambahan

JSON Schema memeriksa bentuk dan rentang nilai. Validator Python juga memeriksa ID duplikat, referensi aset yang hilang, dan path sumber aset yang tidak aman.

Validator JSON tidak membuka file aset. Setelah spesifikasi lolos validasi, AssetRegistry memeriksa keberadaan file dan memastikan path hasil resolusi tetap berada di dalam root proyek. Pemeriksaan isi SVG, dimensi raster, metadata warna, dan struktur rig belum termasuk kemampuan registry tahap ini.

## 10. Gerakan pada kontrak 1.1.0

Setiap adegan versi `1.1.0` dapat memiliki `motions`, yaitu daftar objek dengan `id`, `duration_frames`, dan `tracks`. Track menentukan `target_instance`, `target_node` opsional, `property`, `priority`, `blend`, dan daftar `keyframes`. Properti yang didukung adalah `x`, `y`, `rotation_deg`, `scale_x`, `scale_y`, dan `opacity`. Interpolasi: `step`, `linear`, `ease_in`, `ease_out`, dan `ease_in_out`. `replace` menetapkan nilai sesuai prioritas; `add` hanya tersedia untuk posisi dan rotasi, lalu menambahkan offset setelah nilai replace pada prioritas yang sama. Skala dan opacity hanya mendukung replace. Konflik `replace` pada target/properti/prioritas sama ditolak.

Waktu keyframe adalah indeks frame integer lokal adegan. Nilai sebelum keyframe pertama dan setelah keyframe terakhir ditahan pada nilai batas. Track instance mengubah transformasi Scene; track node rig adalah delta transformasi lokal yang dikomposisikan dengan pose dasar. Gerakan node hanya didukung pada instance rig.

## 10.1 Audio pada kontrak 1.2.0

Properti tingkat atas `audio` opsional dan hanya diterima pada versi proyek `1.2.0`. Bentuknya:

- `audio.sources`: array minimal satu sumber bila objek `audio` dicantumkan.
- Setiap sumber memuat `id`, `path`, `source_in_seconds`, `source_out_seconds`, dan `start_frame`; `gain` opsional (default 1.0), `markers` opsional.
- `path` adalah path relatif lokal terhadap root proyek, tidak boleh URL, absolut, atau traversal.
- Rentang sumber setengah terbuka `[source_in_seconds, source_out_seconds)`; akhir harus lebih besar dari awal.
- `start_frame` adalah frame absolut Timeline. Gain adalah pengali linear non-negatif.
- Marker memuat `id`, `source_time_seconds`, `kind`, dan `label` opsional. ID marker unik dalam sumber.

Validator memeriksa bentuk, versi, ID, rentang, dan keamanan path. Audio System memeriksa keberadaan/isi berkas, metadata stream, batas durasi sumber, dan kemampuan dekode. Detail pemetaan sampel, mixing, serta encoding berada di [TAHAP_10_AUDIO.md](TAHAP_10_AUDIO.md).

## 11. Hal yang ditunda

- timeline global multiadegan dan sinkronisasi audio;
- kamera dan koordinat tampilan;
- transisi adegan;
- ekstensi aset serta kebijakan sanitasi SVG.

Hal-hal tersebut tidak boleh disisipkan sebagai properti bebas sebelum kontraknya dirancang dan diuji.

## 12. Kepemilikan dan adapter Universal Anchor

Keputusan audit B: **pembungkus sah, didokumentasikan**. Implementasi kontrak anchor universal hanya dimiliki oleh `video2d.titik_kait`. Modul `video2d.characters.anchors` bukan pemilik implementasi kedua; modul itu adalah batas kompatibilitas untuk API karakter lama.

Aturan pemakaian:
- `AnchorDefinition`, `AnchorAsset`, `ResolvedAnchor`, `resolve_anchor`, validasi interaksi, penyelarasan, serta konversi rig ke anchor universal dimiliki `video2d.titik_kait`.
- `characters.anchors.anchor_asset_from_rig` adalah pembungkus nama lama yang meneruskan argumen ke `titik_kait.anchor_asset_from_rig`. Jangan menambah logika konversi di pembungkus ini.
- `resolve_body_anchors` dan `anchor_assets_for_scene_instance` adalah adapter karakter: yang pertama mempertahankan bentuk hasil koordinat bernama untuk pemanggil lama; yang kedua memasukkan transformasi instance Scene. Keduanya menggunakan hasil evaluasi anchor dari pemilik universal.
- `transform_point` dipertahankan sebagai utilitas kompatibilitas titik affine 2D. Ia bukan resolver anchor dan tidak boleh berkembang menjadi implementasi kedua kontrak anchor.
- `AnchorError` adalah kesalahan batas API adapter karakter (mapping/argumen legacy). `UniversalAnchorError` adalah kesalahan definisi, transformasi, dan relasi pada kontrak universal. Adapter yang menerjemahkan kegagalan inti ke API legacy harus mempertahankan penyebab melalui exception chaining; API universal tetap mengeluarkan `UniversalAnchorError`.
- `KUNCI_TITIK_KAIT` hanya alias konvensional untuk kompatibilitas, bukan daftar anchor yang diizinkan.

Dengan demikian, dua kelas error memiliki cakupan berbeda dan bukan duplikasi semantik. Pemanggil baru sebaiknya menggunakan API universal; API adapter karakter dipertahankan untuk kompatibilitas.

## 13. Kontrak Python publik Rig, Anchor, dan IK

Bagian ini mendokumentasikan API Python yang tersedia untuk membangun dan mengevaluasi rig karakter, menghubungkan titik kontak, serta menghitung solusi inverse kinematics. Bagian ini **bukan perluasan JSON Schema proyek versi 1.0.0**. Format rig eksternal sebagai jenis aset `rig` tetap ditunda sebagaimana bagian 6 dan 10; `CharacterDefinition.from_dict` adalah parser model Python yang digunakan langsung oleh implementasi saat ini, bukan janji bahwa berkas rig sudah menjadi bagian skema proyek.

### 13.1 Model dan evaluasi rig

API publik dari `video2d.characters`:

- `CharacterDefinition(id, root_node, nodes, poses=(), connections=())`: definisi rig. `from_dict(mapping)` membaca `id`, `root_node`, `nodes`, `poses`, `connections`; `character_format_version` yang diterima adalah `1.0.0` (default bila tidak dicantumkan).
- `CharacterNode`: `id`, `parent_id`, `asset_id`, `draw_order`, posisi lokal `x/y`, `pivot_x/pivot_y`, `rotation_deg`, `scale_x/scale_y`, bounds geometri, anchor lokal, dan metadata izin pivot eksternal. Parser dictionary memakai nama kunci `parent`, `asset`, `render_order` (fallback `draw_order`), `pivot`, dan `geometry.width/height/anchors`.
- `CharacterPose(id, transforms)` menyimpan delta per node; `PoseTransform` memuat `x`, `y`, `rotation_deg`, `scale_x`, `scale_y`. Delta posisi/rotasi ditambahkan ke transformasi dasar, sedangkan skala delta dikalikan dengan skala dasar.
- `CharacterRig(definition)` memvalidasi definisi. `evaluate(pose_id=None) -> tuple[EvaluatedNode, ...]` menghasilkan matriks dunia tiap node. ID pose yang tidak dikenal ditolak. Hasil memuat `id`, `parent_id`, `asset_id`, `draw_order`, `depth`, dan `world_matrix`.
- `validate_assets(registry)` memeriksa tipe aset visual dan kecocokan bounds dengan sidecar; `validate_asset_dimensions(node, image_width, image_height)` memeriksa ukuran citra hasil dekode.

Root wajib ada dan tidak memiliki parent; setiap node lain harus terhubung ke root. ID node dan pose harus unik. Transformasi harus finite, skala positif, bounds harus berpasangan dan positif, anchor geometri harus berada dalam bounds, dan pivot di luar bounds memerlukan `allow_external_pivot=true` beserta `external_pivot_reason` yang tidak kosong. Sambungan `connections` harus menunjuk anchor yang ada pada parent dan child langsung. Pose hanya boleh merujuk node yang ada dan memakai delta finite dengan skala positif. Pelanggaran model rig menghasilkan `CharacterError`.

Matriks affine memakai tuple `(a, b, c, d, tx, ty)`, dengan pemetaan titik `x' = a*x + c*y + tx`, `y' = b*x + d*y + ty`. Transformasi lokal memetakan pivot node ke posisi `x/y` dalam ruang parent. Evaluasi mengomposisikan matriks parent dengan matriks lokal; rotasi node dan pose dinyatakan dalam derajat. Urutan hasil evaluasi ditentukan oleh kedalaman, `draw_order`, lalu urutan deklarasi.

### 13.2 Universal Anchor

Pemilik tunggal API inti adalah `video2d.titik_kait`; nama-nama berikut juga diekspor melalui `video2d.characters`:

- `AnchorDefinition`: `id`, koordinat lokal `x/y`, `orientation_deg` opsional, `tags`, `compatibility`, `radius`, `max_connections` opsional, dan `metadata`. `from_dict` menerima koordinat langsung atau di dalam `position`, serta kunci `orientation` atau `orientation_deg`.
- `AnchorAsset(id, anchors, world_matrix=IDENTITAS_AFFINE)`: kumpulan anchor sebuah aset/komponen. ID anchor harus unik; matriks harus enam nilai finite dan tidak singular.
- `ResolvedAnchor`: hasil `resolve_anchor(asset, anchor_id)`, berisi identitas aset/anchor, posisi dunia, orientasi dunia opsional, tags, compatibility, radius, kapasitas, dan metadata. Radius dunia dikalikan faktor skala maksimum matriks agar area kontak tetap terwakili secara konservatif.
- `anchors_compatible(first, second, required_tags=())`: benar bila kategori `compatibility` beririsan dan semua tag wajib terdapat pada kedua anchor.
- `AnchorConstraint`: `lock_position=True`, `lock_orientation=False`, `position_tolerance=0.01`, `orientation_tolerance_deg=1.0`, `use_contact_radius=False`. Toleransi harus finite dan non-negatif.
- `AnchorLink`: referensi aset dan anchor sumber/target, constraint, serta `required_tags`. `AnchorInteraction(id, links)` harus memiliki ID dan minimal satu link; referensi tidak boleh kosong dan pasangan link tidak boleh duplikat.
- `validate_interaction(interaction, assets)` memvalidasi keberadaan aset/anchor, kompatibilitas, kapasitas koneksi, dan constraint. Hasilnya tuple pasangan `ResolvedAnchor`. Constraint posisi membandingkan jarak dengan toleransi; bila `use_contact_radius` aktif, radius kedua anchor ditambahkan. Constraint orientasi memerlukan orientasi pada keduanya.
- `align_anchor_assets(source_asset, source_anchor_id, target_asset, target_anchor_id, constraint=AnchorConstraint())` mengembalikan salinan AnchorAsset target dengan matriks dunia yang diselaraskan. Fungsi ini hanya menghitung transformasi; bukan menjalankan simulasi atau menjadwalkan gerakan.
- `anchor_asset_from_rig(rig, asset_id, node_id, *, pose_id=None, instance_matrix=IDENTITAS_AFFINE, metadata=None)` menghasilkan AnchorAsset untuk satu node.
- `anchor_assets_from_rig(rig, asset_id, *, pose_id=None, instance_matrix=IDENTITAS_AFFINE, metadata_by_node=None)` menghasilkan mapping satu AnchorAsset per node yang memiliki anchor; kuncinya `asset_id:node_id`. Matriks instance dikomposisikan dengan matriks dunia node hasil evaluasi rig.

Definisi anchor harus memiliki ID tidak kosong, angka finite, radius non-negatif, kapasitas minimal satu bila dibatasi, serta tags/compatibility tidak kosong dan tidak duplikat. Kegagalan kontrak inti menghasilkan `UniversalAnchorError`. Adapter kompatibilitas karakter dan batas error-nya dijelaskan pada bagian 11.

### 13.3 Inverse kinematics dua ruas

API publik dari `video2d.characters`:

- `solve_two_bone(root, target, upper_length, lower_length, *, pole=None, bend_direction=1) -> TwoBoneSolution`.
- `TwoBoneSolution` memuat `root`, `joint`, `target`, `requested_target`, `upper_angle`, `lower_angle`, `reachable`, dan `distance`.
- Koordinat dan panjang ruas berada dalam satuan ruang 2D yang sama. Panjang harus finite dan positif; koordinat harus dua angka finite; `bend_direction` hanya `-1` atau `1`. `pole` opsional menentukan sisi tekukan melalui arah relatif terhadap garis root-target.
- Sudut hasil dalam radian; sumbu Y mengikuti koordinat layar (bertambah ke bawah). Solver menyisakan margin maksimum 0,5 satuan dari konfigurasi lurus/terlipat penuh. Target di luar jangkauan diproyeksikan ke batas tersebut; `requested_target` tetap menyimpan target masukan dan `reachable=False`.
- `pose_delta_for_limb(rig, upper_node_id, lower_node_id, solution, pose_parent_id=None) -> dict[str, PoseTransform]` mengubah solusi dunia menjadi delta rotasi lokal untuk dua node pada satu rantai. Node bawah boleh memiliki simpul pivot transform-only di antaranya, tetapi harus merupakan turunan node atas. Fungsi menolak rantai yang tidak ditemukan dan parent dengan skala non-uniform atau shear karena arah tersebut tidak dapat diwakili oleh delta rotasi saja.
- Input IK tidak valid atau rantai tidak didukung menghasilkan `KinematicsError`.

Batas cakupan saat ini: solver menyelesaikan satu rantai dua ruas secara geometris. API ini tidak melakukan deteksi tabrakan, simulasi dinamika, penjadwalan keyframe, interpolasi, atau otomatisasi seluruh anggota tubuh. Tidak ada kontrak publik untuk `sudut_lokal` melalui paket `video2d.characters`; fungsi tersebut hanya berada di modul implementasi kinematika.



## Aset uji regresi render — 2026-11-29

Folder `aset_uji/` adalah **aset uji, bukan aset produksi**. Berkas SVG, catatan
perancang, dan `LICENSE.txt` disalin dari arsip `aset_uji_video2d.zip`.
Lisensi yang disertakan adalah CC0 1.0 Universal. SVG dibekukan dan tidak
dimodifikasi; sidecar merupakan metadata terpisah untuk pengujian.

### Pengukuran sidecar dan pembandingan

Dimensi diukur dari atribut `width`, `height`, dan `viewBox` pada setiap
SVG sumber. Ketujuh berkas memiliki ukuran kanvas yang sama dengan catatan
perancang: badan 80x120, kepala 64x72, lengan-atas 24x70, lengan-bawah
22x70, paha 28x90, betis 44x96, dan bangku 120x70.

Titik sidecar diukur dari fitur geometri pada SVG, bukan disalin otomatis dari
tabel catatan. Ada satu selisih yang perlu dipertahankan sebagai temuan:
dasar/leher kepala pada SVG berakhir di y=70 (tepi bawah persegi panjang leher),
sedangkan catatan perancang menyebut y=64. Selisih 6 piksel melebihi ambang
2 piksel. Sidecar memakai hasil ukur SVG (32,70); SVG dan catatan tidak
diratakan atau diubah. Titik lainnya yang dipakai untuk pengujian berada
pada fitur visual yang sesuai dengan titik niat desain.

### Pemakaian

`tests/test_aset_uji_regresi.py` memuat sidecar melalui `AssetRegistry`,
membuat `SceneInstance`, memeriksa kontak panggul badan dengan permukaan
bangku dari dua instance independen, lalu memanggil `render_scene()`.
Tes merender ulang input yang sama dan membandingkan byte frame serta sampel
piksel untuk mendeteksi regresi deterministik.

Aset ini hanya fixture integrasi/regresi. Aset tidak menyatakan kelulusan
kualitas ilustrasi atau kelayakan produksi.
