# Desain Ulang Geometri dan Anchor Rig 2D

## Status keputusan

Desain ini menjadi acuan implementasi fixture visual Tahap 4. Ini adalah format internal Character System, bukan perubahan kontrak JSON proyek publik. Implementasi harus tetap kompatibel dengan proyek 1.0.0 yang sudah ada.

## 1. Prinsip koordinat

1. Semua geometri aset memakai koordinat lokal aset dengan satuan piksel.
2. SVG menggunakan `viewBox` yang ketat mengikuti batas kanvas geometri; jangan memakai kanvas 96x96 seragam untuk semua bagian.
3. Titik (0, 0) aset adalah origin lokal yang terdokumentasi. Untuk bagian anggota tubuh, origin disarankan berada pada titik sambungan proksimal.
4. Koordinat anchor dan pivot selalu dinyatakan dalam ruang lokal aset/node, bukan koordinat layar.
5. Posisi node `x/y` menyatakan posisi pivot node di ruang parent; `pivot_x/pivot_y` menyatakan posisi pivot dalam koordinat lokal node. Matriks lokal wajib berbentuk `T(x,y) · R(θ) · S(sx,sy) · T(-pivot_x,-pivot_y)`, sehingga pivot lokal selalu dipetakan tepat ke `x/y`. Rotasi dan skala diterapkan terhadap pivot.
6. Transformasi instance Scene diterapkan setelah transformasi dunia rig.
7. Renderer tidak boleh menebak anchor dari ukuran gambar atau bounding box transparan.
8. Metadata geometri wajib memuat width dan height positif, finite, serta konsisten dengan viewBox aset.
9. Semua anchor wajib memiliki nama dan koordinat eksplisit. Anchor wajib berada di dalam bounds geometri (inklusif, dengan toleransi numerik kecil untuk floating point).
10. Pivot wajib finite dan berada di dalam bounds. Pivot di luar bounds hanya boleh jika metadata menyatakan `allow_external_pivot: true` disertai alasan; ini tidak boleh menjadi cara menambal koordinat yang salah.
11. Anchor yang diwajibkan oleh tipe bagian (misalnya `masuk`/`keluar` pada segmen) tidak boleh kosong atau null. Referensi anchor antarbagian yang tidak ditemukan harus ditolak saat memuat rig.

## 2. Perbedaan anchor dan pivot

- **Anchor** adalah titik sambungan antarbagian. Contoh: ujung distal lengan atas yang menjadi tempat siku.
- **Pivot** adalah titik pusat rotasi node. Contoh: siku sebagai pusat rotasi lengan bawah.
- Anchor parent dan anchor child yang disambungkan harus berimpit dalam ruang dunia pada pose dasar.
- Pivot boleh sama dengan anchor, tetapi konsep dan datanya tetap berbeda.
- Sambungan visual harus mempunyai overlap geometri; kesamaan koordinat anchor saja tidak menjamin tidak ada celah raster.

## 3. Geometri aset

Setiap aset visual fixture wajib memiliki:
- batas geometri rapat dan ukuran intrinsik yang benar;
- origin lokal yang konsisten;
- anchor proksimal dan distal jika bagian tersebut merupakan segmen;
- bentuk sambungan yang cukup lebar untuk overlap;
- area transparan seminimal mungkin.

Jangan menyimpan setiap bagian dalam kanvas berukuran sama. Jangan menambal sambungan dengan menggeser node secara acak.

## 4. Struktur rig anggota tubuh

Gunakan simpul transformasi tanpa aset untuk sendi, dan node visual untuk segmen tubuh.

Contoh lengan:
```text
torso
└── bahu-kiri (joint, tanpa aset)
    └── lengan-atas-kiri (visual; pivot di bahu)
        └── siku-kiri (joint, tanpa aset; pada ujung distal)
            └── lengan-bawah-kiri (visual; pivot di siku)
                └── pergelangan-kiri (joint, tanpa aset)
                    └── telapak-kiri (visual; pivot di pergelangan)
                        ├── ibu-jari-kiri
                        ├── telunjuk-kiri
                        ├── jari-tengah-kiri
                        ├── jari-manis-kiri
                        └── kelingking-kiri
```

Struktur kaki mengikuti pola serupa: pinggul → paha → lutut → betis → pergelangan kaki → kaki.

Bahu dan pinggul harus menjadi child dari torso melalui joint eksplisit. Jangan menggunakan satu gambar lengan panjang sebagai pengganti bahu, siku, dan pergelangan.

## 5. Tangan

- Telapak merupakan bentuk dasar utuh.
- Pangkal setiap jari berada sedikit di dalam kontur telapak agar ada overlap.
- Jari mempunyai segmen proksimal dan distal dengan overlap beberapa piksel pada posisi netral.
- Ibu jari terhubung dari sisi telapak dan mempunyai orientasi/pivot sendiri.
- Pose mengepal mengubah rotasi sendi jari; tidak memindahkan ruas dengan koordinat global.
- Untuk fixture awal, siluet tangan harus terbaca pada ukuran render target, bukan hanya pada pembesaran.

## 6. Urutan gambar

Urutan gambar tidak boleh bergantung pada urutan deklarasi yang kebetulan. Fixture menetapkan draw order eksplisit untuk:
- torso dan bagian belakang;
- lengan/kaki yang berada di belakang torso;
- torso dan kepala;
- lengan/kaki depan;
- telapak dan jari.

Gunakan `render_order` global yang eksplisit untuk seluruh node visual; jangan memaksa urutan berdasarkan depth hierarki. Hierarki menentukan transformasi, bukan otomatis menentukan siapa yang menutupi siapa. Node dengan render_order lebih kecil digambar lebih dahulu; nilai sama memakai urutan deklarasi yang stabil. Joint tanpa aset tidak ikut dikomposisikan.

Fixture harus menguji occlusion silang: lengan/tangan di belakang torso, lengan/tangan melintas di depan torso, tangan mendekati wajah/leher, dan tangan menyilang. Pengujian harus memeriksa bahwa overlap anatomi tidak menghilangkan bagian yang seharusnya berada di depan atau menampilkan bagian yang seharusnya tertutup.

## 7. Perilaku pose

Pose hanya mengubah rotasi/translasi/skala lokal sendi yang relevan. Pose tidak boleh memindahkan telapak atau jari secara independen untuk menutupi sambungan yang salah.

Enam pose uji wajib, dipilih untuk menekan batas gerak sendi:
1. **Netral/dasar** — semua sambungan diperiksa pada posisi acuan.
2. **Tangan dekat dagu/kepala** — siku menekuk tajam dan tangan melintas dekat leher/wajah; menguji siku, pergelangan, dan Z-order.
3. **Menjangkau jauh ke depan/atas** — bahu terangkat, siku hampir lurus, pergelangan berubah sudut; menguji rentang ekstensi dan overlap.
4. **Mengepal dan menunjuk** — jari menekuk ekstrem dan satu jari ekstensi; menguji pangkal, ruas, ibu jari, serta sambungan telapak.
5. **Duduk** — pinggul dan lutut menekuk, paha/betis saling menutup; menguji sendi kaki dan occlusion.
6. **Badan mencondong dengan kedua tangan menyilang/terangkat** — torso berubah orientasi, lengan menyilang di depan badan; menguji transformasi gabungan dan urutan gambar.

Pose ekstrem harus tetap menjaga kesinambungan visual bahu, siku, pergelangan, pinggul, lutut, telapak, dan ruas jari. Fixture boleh menghasilkan beberapa frame per pose untuk memeriksa variasi sudut kritis, tetapi enam kategori di atas wajib tersedia.

## 8. Kriteria verifikasi

### Geometri
- Tidak ada kanvas transparan berukuran seragam yang mengaburkan koordinat bagian.
- Anchor terukur dan terdokumentasi.
- Sambungan mempunyai overlap visual yang disengaja.
- Geometri kiri/kanan simetris kecuali ada alasan pose/desain.

### Validasi saat memuat rig
- Width/height bounds harus finite dan lebih besar dari nol.
- Anchor wajib, bernama, finite, dan berada di dalam bounds dengan toleransi numerik yang ditetapkan.
- Pivot wajib finite; pivot di luar bounds ditolak kecuali diizinkan eksplisit dan diberi alasan.
- Sambungan harus merujuk node dan nama anchor yang ada pada kedua sisi.
- Pesan kesalahan menyebut ID aset/node, nama anchor, nilai koordinat, dan bounds sehingga kesalahan tertangkap sebelum render loop.

### Transformasi
- Pivot tidak bergeser ketika node berotasi.
- Child mengikuti parent tanpa drift.
- Transformasi instance tidak mengubah hubungan internal rig.
- Evaluasi pose deterministik dan tidak memutasi definisi.

### Visual
- Tidak ada celah pada bahu, siku, pergelangan, telapak, atau ruas jari.
- Tidak ada bagian melayang/terpisah pada semua pose fixture.
- Urutan occlusion masuk akal pada pose depan dan belakang, termasuk tangan dekat dagu/kepala dan lengan menyilang torso.
- Render order global eksplisit, deterministik, dan tidak diturunkan otomatis dari depth hierarki.
- Bukti setiap pose disimpan sebagai artefak CI dan diperiksa visual.

## 9. Urutan implementasi

1. Tambahkan metadata geometri/anchor internal dan validasi load-time tanpa mengubah kontrak proyek publik.
2. Benahi aturan transformasi node agar posisi pivot dan anchor tidak ambigu.
3. Terapkan render_order global eksplisit dan tes occlusion silang.
4. Bangun ulang fixture dengan SVG ber-viewBox ketat dan joint eksplisit.
5. Render enam pose ekstrem dan periksa artefaknya.
6. Jalankan tes lintas adegan dan determinisme.
7. Audit ulang PR Tahap 4 dan PR dasar Tahap 3; jangan merge otomatis.

## 10. Batas lingkup

Tidak termasuk dalam perbaikan ini: skinning, mesh deformation, motion interpolation, keyframe timeline, editor karakter, dan ekspor MP4. Solver IK dua ruas termasuk fondasi Character System untuk mencapai target anatomi; penjadwalan IK dan interpolasi solusinya tetap menjadi tanggung jawab Motion System.


## 11. Fleksibilitas rupa dan kontrak bersama

Rig mendefinisikan struktur dan gerak, bukan gaya visual. Fixture stickman boleh memakai garis dan bentuk geometris minimal; fixture humanoid boleh memakai geometri kepala, torso, anggota tubuh, telapak, dan jari yang terpisah. Keduanya harus melalui `CharacterDefinition`, `CharacterRig`, matriks affine yang sama, serta solver IK dua ruas yang sama. Perbedaan proporsi menjadi panjang ruas dan lokasi anchor, bukan cabang solver.

Lima alias titik kait tubuh yang dipertahankan adalah `hand_left`, `hand_right`, `foot_left`, `foot_right`, dan `body_center`. Alias ini menunjuk anchor lokal geometri yang ditransformasikan ke dunia. Alias tersebut bukan pivot dan bukan titik kait benda. Sistem aset/interaksi berikutnya bertanggung jawab atas kait benda.

Nama `render_order` menjadi nama konseptual untuk urutan gambar global. API internal lama `draw_order` tetap diterima untuk kompatibilitas; bila keduanya tersedia, `render_order` diprioritaskan. Urutan gambar diurutkan global berdasarkan nilai tersebut, lalu urutan deklarasi stabil. Kedalaman hierarki hanya informasi transformasi.

Enam kategori pose humanoid yang harus dibuktikan melalui render:
1. netral;
2. tangan dekat wajah;
3. menjangkau dengan IK;
4. mengepal dan menunjuk dengan siluet tangan berbeda;
5. duduk dengan fleksi pinggul dan lutut;
6. torso mencondong dengan kedua lengan menyilang.

Lembar diagnostik wajib memperlihatkan perbandingan stickman/humanoid, keenam pose, pivot dan anchor, target IK tangan/kaki, detail tangan, serta occlusion. Frame karakter harus berasal dari backend Skia; Pillow hanya boleh menyusun dan memberi label pada lembar bukti.


## 12. Kontrak anchor universal lintas aset

Anchor geometri bagian karakter tetap dapat dipakai oleh rig internal, tetapi kontrak interaksi lintas aset disediakan oleh `video2d.titik_kait`. Kontraknya terdiri atas:

- `AnchorDefinition`: ID unik dalam aset, posisi lokal, orientasi opsional, semantic tags, kategori kompatibilitas, radius area, kapasitas koneksi, dan metadata.
- `AnchorAsset`: identitas instance aset, kumpulan anchor, serta matriks affine dunia.
- `ResolvedAnchor`: hasil posisi/orientasi dunia beserta metadata kompatibilitas.
- `AnchorLink`: pasangan dua referensi anchor dengan constraint posisi/orientasi dan toleransi.
- `AnchorInteraction`: kumpulan satu atau lebih link untuk satu interaksi.

Karakter diadaptasi dari matriks dunia node CharacterRig dan matriks instance Scene. Benda dan lingkungan mengirimkan struktur `AnchorAsset` yang identik. Kontrak tidak membawa cabang logika berdasarkan kelas benda. ID seperti `pegangan`, `permukaan`, atau `dudukan` hanya identitas data yang ditentukan aset.

Kategori kompatibilitas harus beririsan. Tag semantik digunakan sebagai filter tambahan bila pemanggil menyertakan tag wajib. Radius menyatakan area kontak. Constraint dapat mengaktifkan `use_contact_radius` agar validasi jarak memakai toleransi ditambah radius kedua anchor. Collision detection dan area solver umum tetap tidak termasuk Tahap 4. Kapasitas null berarti tidak dibatasi; nilai integer positif membatasi jumlah link aktif yang dapat divalidasi.

Penyelarasan satu pasangan dapat menghitung matriks dunia target agar anchor target bertemu anchor sumber, termasuk orientasi opsional. Interaksi multi-anchor direpresentasikan dan divalidasi per pasangan, termasuk kapasitas. Solver constraint global untuk beberapa pasangan, penyelesaian konflik, retensi koneksi saat objek bergerak, serta collision diserahkan ke Interaction/Motion System.

### Aturan batas tanggung jawab

- **Rig**: struktur node, pivot, pose, transformasi lokal/dunia, IK.
- **Anchor**: referensi posisi/orientasi dan metadata kompatibilitas lokal aset.
- **Constraint/Interaction**: hubungan antar-anchor, validasi kapasitas, dan aturan posisi/orientasi.
- **Renderer**: menggambar geometri dengan transformasi yang diberikan; tidak menebak anchor atau memeriksa jenis benda.
- **Motion System**: kelak memelihara hubungan dan mengevaluasi constraint sepanjang waktu.

Lima alias legacy tetap dipertahankan melalui adapter `resolve_body_anchors`. Itu bukan daftar anchor yang diizinkan oleh kontrak universal.


## 13. Metadata aset dan integrasi Scene

Metadata anchor benda/lingkungan disimpan dalam sidecar `<nama-berkas-aset>.anchors.json` di samping aset visual. Format ini tidak mengubah skema JSON proyek 1.0.0. Sidecar memuat `asset_id`, `geometry.width/height`, `geometry.origin`, `geometry.pivot`, dan `anchors` dengan bentuk yang diterima `AnchorDefinition.from_dict`.

AssetRegistry memuat sidecar secara opsional. Jika tersedia, registry memvalidasi ID aset, geometri finite/positif, origin dan pivot dalam bounds, ID anchor unik, serta posisi anchor dalam bounds. Aset tanpa sidecar tetap dapat dirender seperti sebelumnya, tetapi tidak dapat dipakai sebagai endpoint Universal Anchor.

Adapter `video2d.assets.anchor_asset_for_instance` mengubah AssetRecord dan SceneInstance menjadi AnchorAsset. Posisi instance adalah posisi pivot di ruang dunia; rotasi dan skala non-uniform diterapkan terhadap pivot lokal. ID AnchorAsset adalah ID instance agar dua pemakaian satu definisi aset tidak berbagi identitas atau transformasi dunia.


## 13. Universal Anchor lintas aset

Anchor pada rig adalah koordinat lokal node; kontrak koneksi lintas aset berada di `video2d.titik_kait`. Setiap aset dapat menyediakan ID anchor bebas melalui sidecar. Nama anchor hanya identitas data dan tidak boleh memicu aturan berdasarkan nama atau kategori benda.

- Pivot adalah pusat transformasi lokal.
- Anchor adalah referensi posisi/orientasi lokal untuk koneksi.
- Constraint adalah aturan hubungan antar-anchor.
- Anchor tidak otomatis menjadi pivot; pivot tidak otomatis menjadi titik kontak.
- Anchor lokal baru diubah menjadi koordinat dunia oleh `resolve_anchor` setelah seluruh matriks node/instance diterapkan.

Sidecar dimuat oleh AssetRegistry, disimpan pada AssetRecord, lalu digabung dengan transformasi SceneInstance melalui `anchor_asset_for_instance`. Adapter karakter `anchor_asset_from_rig` menggabungkan transformasi dunia node CharacterRig dan matriks instance. Kedua jalur menghasilkan AnchorAsset yang sama.

Radius kontak dinyatakan pada ruang lokal. Saat diselesaikan ke dunia, radius dikalikan singular value terbesar matriks affine agar area lingkaran lokal tetap terwakili secara konservatif pada skala non-uniform. Radius ini hanya memperluas toleransi validasi bila constraint mengaktifkan `use_contact_radius`; ia bukan collision shape atau collision detector.

`validate_interaction` memeriksa setiap pasangan pada AnchorInteraction, termasuk referensi, kompatibilitas, tag wajib, kapasitas, dan constraint. Banyak pasangan dapat direpresentasikan, tetapi belum diselesaikan secara simultan. `align_anchor_assets` hanya menyelaraskan satu pasangan. Solver global dan retensi koneksi sepanjang waktu bukan bagian Character Rig atau Universal Anchor Foundation.


---

## Koreksi aturan fixture visual — 2026-11-29

Ketentuan fixture visual pada bagian sebelumnya yang mengizinkan pembuatan stickman, humanoid, atau geometri properti melalui SVG/Skia/Python tidak berlaku untuk pelaksanaan Tahap 4 ini. Bukti visual wajib memakai berkas aset sumber yang telah tersedia secara independen, dibaca melalui AssetRegistry, lalu dirender melalui `render_scene()`. Tidak boleh ada gambar karakter/properti pengganti yang dibuat oleh skrip diagnostik, termasuk bentuk stickman.

Jika aset sumber tidak tersedia, pengujian numerik dan kontrak metadata tetap dapat berjalan, tetapi bukti visual dinyatakan tertunda. Pillow hanya boleh menyusun lembar dari frame produksi yang sudah dirender; Pillow tidak menggambar atau mengubah geometri karakter/properti.
