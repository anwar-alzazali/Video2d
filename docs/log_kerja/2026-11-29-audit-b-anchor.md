# Log Kerja — Audit B Universal Anchor

Tanggal: 2026-11-29

## Cakupan

Audit duplikasi `video2d.titik_kait` dan `video2d.characters.anchors`, termasuk `anchor_asset_from_rig` dan kelas error.

## Temuan dan keputusan

- `video2d.titik_kait` adalah satu-satunya pemilik implementasi Universal Anchor.
- `characters.anchors.anchor_asset_from_rig` merupakan pembungkus kompatibilitas yang meneruskan ke fungsi pemilik.
- `resolve_body_anchors` tetap menjadi adapter hasil koordinat bernama untuk API karakter lama, tetapi evaluasi node/anchor kini memakai `_anchor_asset_from_rig` dan `resolve_anchor` dari pemilik universal, bukan menghitung transformasi node sendiri.
- `anchor_assets_for_scene_instance` tetap menjadi adapter yang memasukkan matriks transformasi Scene.
- `AnchorError` dipakai untuk kesalahan kontrak adapter legacy; `UniversalAnchorError` untuk kesalahan kontrak inti. Cakupannya berbeda, sehingga keduanya dipertahankan.
- `transform_point` dipertahankan sebagai utilitas kompatibilitas affine, bukan resolver anchor kedua.

Keputusan: **pembungkus sah, didokumentasikan**. Duplikasi evaluasi anchor karakter disatukan ke pemilik universal.

## Bukti

Pengujian yang relevan harus mencakup `tests/test_universal_anchors.py`, `tests/test_characters.py`, dan seluruh suite CI. Hasil CI dicatat setelah workflow cabang ini selesai.
