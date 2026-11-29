# Log kerja — 2026-11-29 — Environment System 6A

## Perubahan
- Menambahkan model EnvironmentDefinition, EnvironmentPlane, dan EnvironmentInstance.
- Memisahkan definisi bidang dari instance pemakaiannya.
- Menambahkan adapter yang menyelesaikan ID aset melalui AssetRegistry dan menghasilkan SceneInstance.
- Menolak ID bidang duplikat, nilai non-finite, opacity di luar rentang, aset hilang, dan aset rig sebagai bidang lingkungan.
- Menambahkan pengujian penggunaan ulang definisi, penempatan independen, validasi, dan render melalui Scene/Skia.
- Memperbaiki titik sampling uji render: Transform memakai anchor default pusat (0.5, 0.5), sehingga titik (7, 3) memang berada di luar bidang latar 8×8. Pengujian kini memeriksa (0, 0), yang berada di dalam latar dan di luar bidang depan; kontrak transformasi produksi tidak diubah.
- Memperbarui roadmap: 6A masih dalam implementasi dan belum diterima.

## Batas
- Belum mengubah JSON Schema proyek 1.0.0/1.1.0.
- Belum mengimplementasikan kamera/parallax, bayangan, mask, atau partikel.
- Belum mengklaim 6A lulus sebelum CI dan artefak render diperiksa.

## Verifikasi
- Menunggu CI ulang setelah koreksi titik sampling.
