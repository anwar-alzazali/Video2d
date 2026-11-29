# Kontrak JSON Video2d

## 1. Status

Kontrak proyek versi `1.0.0` tersedia sebagai JSON Schema Draft 2020-12 di `src/video2d/schema/project.schema.json`. Skema ini adalah sumber kebenaran untuk struktur data versi tersebut. Dokumen ini menjelaskan aturan semantik dan batas dukungan.

Versi `1.0.0` adalah kontrak awal fondasi, bukan janji bahwa seluruh fitur animasi sudah diimplementasikan.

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
- `version`: harus `1.0.0`;
- `project`: ukuran kanvas, frame rate, dan warna latar opsional;
- `assets`: daftar definisi aset;
- `scenes`: daftar adegan yang dieksekusi berurutan sesuai urutan array.

Versi awal belum memiliki properti `timeline` atau `audio` tingkat atas. Keduanya akan dirancang saat kebutuhan timeline multiadegan dan sinkronisasi audio masuk tahap implementasi terkait.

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

## 10. Hal yang ditunda

- skema internal rig dan hierarki tulang;
- track keyframe dan kurva interpolasi;
- parent-child transform dan urutan matriks;
- kamera dan koordinat dunia;
- transisi adegan;
- audio dan subtitle;
- ekstensi aset serta kebijakan sanitasi SVG.

Hal-hal tersebut tidak boleh disisipkan sebagai properti bebas sebelum kontraknya dirancang dan diuji.

## 11. Kepemilikan dan adapter Universal Anchor

Keputusan audit B: **pembungkus sah, didokumentasikan**. Implementasi kontrak anchor universal hanya dimiliki oleh `video2d.titik_kait`. Modul `video2d.characters.anchors` bukan pemilik implementasi kedua; modul itu adalah batas kompatibilitas untuk API karakter lama.

Aturan pemakaian:
- `AnchorDefinition`, `AnchorAsset`, `ResolvedAnchor`, `resolve_anchor`, validasi interaksi, penyelarasan, serta konversi rig ke anchor universal dimiliki `video2d.titik_kait`.
- `characters.anchors.anchor_asset_from_rig` adalah pembungkus nama lama yang meneruskan argumen ke `titik_kait.anchor_asset_from_rig`. Jangan menambah logika konversi di pembungkus ini.
- `resolve_body_anchors` dan `anchor_assets_for_scene_instance` adalah adapter karakter: yang pertama mempertahankan bentuk hasil koordinat bernama untuk pemanggil lama; yang kedua memasukkan transformasi instance Scene. Keduanya menggunakan hasil evaluasi anchor dari pemilik universal.
- `transform_point` dipertahankan sebagai utilitas kompatibilitas titik affine 2D. Ia bukan resolver anchor dan tidak boleh berkembang menjadi implementasi kedua kontrak anchor.
- `AnchorError` adalah kesalahan batas API adapter karakter (mapping/argumen legacy). `UniversalAnchorError` adalah kesalahan definisi, transformasi, dan relasi pada kontrak universal. Adapter yang menerjemahkan kegagalan inti ke API legacy harus mempertahankan penyebab melalui exception chaining; API universal tetap mengeluarkan `UniversalAnchorError`.
- `KUNCI_TITIK_KAIT` hanya alias konvensional untuk kompatibilitas, bukan daftar anchor yang diizinkan.

Dengan demikian, dua kelas error memiliki cakupan berbeda dan bukan duplikasi semantik. Pemanggil baru sebaiknya menggunakan API universal; API adapter karakter dipertahankan untuk kompatibilitas.
