# Kontrak Permukaan Lingkungan

## Tujuan

Environment System menyediakan geometri permukaan yang dapat menjadi kandidat kontak/pijakan. Kontrak ini tidak mengambil alih Universal Anchor, Motion, IK, Character Rig, atau renderer.

## Model

Modul `video2d.environment.surfaces` menyediakan:

- `EnvironmentSurface`: segmen dua titik dalam koordinat lokal aset/lingkungan.
- `ResolvedEnvironmentSurface`: segmen yang sudah ditransformasikan ke ruang dunia.
- `resolve_environment_surface(surface, world_matrix)`: menerapkan matriks affine yang sama dengan transformasi instance.
- `height_at(x)`: menginterpolasi koordinat Y pada X dunia; mengembalikan `None` bila X berada di luar rentang segmen atau segmen vertikal.
- `normal`: normal satuan yang menghadap ke atas dalam koordinat layar (sumbu Y positif ke bawah).

Setiap permukaan mempunyai ID, tags, dan compatibility. Nilai default tags adalah `contact` dan `support`; kategori kompatibilitas default adalah `support`.

## Batas kontrak tahap ini

- Permukaan adalah segmen garis lurus 2D, bukan mesh, polygon collider, atau sistem fisika.
- Modul tidak mencari permukaan terdekat dan tidak memilih target kaki.
- Modul tidak menyelesaikan constraint, collision, atau IK.
- Modul tidak mengubah transformasi Scene dan tidak merender.
- Integrasi deklarasi permukaan ke EnvironmentPlane/AssetRegistry serta pencarian kandidat kontak merupakan tahap berikutnya.
- Belum ada perubahan JSON proyek atau versi skema publik.

## Gerbang penerimaan

1. Menolak ID kosong, titik non-finite, segmen degenerat, tag invalid/duplikat, dan matriks dunia singular.
2. Transformasi affine menghasilkan titik dunia yang benar.
3. Interpolasi tinggi konsisten untuk segmen dengan arah maju maupun terbalik.
4. Segmen vertikal tidak menghasilkan nilai tinggi tunggal untuk X.
5. Kasus di luar rentang segmen tidak dianggap sebagai kontak.

Pengujian berada di `tests/test_environment_surfaces.py`.
