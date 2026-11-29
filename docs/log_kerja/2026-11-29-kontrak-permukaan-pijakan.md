# Log kerja — kontrak permukaan pijakan lingkungan

Tanggal: 2026-11-29
Cabang: `integrasi/permukaan-pijakan`

## Perubahan

- Menambahkan model segmen permukaan lokal `EnvironmentSurface`.
- Menambahkan representasi hasil transformasi dunia `ResolvedEnvironmentSurface`.
- Menambahkan interpolasi tinggi pada X dunia dan normal permukaan.
- Memvalidasi ID, koordinat, tags, compatibility, panjang segmen, dan matriks affine.
- Menambahkan deklarasi opsional `surfaces` pada `EnvironmentPlane`; definisi lama tanpa properti ini tetap valid.
- Menambahkan `environment_world_surfaces()` untuk menghasilkan geometri dunia dari instance lingkungan.
- Resolusi memakai `scene_transform_matrix()` dari `SceneInstance` yang sama dengan jalur render.
- Menambahkan pengujian unit untuk transformasi, interpolasi, segmen terbalik/vertikal, input invalid, dan integrasi transformasi bidang.

## Batas tanggung jawab

PR ini hanya menyediakan deklarasi geometri permukaan lingkungan dan resolusi koordinatnya. Pencarian kandidat pijakan, pengikatan Universal Anchor karakter, pemilihan/retensi kontak, solver constraint, IK, dan integrasi Motion tidak termasuk dalam perubahan ini. Tidak ada perubahan JSON proyek atau versi skema. Fitur belum dinyatakan selesai sebelum CI lulus.
