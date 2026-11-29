# Log Kerja — Audit B Universal Anchor

Tanggal: 2026-11-29

## Cakupan

Audit duplikasi `video2d.titik_kait` dan `video2d.characters.anchors`, termasuk `anchor_asset_from_rig` dan kelas error.

## Temuan dan keputusan

- `video2d.titik_kait` adalah satu-satunya pemilik implementasi Universal Anchor.
- `characters.anchors.anchor_asset_from_rig` merupakan pembungkus kompatibilitas yang meneruskan ke fungsi pemilik.
- Implementasi `resolve_body_anchors` juga diubah agar meneruskan penyelesaian anchor ke `resolve_anchor`, bukan sekadar didokumentasikan.
- `resolve_body_anchors` tetap menjadi adapter hasil koordinat bernama untuk API karakter lama, tetapi evaluasi node/anchor kini memakai `_anchor_asset_from_rig` dan `resolve_anchor` dari pemilik universal, bukan menghitung transformasi node sendiri.
- `anchor_assets_for_scene_instance` tetap menjadi adapter yang memasukkan matriks transformasi Scene.
- `AnchorError` dipakai untuk kesalahan kontrak adapter legacy; `UniversalAnchorError` untuk kesalahan kontrak inti. Cakupannya berbeda, sehingga keduanya dipertahankan.
- `transform_point` dipertahankan sebagai utilitas kompatibilitas affine, bukan resolver anchor kedua.

Keputusan: **pembungkus sah, didokumentasikan**. Duplikasi evaluasi anchor karakter disatukan ke pemilik universal.

## Bukti

Pengujian yang relevan harus mencakup `tests/test_universal_anchors.py`, `tests/test_characters.py`, dan seluruh suite CI. Hasil CI dicatat setelah workflow cabang ini selesai.

## Butir C — Kontrak publik Rig, Anchor, dan IK

Status: dokumentasi kontrak ditambahkan pada `docs/KONTRAK_JSON.md` bagian 12.

- Mendokumentasikan model `CharacterDefinition/CharacterNode/CharacterPose/PoseTransform`, validasi dan evaluasi `CharacterRig`, serta struktur `EvaluatedNode`.
- Mencatat matriks affine, koordinat, aturan bounds/pivot, pose delta, dan validasi aset sesuai implementasi.
- Mendokumentasikan API Universal Anchor, constraint, interaksi, kapasitas, konversi rig, dan error boundary.
- Mendokumentasikan solver IK dua ruas, satuan sudut, perilaku target di luar jangkauan, batasan rantai, dan error.
- Menegaskan bahwa dokumentasi API Python tidak mengubah JSON Schema proyek 1.0.0 atau mengklaim format rig eksternal sudah didukung.

Perubahan hanya dokumentasi; belum ada perubahan implementasi atau fitur. Bukti tes/CI dicatat setelah workflow cabang ini selesai.
