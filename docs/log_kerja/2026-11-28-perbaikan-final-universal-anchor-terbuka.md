# Log kerja — Perluasan kontrak anchor karakter

Tanggal: 2026-11-28
PR: #5
Cabang: `fondasi/tahap-4-character-system`

## Temuan

Audit menemukan `resolve_body_anchors()` masih membatasi nama anchor pada lima alias anatomi. Pembatasan ini mencegah anchor tambahan dari metadata karakter digunakan pada kontrak universal. Selain itu, adapter `anchor_asset_from_rig()` memiliki dua implementasi yang berpotensi menyimpang.

Skrip `scripts/render_universal_anchor_diagnostics.py` juga belum menjadi bukti integrasi renderer: ia membuat SVG kosong untuk registry/sidecar, lalu menggambar karakter dan benda secara manual. Render manual tersebut tidak menggunakan geometri aset yang sama dengan titik anchor dan tidak memanggil jalur produksi `render_scene()`.

## Perubahan

- Membuka ID anchor pada `resolve_body_anchors()`; lima alias lama tetap dapat digunakan tetapi tidak wajib dan tidak eksklusif.
- Menjadikan adapter pada `video2d.characters.anchors` sebagai wrapper implementasi utama di `video2d.titik_kait`.
- Menambahkan regresi untuk ID anatomi tambahan dan kompatibilitas alias lama.
- Memperbarui dokumentasi Tahap 4 mengenai kontrak anchor dan batas validasi kontak.

## Batas yang belum selesai

- Mengganti ilustrasi manual diagnostik dengan geometri aset yang benar-benar dirender oleh backend Skia produksi.
- Memastikan matriks anchor identik dengan matriks gambar, termasuk keputusan origin dan pivot.
- Membuat fixture duduk dan genggaman yang benar secara anatomi dan membuktikan kontak permukaan.
- Menambahkan bukti render dengan nama artefak final yang diminta.
- Menjalankan dan memeriksa CI pada commit terbaru setelah semua perubahan.

## Status

Perubahan kode awal telah dikirim ke cabang. Tahap 4 tetap belum selesai dan PR tidak boleh di-merge sampai seluruh gerbang penerimaan terpenuhi.


## Lanjutan perbaikan matriks instance

- Menambahkan `instance_world_matrix()` sebagai satu fungsi matriks affine untuk aset SceneInstance.
- `anchor_asset_for_instance()` dan renderer Skia memakai fungsi yang sama, sehingga pivot, translasi, rotasi, dan skala tidak dihitung dengan dua rumus terpisah.
- Menetapkan konvensi: koordinat lokal dimulai dari kiri-atas citra; pivot dipetakan ke posisi instance; `geometry.origin` adalah metadata referensi lokal dan bukan offset transformasi.
- Menambahkan tes bahwa matriks adapter anchor identik dengan matriks yang dipakai renderer, termasuk origin non-nol, rotasi, dan skala non-uniform.
- CI run awal menemukan satu tes lama yang masih mewajibkan lima alias. Tes tersebut diperbarui agar mencerminkan kontrak baru; tes yang sama kini tidak lagi memaksa lima alias.

## Validasi CI

Run `46159512216` menemukan kegagalan regresi lama pada `test_body_anchor_contract_requires_all_standard_names` (82 lulus, 1 gagal). Kegagalan tersebut menunjukkan ekspektasi tes yang bertentangan dengan kontrak anchor terbuka, bukan kegagalan perhitungan geometri. Tes diperbarui dan run berikutnya `46159633103` telah menjalankan langkah pytest dengan status sukses. Job render/benchmark masih berjalan saat catatan ini ditulis.

## Status gerbang

Perbaikan kontrak anchor dan konsistensi matriks telah dikirim. Bukti Universal Anchor yang diwajibkan masih belum terpenuhi karena skrip diagnostik masih menggambar geometri secara manual dan belum memakai jalur render produksi untuk seluruh kontak. PR tetap terbuka.
