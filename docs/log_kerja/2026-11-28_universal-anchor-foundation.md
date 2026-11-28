# Log Kerja — Universal Anchor Foundation Tahap 4

Tanggal: 2026-11-28
Repository: `anwar-alzazali/Video2d`
Cabang: `fondasi/tahap-4-character-system`
Pull request: #5

## Audit implementasi sebelum perubahan

- CharacterRig sudah menyediakan hierarki parent-child, transformasi affine lokal/dunia, pivot, pose delta, IK dua ruas, validasi numerik, dan render order global.
- Model anchor sebelumnya tersimpan pada `CharacterNode.geometry.anchors` sebagai pasangan nama dan koordinat. Metadata semantik, kategori kompatibilitas, kapasitas, dan constraint lintas aset belum tersedia.
- `resolve_body_anchors` mewajibkan tepat lima alias lama dan menolak nama tambahan. Ini cocok sebagai adapter legacy, tetapi tidak dapat menjadi kontrak universal.
- Sambungan lama di `CharacterDefinition.connections` hanya mendukung pasangan node parent-child dalam satu rig. Ia tidak mewakili hubungan antara instance karakter, benda, dan lingkungan.
- CI terdahulu (run `46152161895`) memiliki job test dan benchmark/render yang sukses. Artefak lama membuktikan fleksibilitas rig, tetapi belum membuktikan koneksi lintas aset universal.

## Perubahan implementasi

- Menambahkan `video2d.titik_kait` sebagai model backend-agnostik.
- Menambahkan `AnchorDefinition`, `AnchorAsset`, `ResolvedAnchor`, `AnchorConstraint`, `AnchorLink`, dan `AnchorInteraction`.
- Menambahkan resolusi posisi dan orientasi dunia melalui matriks affine, termasuk transformasi instance dan skala non-uniform.
- Menambahkan pencocokan kategori kompatibilitas, tag semantik wajib, kapasitas koneksi, dan validasi constraint posisi/orientasi.
- Menambahkan penyelarasan geometris dasar satu pasangan anchor.
- Menambahkan adapter `anchor_asset_from_rig` agar node CharacterRig dapat memakai kontrak yang sama dengan benda dan lingkungan.
- Mempertahankan `KUNCI_TITIK_KAIT`, `resolve_body_anchors`, dan `transform_point` sebagai API kompatibilitas lama.
- Menambahkan tes kontrak universal dan skrip demonstrasi yang menggambar hasil koneksi dengan Skia.
- Memperbarui dokumentasi Tahap 4, desain anchor/rig, arsitektur, roadmap, dan workflow CI.

## Revisi setelah inspeksi dan CI\n\n- Artefak lama menunjukkan pose tangan dekat wajah masih berhenti di area dada. Sudut sendi diperbaiki dan skrip fleksibilitas kini mengukur jarak anchor telapak ke pusat wajah dengan ambang 22 px.\n- Pose duduk kini dirender bersama kursi melalui backend Skia dan memvalidasi dua pasangan anchor panggul-dudukan.\n- Constraint area kontak kini dapat memakai radius anchor secara eksplisit.\n- CI awal menemukan enum gaya garis yang salah pada skrip diagnostik Skia; diganti ke `kStroke_Style`. Tes unit pada run 46153858273 mencatat 73 tes lulus; run tersebut gagal pada skrip visual universal dan sedang diperbaiki.\n\n## Batas implementasi yang disengaja

Pekerjaan ini belum membuat solver constraint multi-body, collision/area solver, retensi koneksi sepanjang gerakan, interpolasi, atau penjadwalan interaksi. Interaksi multi-anchor saat ini dapat direpresentasikan dan divalidasi per pasangan, sedangkan penyelarasan transformasi otomatis disediakan untuk satu pasangan. Penyelesaian konflik antar-pasangan menjadi pekerjaan Interaction/Motion System.

## Validasi yang harus ditinjau

- [ ] Tes baru `tests/test_universal_anchors.py` lulus pada CI.
- [ ] Skrip `scripts/render_universal_anchor_diagnostics.py` menghasilkan PNG dan JSON.
- [ ] Inspeksi visual artefak `universal-anchor-connections.png`.
- [ ] Seluruh tes proyek lulus.
- [ ] Artefak lama enam pose, fleksibilitas, IK, tangan, dan occlusion tetap tersedia.
- [ ] Tidak ada regresi terhadap PR dasar Tahap 3.

Verifikasi akhir: commit `6f4b797e84aa3b9b19bf78b62bbfd0837b57f0bc` lulus GitHub Actions run `46154529223` (74 tes lulus; job test dan benchmark sukses). Artefak `benchmark-renderer-c6777ecd966ba42b1a15f5e5c32d205fc85365b5` memuat seluruh render diagnostik dan laporan JSON. PR #5 tetap terbuka dan tidak di-merge.
