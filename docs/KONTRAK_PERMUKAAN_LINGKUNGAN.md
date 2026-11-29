# Kontrak Permukaan Lingkungan

## Tujuan

Environment System menyediakan geometri permukaan yang dapat menjadi kandidat kontak/pijakan. Kontrak ini tidak mengambil alih Universal Anchor, Motion, IK, Character Rig, atau renderer.

## Model

Modul `video2d.environment.surfaces` menyediakan:

- `EnvironmentSurface`: segmen dua titik dalam koordinat lokal aset bidang, dihitung dari sudut kiri-atas citra (0, 0).
- `ResolvedEnvironmentSurface`: segmen yang sudah ditransformasikan ke ruang dunia.
- `resolve_environment_surface(surface, world_matrix)`: menerapkan matriks affine.
- `EnvironmentPlane.surfaces`: daftar deklarasi permukaan opsional pada bidang lingkungan.
- `environment_world_surfaces(definition, instance, registry)`: mengembalikan semua permukaan dunia dari instance lingkungan.
- `height_at(x)`: menginterpolasi koordinat Y pada X dunia; mengembalikan `None` bila X berada di luar rentang segmen atau segmen vertikal.
- `normal`: normal satuan menghadap ke atas dalam koordinat layar (sumbu Y positif ke bawah).

Setiap permukaan mempunyai ID, tags, dan compatibility. Nilai default tags adalah `contact` dan `support`; kategori kompatibilitas default adalah `support`. ID hasil resolusi diberi prefiks ID instance dan bidang agar unik lintas bidang.

## Semantik transformasi

Koordinat lokal permukaan memakai ruang piksel aset dari sudut kiri-atas, sama dengan koordinat gambar yang digambar Skia. Resolver tidak membuat rumus transformasi sendiri: ia mengambil `SceneInstance` dari `environment_scene_instances` lalu memakai `scene_transform_matrix`, matriks yang juga dipakai jalur render untuk bidang lingkungan. Dengan demikian translasi instance dan transformasi bidang diterapkan identik pada gambar dan permukaan.

Deklarasi `surfaces` bersifat opsional dan kompatibel dengan definisi lingkungan lama. Tidak ada perubahan versi skema proyek utama.

## Batas integrasi saat ini

- Permukaan adalah segmen garis lurus 2D, bukan mesh, polygon collider, atau sistem fisika.
- Belum ada pencarian kandidat berdasarkan posisi kaki, tag, normal, jarak, maupun kompatibilitas karakter.
- Belum ada pemilihan pijakan, retensi kontak, solver constraint, IK otomatis, atau Motion foot lock.
- Belum ada perubahan pada pipeline render; renderer tetap hanya menggambar transformasi yang diberikan.

## Gerbang penerimaan

1. Menolak ID kosong, titik non-finite, segmen degenerat, tag invalid/duplikat, dan matriks dunia singular.
2. Transformasi affine menghasilkan titik dunia yang benar.
3. Interpolasi tinggi konsisten untuk segmen dengan arah maju maupun terbalik.
4. Segmen vertikal tidak menghasilkan nilai tinggi tunggal untuk X.
5. Kasus di luar rentang segmen tidak dianggap sebagai kontak.
6. Permukaan bidang mengikuti matriks transformasi yang sama dengan gambar bidang saat dirender.

Pengujian berada di `tests/test_environment_surfaces.py` dan `tests/test_environment.py`.
