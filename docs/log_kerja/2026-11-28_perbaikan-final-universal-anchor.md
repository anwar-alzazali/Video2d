# Log Kerja — Perbaikan Final Universal Anchor

Tanggal: 2026-11-28
Repository: `anwar-alzazali/Video2d`
Branch: `fondasi/tahap-4-character-system`
PR: #5

## Audit sebelum perbaikan

- Kontrak Universal Anchor sudah memiliki AnchorDefinition, AnchorAsset, ResolvedAnchor, AnchorLink, AnchorInteraction, AnchorConstraint, validasi kompatibilitas, kapasitas, dan penyelarasan satu pasangan.
- Adapter lima alias tubuh tetap membatasi `resolve_body_anchors()` sebagai API legacy; adapter generik `anchor_asset_from_rig()` tersedia untuk ID tambahan.
- AssetRegistry sudah membaca sidecar dan adapter SceneInstance sudah membentuk AnchorAsset per instance.
- Tes sidecar sebelumnya baru memeriksa contoh meja dan penggunaan ulang instance secara terpisah; belum ada interaksi multi-aset dari fixture yang dimuat melalui Registry/Scene.
- Skrip visual sebelumnya membangun AnchorAsset langsung, sehingga tidak membuktikan alur sidecar/Registry/Scene. Artefak sebelumnya juga tidak menampilkan skenario humanoid-pedang dan duduk lengkap, serta memiliki label bertumpuk.
- Dokumentasi arsitektur telah kehilangan uraian lapisan sistem sebelumnya dan ROADMAP memiliki escape newline literal.

## Perubahan

- Memperluas metadata AnchorDefinition agar nilai metadata JSON (termasuk object, angka, boolean, dan array) tidak diubah menjadi string.
- ResolvedAnchor kini mempertahankan metadata dan menghitung radius kontak dunia berdasarkan singular value terbesar matriks affine. Ini mempertahankan cakupan area secara konservatif pada skala non-uniform.
- AnchorInteraction kini menolak referensi kosong, tag wajib kosong, dan tag wajib duplikat.
- Menambahkan tes integrasi yang membuat sidecar untuk stickman, humanoid, cangkir, pedang, kursi, meja, dan lantai; semua aset dimuat oleh AssetRegistry, dikonversi dari SceneInstance, lalu divalidasi dalam satu AnchorInteraction multi-link.
- Menambahkan tes radius yang terskala dan metadata nested yang tetap utuh.
- Mengganti diagnostik visual agar sidecar dibuat dan dibaca oleh AssetRegistry; transformasi instance berasal dari Scene; koneksi divalidasi melalui kontrak yang sama; bentuk karakter/properti digambar langsung dengan Skia.
- Memperbaiki dokumentasi arsitektur, Tahap 4, dan ROADMAP; urutan render karakter ditulis sebagai render_order global lalu urutan deklarasi stabil. Gerbang visual dan CI tetap belum dicentang.

## Batas kemampuan yang dinyatakan

- `validate_interaction()` memvalidasi semua pasangan pada AnchorInteraction, termasuk referensi, kompatibilitas, tag, kapasitas, dan constraint; ia bukan solver simultan.
- `align_anchor_assets()` hanya menyelaraskan satu pasangan.
- Solver global multi-anchor, penyelesaian konflik, collision umum, dan retensi koneksi sepanjang animasi tetap di luar Tahap 4.
- Scene masih menggunakan instance datar; nested transform belum didukung.

## Validasi

- CI terdahulu pada commit `924f44c` sukses, tetapi bukan bukti untuk perubahan pada log ini.
- Perubahan ini memerlukan workflow GitHub Actions baru dan inspeksi visual artefak terbaru.
- Status gerbang Tahap 4 tetap terbuka sampai CI terbaru dan inspeksi visual lulus.
