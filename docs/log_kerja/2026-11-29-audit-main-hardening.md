# Log kerja — audit dan penguatan main

Tanggal: 2026-11-29
Basis: `9b7f0d5b9f09144a43e63323ed1bb13dac72bbeb`
Cabang: `fix/audit-main-hardening`

## Temuan dan tindakan

1. Validator proyek sebelumnya dapat menerima nilai float NaN/Infinity karena pemeriksaan tipe JSON Schema untuk angka tidak cukup untuk menolak nilai non-finite. Validator kini memeriksa seluruh struktur rekursif sebelum JSON Schema; parser berkas JSON juga menolak konstanta NaN/Infinity.
2. Model Transform kini menolak nilai non-finite, skala non-positif, opacity di luar 0–1, dan anchor di luar 0–1.
3. Tes regresi ditambahkan untuk nilai NaN/Infinity pada proyek dan model transformasi.
4. Benchmark sebelumnya mengklaim membandingkan Pillow dan Skia, padahal fungsi Pillow juga memanggil render_scene yang menggunakan Skia. Benchmark diubah agar secara jujur mengukur jalur produksi Skia melalui render_scene; label workflow dan cakupan laporan diselaraskan.
5. Laporan benchmark kini menggunakan newline normal, menolak serialisasi nilai non-finite, dan dibaca ulang dengan json.loads sebelum artefak diterbitkan.
6. Roadmap dirapikan agar status baseline teknis Character System tidak bertentangan dengan pekerjaan validasi aset produksi yang masih tertunda.

## Gerbang verifikasi

- Seluruh perubahan harus lulus job test dan benchmark pada GitHub Actions untuk head PR.
- Baseline teknis tidak mengklaim kualitas ilustrasi atau validasi aset produksi.
- Perlindungan branch main belum dapat diubah melalui tindakan GitHub yang tersedia pada sesi ini. Perlu diaktifkan melalui pengaturan repository dengan required checks untuk job `test` dan `benchmark`, serta larangan force-push.
