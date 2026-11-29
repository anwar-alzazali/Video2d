# Log kerja — kontrak permukaan pijakan lingkungan

Tanggal: 2026-11-29
Cabang: `integrasi/permukaan-pijakan`

## Perubahan

- Menambahkan model segmen permukaan lokal `EnvironmentSurface`.
- Menambahkan representasi hasil transformasi dunia `ResolvedEnvironmentSurface`.
- Menambahkan interpolasi tinggi pada X dunia dan normal permukaan.
- Memvalidasi ID, koordinat, tags, compatibility, panjang segmen, dan matriks affine.
- Mengekspor kontrak melalui `video2d.environment`.
- Menambahkan pengujian unit untuk transformasi, interpolasi, segmen terbalik/vertikal, dan input invalid.
- Menambahkan dokumentasi batas kemampuan dan gerbang penerimaan.

## Batas yang sengaja dipertahankan

Perubahan ini belum menghubungkan permukaan ke deklarasi `EnvironmentPlane` atau sidecar AssetRegistry. Belum ada pencarian kandidat pijakan, retensi kontak, solver constraint, maupun integrasi IK/Motion. Tidak ada perubahan JSON proyek atau versi skema. Fitur belum dinyatakan selesai sebelum CI lulus.


## Lanjutan integrasi pada cabang yang sama

- Menambahkan deklarasi opsional `surfaces` pada `EnvironmentPlane`; definisi lama tanpa properti ini tetap valid.
- Memvalidasi daftar permukaan dan keunikan ID per bidang.
- Menambahkan `environment_world_surfaces()` untuk menghasilkan geometri dunia dari instance lingkungan.
- Resolusi memakai `scene_transform_matrix()` dari `SceneInstance` yang sama dengan jalur render, bukan transformasi perkiraan terpisah.
- Menambahkan uji bahwa translasi instance dan transformasi bidang diterapkan sama ke permukaan.
- Memperbarui dokumentasi koordinat lokal, kompatibilitas definisi lama, dan batas integrasi.

Tahap pencarian target kaki, pengikatan anchor karakter, IK, retensi kontak, dan Motion masih belum selesai. Seluruhnya tetap dikerjakan pada cabang dan PR #37 yang sama.
