# Log Kerja — Integrasi Universal Anchor dengan Asset Registry dan Scene

Tanggal: 2026-11-28
Repository: `anwar-alzazali/Video2d`
Cabang: `fondasi/tahap-4-character-system`
PR: #5

## Temuan audit

Universal Anchor sebelumnya telah menyediakan model AnchorDefinition/AnchorAsset, transformasi affine, kompatibilitas, kapasitas, dan validasi interaksi. Namun AssetRegistry hanya menyelesaikan ID/path; metadata anchor belum dimuat dari berkas. SceneInstance menyimpan transformasi tetapi belum memiliki adapter ke AnchorAsset. Pembuatan AnchorAsset manual pada skrip uji tidak cukup untuk membuktikan integrasi aset.

## Perubahan

- Menambahkan metadata sidecar `<nama-berkas-aset>.anchors.json`, tanpa mengubah JSON proyek 1.0.0.
- Memperluas AssetRecord dengan geometri, origin, pivot, dan daftar AnchorDefinition.
- AssetRegistry memuat sidecar opsional dan menolak ID aset salah, geometri tidak finite/tidak positif, origin/pivot di luar bounds, anchor di luar bounds, dan ID anchor duplikat.
- Menambahkan `video2d.assets.anchor_asset_for_instance` untuk membangun AnchorAsset dari AssetRecord dan SceneInstance.
- Matriks dunia adapter menerapkan skala X/Y, rotasi, dan translasi terhadap pivot metadata; ID hasil adalah ID instance.
- Renderer Skia memakai pivot metadata yang sama saat sidecar tersedia. Aset tanpa sidecar tetap menggunakan pivot ternormalisasi lama.
- Menambahkan tes pemuatan metadata, validasi kegagalan, transformasi dunia, dan penggunaan ulang aset oleh beberapa instance.
- Memperbarui dokumentasi arsitektur, Scene/Asset System, desain anchor/rig, dan roadmap.

## Batasan

- Scene masih datar; nested/parent transform belum didukung.
- Sidecar anchor bersifat opsional untuk kompatibilitas proyek lama.
- Tidak ada solver global untuk menyelaraskan banyak pasangan anchor secara bersamaan.
- Tidak ada retensi koneksi sepanjang gerak; itu tetap tugas Interaction/Motion System.
- Pembuatan lima aset uji (kursi, cangkir, pedang, meja, lantai) belum termasuk pekerjaan integrasi ini.

## Validasi

Menunggu GitHub Actions pada commit perubahan. Hasil tes dan inspeksi artefak harus dicatat setelah workflow selesai.
