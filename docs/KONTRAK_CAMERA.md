# Kontrak Camera System — prasyarat Tahap 6B

## Tujuan

Camera memiliki transformasi tampilan yang terpisah dari transformasi dunia milik SceneInstance, CharacterRig, Environment, dan Motion. Camera mengubah cara dunia diproyeksikan ke viewport; Camera tidak memutasi objek atau aset.

Dokumen ini menetapkan kontrak minimum sebelum parallax 6B diterapkan. Implementasi wajib diuji pada renderer dan tidak boleh menambahkan properti proyek JSON secara diam-diam.

## Ruang lingkup kontrak awal

- Kamera ortografis 2D tanpa rotasi.
- Pusat kamera dinyatakan dalam koordinat dunia: `center_x`, `center_y`.
- Pembesaran dinyatakan sebagai `zoom`, wajib finite dan lebih besar dari nol.
- Ukuran viewport diambil dari `project.width` dan `project.height`; tidak disimpan ulang pada objek Camera.
- Titik tengah viewport adalah `(width / 2, height / 2)`.
- Koordinat layar memakai sumbu X ke kanan dan Y ke bawah, sama dengan koordinat kanvas yang telah berlaku.

## Pemetaan koordinat

Untuk titik dunia `(x, y)`, pusat kamera `(cx, cy)`, faktor zoom `z`, serta viewport `(w, h)`, posisi tampilan adalah:

```text
screen_x = (x - cx) * z + w / 2
screen_y = (y - cy) * z + h / 2
```

Transformasi affine kamera yang ekuivalen:

```text
[z, 0, w/2 - z*cx,
 0, z, h/2 - z*cy]
```

Zoom 1 dan pusat kamera `(w/2, h/2)` harus identik dengan render tanpa Camera. Perubahan pusat kamera hanya mengubah proyeksi tampilan; nilai Transform instance, matriks dunia rig, dan anchor sumber harus tetap sama.

## Batas kepemilikan

1. Modul Camera memiliki model, validasi, dan transformasi dunia-ke-tampilan.
2. Scene, CharacterRig, Motion, Environment, dan AssetRegistry tetap pemilik data masing-masing.
3. Motion mengevaluasi transformasi dunia objek; Camera tidak menulis ke hasil Motion.
4. Parallax 6B mengonsumsi parameter/hasil Camera dan faktor kedalaman bidang. Parallax tidak boleh mengubah transformasi dunia.
5. Renderer Skia hanya menerapkan matriks tampilan sebagai tahap komposisi; renderer tidak menghitung kebijakan kamera.
6. Camera tidak mengubah format proyek 1.1.0 pada tahap kontrak ini. Integrasi skema memerlukan keputusan versi dan migrasi eksplisit.

## Kontrak API minimum yang akan diuji

- Model immutable `Camera(center_x, center_y, zoom)`.
- Validasi semua nilai finite dan `zoom > 0`.
- Fungsi pemetaan titik dunia ke tampilan dengan viewport eksplisit.
- Fungsi matriks affine kamera dengan urutan koefisien konsisten dengan `video2d.rendering.skia_backend`.
- Input viewport wajib berupa lebar dan tinggi positif.
- Nilai invalid menghasilkan exception domain yang jelas, bukan NaN/Inf yang diteruskan ke Skia.

## Matriks uji penerimaan

- Kamera netral: `center=(w/2,h/2), zoom=1` menghasilkan koordinat identik.
- Translasi kamera: titik dunia tetap, posisi tampilan bergeser dengan arah dan besar yang benar.
- Zoom: titik pada pusat kamera tetap di pusat viewport; jarak titik lain dari pusat viewport dikalikan zoom.
- Viewport invalid (nol, negatif, non-finite) ditolak.
- Nilai kamera invalid (NaN/Inf, zoom nol/negatif) ditolak.
- Transformasi dunia dan anchor sebelum/sesudah proyeksi tetap identik.
- Render tanpa Camera tetap kompatibel dan identik dengan baseline.
- Render dengan Camera mengubah posisi visual tanpa memutasi Scene atau Motion.

## Kontrak parallax lingkungan

Setiap `EnvironmentPlane` memiliki `depth_factor` finite pada rentang 0 sampai 1. Nilai 0 membuat bidang tidak bergeser akibat translasi pusat kamera; nilai 1 mengikuti translasi kamera sepenuhnya. Nilai di antaranya menghasilkan gerak proporsional. Zoom kamera diterapkan seragam pada semua bidang; faktor kedalaman hanya mengatur translasi, bukan skala. Bidang Scene biasa dan rig memakai faktor 1. Evaluasi dilakukan langsung dari Camera dan faktor bidang pada setiap render, tanpa akumulasi atau mutasi Transform dunia.

## Di luar kontrak awal

- Rotasi kamera.
- Kamera perspektif atau proyeksi non-ortografis.
- Kamera bertarget/timeline tersendiri.
- Frustum culling dan optimasi viewport.
- Rotasi kamera dan kamera perspektif.
- Properti Camera di JSON proyek.

## Gerbang

Kontrak Camera diterima hanya setelah model dan pemetaan koordinat diimplementasikan, seluruh tes unit/integrasi lulus, serta artefak render netral, translasi, dan zoom diperiksa. Setelah itu 6B dapat mengonsumsi hasil Camera tanpa mengubah transformasi dunia.
