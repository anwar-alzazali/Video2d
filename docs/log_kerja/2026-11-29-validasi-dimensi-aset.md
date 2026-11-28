# Log kerja — Validasi dimensi sidecar dan pivot eksternal

Tanggal: 2026-11-29

## Konteks

Audit lanjutan setelah koreksi pivot pada PR #7. CI untuk commit `bfa3b1e79547a50d8c8a9723db6804743eac42ff` selesai sukses pada run 46196172076 (job `test` dan `benchmark`).

## Temuan

1. Matriks gambar dan anchor aset biasa memakai fungsi yang sama, tetapi `instance_world_matrix()` belum membandingkan dimensi geometri sidecar dengan ukuran citra hasil decode. Sidecar yang dimensinya keliru dapat membuat pivot dan anchor bergeser terhadap gambar tanpa terdeteksi.
2. Parser metadata mengubah `allow_external_pivot` menggunakan `bool(...)`. Nilai teks `"false"` dengan demikian berubah menjadi `True`, padahal metadata harus memakai boolean JSON.
3. Tipe `external_pivot_reason` belum divalidasi sebagai teks.

## Perubahan

- `src/video2d/assets/anchors.py`: validasi pasangan ukuran citra positif/finite; dimensi sidecar wajib sama dengan ukuran citra aktual; matriks instance wajib finite dan tidak singular.
- `src/video2d/assets/registry.py`: `allow_external_pivot` wajib boolean JSON; `external_pivot_reason` wajib teks bila diisi; kesalahan struktur metadata dibungkus sebagai `AssetError`.
- `tests/test_assets.py`: regresi untuk dimensi sidecar tidak cocok, ukuran citra tidak valid, string boolean palsu, dan alasan pivot bertipe non-teks.

## Verifikasi

- CI induk PR #7: run 46196172076 — job test sukses, benchmark sukses.
- Perubahan pada cabang log ini: menunggu CI baru; belum dinyatakan lulus.
- Belum ada artefak visual aktual karena aset sumber dan sidecar visual yang layak belum tersedia.

## Status

PR ini bertumpuk di atas PR #7. Tidak ada merge. Tahap 4 tetap BELUM LULUS sampai integrasi renderer, audit seluruh kontrak anchor/rig, dan bukti visual dari aset sumber independen selesai.
