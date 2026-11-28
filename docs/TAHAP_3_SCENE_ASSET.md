# Tahap 3 — Scene dan Asset System

## Tujuan

Membangun batas yang jelas antara definisi aset, pemakaian aset dalam adegan, dan pekerjaan renderer. Satu aset didaftarkan satu kali dengan ID stabil; adegan membuat instance yang merujuk ID tersebut.

## Keputusan arsitektur

### Asset System

Pemilik: `video2d.assets`.

- `AssetRecord` menyimpan ID, tipe, sumber relatif, dan path lokal yang telah diresolusi.
- `AssetRegistry` menjadi registri tunggal per proyek.
- `get(id)` mengembalikan metadata aset; `resolve(id)` mengembalikan path lokal.
- Root proyek ditetapkan di luar registry dan semua path harus tetap berada di dalam root setelah resolusi, termasuk ketika symlink digunakan.
- Aset yang didaftarkan harus benar-benar tersedia sebagai berkas.
- Registry tidak membuat instance adegan, tidak menggambar, dan tidak menentukan gerakan.
- Cache, impor jarak jauh, katalog variasi, dan pembuatan aset belum termasuk tahap ini.

### Scene System

Pemilik: `video2d.scene`.

- `Scene` memuat identitas adegan, durasi frame, dan daftar instance.
- `SceneInstance` menyimpan ID instance, referensi ID aset, layer, dan transformasi lokal.
- `Transform` menormalisasi nilai efektif kontrak 1.0.0 tanpa mengubah JSON sumber.
- `ordered_instances()` mengurutkan layer menaik dan mempertahankan urutan deklarasi untuk layer yang sama.
- Instance tidak memiliki salinan definisi aset.

Model scene tahap ini masih berupa daftar instance datar. Parent-child, grouping, nested transform, dan scene graph hierarkis menunggu kontrak yang memang membutuhkannya.

## Aliran data

```text
Project JSON tervalidasi
       |
       +---- AssetRegistry: ID -> AssetRecord -> path aman
       |
       +---- Scene: JSON -> SceneInstance + Transform
                         |
                         v
                 urutan layer deterministik
                         |
                         v
                 Renderer mengomposisikan
```

Renderer tidak lagi membangun dictionary aset atau menyelesaikan path sendiri. Ia meminta aset melalui AssetRegistry dan mengonsumsi model Scene yang sudah dinormalisasi.

## Pengujian

- Resolusi ID ke berkas lokal.
- Penolakan aset hilang.
- Penolakan path traversal dan symlink yang keluar dari root.
- Penolakan ID aset yang tidak terdaftar.
- Nilai efektif transformasi.
- Pengurutan layer stabil tanpa mengubah urutan sumber.
- Integrasi model scene dan registry pada renderer yang sudah ada.

## Batasan yang disengaja

- Skema JSON 1.0.0 tidak diubah pada tahap ini.
- Registry memeriksa keberadaan berkas, tetapi belum memvalidasi isi SVG, dimensi gambar, metadata warna, atau struktur rig.
- Renderer prototipe masih mendukung `vector` dan `raster`; `rig` tetap ditolak saat pemuatan visual.
- Belum ada cache, dependency graph aset, versi aset, atau hot reload.
- Belum ada parent-child scene graph.

Tahap 3 belum selesai sampai CI dan tinjauan integrasi renderer lulus. Tahap berikutnya tidak boleh menganggap rig sudah dapat dirender hanya karena tipe `rig` sudah tercatat di registry.


## Metadata geometri dan Universal Anchor

Asset visual dapat memiliki sidecar `<nama-berkas-aset>.anchors.json`. Sidecar memuat `asset_id`, geometri `width/height`, `origin`, `pivot`, dan array `anchors`. Pivot di luar bounds hanya diizinkan jika `geometry.allow_external_pivot` bernilai `true` dan `geometry.external_pivot_reason` berisi alasan nonkosong. Format ini berada di luar JSON proyek 1.0.0 sehingga tidak menambahkan properti proyek yang belum disahkan.

Contoh ringkas:

```json
{
  "asset_id": "meja",
  "geometry": {
    "width": 240,
    "height": 120,
    "origin": {"x": 0, "y": 0},
    "pivot": {"x": 120, "y": 60}
  },
  "anchors": [
    {
      "id": "permukaan-atas",
      "position": {"x": 120, "y": 12},
      "orientation": 0,
      "tags": ["contact", "support"],
      "compatibility": ["support"],
      "radius": 90,
      "max_connections": 4
    }
  ]
}
```

Sidecar diletakkan bersebelahan dengan aset, dengan nama misalnya `meja.svg.anchors.json`. AssetRegistry memuat dan memvalidasi ID aset, bounds, pivot, posisi anchor, serta keunikan ID. Aset tanpa sidecar tetap kompatibel dengan proyek lama, tetapi tidak dapat dikonversi menjadi AnchorAsset sampai metadata disediakan.

Adapter `video2d.assets.anchor_asset_for_instance` menggabungkan AssetRecord dan SceneInstance. Posisi instance adalah posisi pivot di dunia; matriks dunia menghitung translasi, rotasi, dan skala non-uniform. Satu AssetRecord dapat dipakai oleh beberapa instance dengan matriks berbeda.
