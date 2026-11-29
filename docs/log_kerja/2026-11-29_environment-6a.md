# Log kerja — 2026-11-29 — Environment System 6A

## Perubahan
- Menambahkan model EnvironmentDefinition, EnvironmentPlane, dan EnvironmentInstance.
- Memisahkan definisi bidang dari instance pemakaiannya.
- Menambahkan adapter yang menyelesaikan ID aset melalui AssetRegistry dan menghasilkan SceneInstance.
- Menolak ID bidang duplikat, nilai non-finite, opacity di luar rentang, aset hilang, dan aset rig sebagai bidang lingkungan.
- Menambahkan pengujian penggunaan ulang definisi, penempatan independen, validasi, dan render melalui Scene/Skia.
- Memperbaiki fixture uji render agar sesuai kontrak anchor pusat (0.5, 0.5): lingkungan digeser ke (8, 8), sehingga bidang latar dan bidang depan sama-sama berada di dalam kanvas. Pengujian memeriksa satu piksel pada bidang depan dan satu piksel pada latar yang tidak tertutup; kontrak transformasi produksi tidak diubah.
- Memperbarui roadmap: 6A masih dalam implementasi dan belum diterima.

## Batas
- Belum mengubah JSON Schema proyek 1.0.0/1.1.0.
- Belum mengimplementasikan kamera/parallax, bayangan, mask, atau partikel.
- Belum mengklaim 6A lulus sebelum CI dan artefak render diperiksa.

## Verifikasi
- CI pertama setelah koreksi fixture masih gagal karena kedua bidang tidak sama-sama berada pada area kanvas yang tampak; fixture kembali diperbaiki dengan penempatan lingkungan (8, 8).
