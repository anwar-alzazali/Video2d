# Log Perbaikan Universal Anchor — 28 November 2026

## Ruang lingkup
Perbaikan terbatas pada kegagalan integrasi lintas aset dan keterbacaan lembar diagnostik Tahap 4. Tidak mengubah kontrak runtime Universal Anchor, Character Rig, IK, atau render order.

## Temuan yang diperbaiki
- Fixture kursi ditempatkan 100 piksel terlalu ke kiri dibandingkan humanoid. Posisi instance kursi diubah dari x=100 menjadi x=200 agar anchor panggul dan punggung berimpit dengan dudukan dan sandaran.
- Fixture lantai ditempatkan 100 piksel terlalu ke kiri. Posisi instance lantai diubah dari x=115 menjadi x=215 agar kedua anchor kaki humanoid berimpit dengan dua anchor pijakan.
- Posisi hubungan tangan–cangkir, tangan–pedang, dan dasar cangkir–permukaan meja sudah sesuai dan dipertahankan.

## Perbaikan bukti diagnostik
- Judul panel dipersingkat agar tidak bertumpuk.
- Label anchor yang berada pada titik koordinat sama digabung menjadi satu label pasangan.
- Offset label pada panel duduk diperbaiki agar identitas titik lebih mudah dibaca.
- Bukti tetap menyatakan bahwa validasi pasangan bukan solver global multi-anchor.

## Berkas berubah
- `tests/test_universal_anchors.py`
- `scripts/render_universal_anchor_diagnostics.py`

## Perapian visual lanjutan
- Label panggul/punggung dan kedua kaki pada panel duduk diberi offset berbeda agar tidak saling menimpa.
- Label kontak dasar cangkir dan permukaan meja dipindahkan ke bawah titik kontak.

## Validasi
- CI sebelumnya: 82 lulus, 1 gagal. Kegagalan berasal dari fixture panggul–kursi dengan jarak 100 piksel.
- Commit perbaikan: `476477ce44611af7305ef728e08a9d12801af9d6`.
- Workflow CI untuk commit tersebut sedang berjalan saat log ini dibuat. Hasil final harus diambil dari GitHub Actions, bukan diasumsikan.

## Batas klaim
Skrip diagnostik masih menggambar bentuk contoh secara langsung dengan Skia, sementara koordinat anchor dibaca dari sidecar melalui AssetRegistry dan SceneInstance. Karena itu, artefak ini adalah bukti konsistensi koordinat/kontrak, bukan validasi parser SVG terhadap geometri visual produksi. Solver global, retensi koneksi sepanjang animasi, dan collision detection tetap di luar lingkup Tahap 4.
