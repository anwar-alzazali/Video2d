# Tahap 6 — Rancangan Environment dan Effects

## Status

Rancangan pemecahan Tahap 6. Belum ada implementasi Environment System atau Effects System yang boleh dianggap selesai hanya berdasarkan dokumen ini.

Tahap 5 tetap menjadi baseline: Scene, AssetRegistry, CharacterRig, Universal Anchor, Motion, dan renderer Skia. Perubahan Tahap 6 harus memakai kontrak pemilik yang sudah ada dan tidak menyalin tanggung jawabnya.

## Tujuan Tahap 6

Menyediakan lingkungan visual dan efek yang dapat dinyatakan melalui data proyek, dievaluasi deterministik, serta dirender oleh Skia. Engine tetap generik: tidak mengunci gaya gambar, genre, atau rasio kanvas.

Tahap 6 dipecah agar setiap bagian mempunyai kontrak dan bukti penerimaan yang terukur.

## Urutan implementasi

### 6A — Environment System: bidang dan kedalaman statis

**Tujuan:** mendefinisikan elemen lingkungan sebagai data yang dapat digunakan ulang dan ditempatkan di adegan tanpa mengubah definisi aset.

Ruang lingkup:
- Model EnvironmentDefinition/EnvironmentPlane yang memiliki ID, referensi aset melalui AssetRegistry, urutan kedalaman, dan transformasi/penempatan yang eksplisit.
- Pemisahan definisi lingkungan dari instance pemakaiannya, mengikuti prinsip Asset dan Scene.
- Konversi bidang lingkungan menjadi input Scene/renderer melalui adapter kecil; renderer tetap tidak membaca format JSON sendiri.
- Validasi ID, referensi aset, angka finite, urutan, dan batas geometri.
- Bukti render beberapa bidang raster/vector dengan urutan kedalaman deterministik.

Bukan ruang lingkup 6A:
- Parallax yang bergantung pada kamera. Camera System belum tersedia; jangan menyimulasikan kamera dengan mengubah transformasi dunia.
- Nested scene graph atau perubahan struktur Scene.
- Shader atau efek visual.

**Gerbang 6A:** beberapa lingkungan dapat dirakit dari aset terpisah, diinstansiasi lebih dari sekali, dirender konsisten, dan diuji tanpa mengubah definisi sumber.

### 6B — Kedalaman tampilan dan parallax

Prasyarat: kontrak Camera System dan koordinat tampilan sudah dirancang serta diuji.

Ruang lingkup:
- Kedalaman relatif bidang terhadap kamera.
- Fungsi parallax deterministik dari transformasi kamera dan parameter bidang.
- Evaluasi pada frame eksplisit; tidak memakai delta waktu atau akumulasi.
- Uji kamera diam, translasi, zoom, dan beberapa faktor parallax.

Larangan:
- Jangan mengubah transformasi dunia asli aset untuk menghasilkan parallax.
- Jangan memasukkan evaluasi kamera ke renderer atau Environment System.

**Gerbang 6B:** gerak kamera mengubah tampilan lapisan sesuai faktor kedalaman, sedangkan transformasi dunia dan anchor tetap tidak berubah.

### 6C — Effects System: bayangan dan mask

Ruang lingkup:
- Efek dinyatakan sebagai data dengan pemilik modul Effects.
- Parameter eksplisit dan tervalidasi; efek tidak boleh bergantung pada urutan pemanggilan render.
- Bayangan mempunyai sumber geometri, offset, blur/radius, warna, dan opacity yang terdefinisi.
- Mask mempunyai referensi aset dan mode komposisi yang didukung secara eksplisit.
- Implementasi Skia berada di adapter rendering; model efek tidak mengimpor Skia.
- Uji visual deterministik dan kasus nilai batas.

**Gerbang 6C:** bayangan dan mask dapat digunakan pada aset/instance tanpa mengubah aset sumber, dengan hasil konsisten pada render ulang.

### 6D — Effects System: partikel deterministik

Prasyarat: kontrak efek dan waktu evaluasi telah stabil.

Ruang lingkup:
- Definisi emitter dan parameter partikel yang terbatas serta eksplisit.
- Seed wajib agar hasil dapat diulang.
- Keadaan partikel dihitung dari frame absolut; tidak memakai simulasi yang hanya mengakumulasi delta waktu.
- Batas jumlah partikel dan batas biaya komputasi divalidasi.
- Uji seed sama menghasilkan hasil sama; seed berbeda menghasilkan variasi yang terkontrol.

**Gerbang 6D:** sistem partikel dapat dievaluasi langsung pada frame mana pun dan menghasilkan hasil identik untuk input serta seed yang sama.

## Keputusan arsitektur yang wajib dipertahankan

1. AssetRegistry tetap satu-satunya pemilik resolusi ID aset dan path.
2. Environment memiliki data lingkungan dan penempatan bidang; Scene tetap memiliki instance dan urutan komposisi.
3. Motion tetap pemilik evaluasi gerak objek. Environment tidak membuat timeline sendiri.
4. Camera, jika tersedia, memiliki transformasi tampilan. Parallax mengonsumsi hasil kamera, bukan mengubah posisi dunia.
5. Effects memiliki model dan evaluasi parameter. Skia hanya menjalankan rasterisasi/komposisi efek.
6. Evaluasi seluruh sistem menggunakan frame/parameter eksplisit dan deterministik.
7. Perubahan format proyek wajib memperbarui JSON Schema dan aturan kompatibilitas. Jangan menambahkan properti JSON bebas atau diam-diam memperluas versi 1.1.0.
8. Tidak boleh ada dependensi melingkar atau duplikasi fungsi yang sudah dimiliki modul lain.

## Strategi kontrak dan kompatibilitas

Sebelum menambah properti lingkungan/efek ke proyek:
- buat model Python dan pengujian unit terlebih dahulu;
- tentukan apakah data merupakan definisi aset, instance Scene, atau parameter efek;
- buktikan adapter ke Scene/renderer dengan data internal;
- baru setelah kontrak stabil, tetapkan versi skema proyek berikutnya dan migrasi eksplisit;
- pastikan proyek 1.0.0 dan 1.1.0 tetap valid sesuai perilaku sebelumnya.

Tidak ada perubahan versi kontrak proyek dalam rancangan ini.

## Bukti penerimaan umum Tahap 6

- Pengujian unit untuk validasi model dan determinisme.
- Pengujian integrasi AssetRegistry → Environment/Effects → Scene → Skia.
- Artefak frame awal/tengah/akhir untuk kasus animasi atau kamera.
- Pemeriksaan visual artefak, bukan hanya pemeriksaan bahwa file terbentuk.
- Benchmark jalur produksi dengan ukuran adegan dan jumlah elemen yang dicatat.
- Pengujian kompatibilitas proyek lama.
- Dokumentasi batas kemampuan dan biaya komputasi.

## Langkah pertama

Mulai dari 6A. Audit ulang API Scene dan AssetRegistry pada branch implementasi sebelum menulis model. Implementasi 6A harus menjadi lapisan data/adapter minimal; jangan membuat renderer lingkungan kedua atau mengubah Camera/Motion sebagai jalan pintas.
