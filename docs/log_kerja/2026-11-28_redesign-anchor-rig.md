# Log Kerja — Redesign Anchor dan Rig Karakter

Tanggal: 2026-11-28
Cabang: `fondasi/tahap-4-character-system`
PR: #5

## Perubahan yang dikerjakan

- Menambahkan metadata geometri opsional per node: `width`, `height`, dan anchor bernama pada ruang lokal.
- Menambahkan validasi load-time untuk pasangan bounds, ukuran positif/finite, nama anchor, koordinat anchor, dan pivot.
- Pivot di luar bounds ditolak kecuali `allow_external_pivot: true` disertai alasan.
- Mengubah pengurutan hasil evaluasi: `draw_order` kini berperan sebagai urutan gambar global; kedalaman hierarki hanya metadata transformasi.
- Menambahkan pengujian validasi metadata dan urutan gambar global.

## Kompatibilitas dan batasan saat ini

- Metadata geometri tetap opsional agar definisi karakter lama 1.0.0 tetap dapat dimuat selama migrasi.
- Node yang belum memiliki metadata geometri belum memperoleh validasi bounds/anchor. Fixture baru harus mengisi metadata untuk seluruh node visual.
- Referensi sambungan antar-node (node/anchor sumber ke node/anchor tujuan) belum diterapkan.
- Fixture visual lama belum diganti dengan rig anatomi bersegmen dan belum menyediakan enam pose ekstrem.
- `draw_order` dipertahankan sebagai nama field lama demi kompatibilitas; semantiknya adalah urutan global, bukan urutan berdasarkan depth.

## Verifikasi

- Pengujian baru telah ditambahkan pada `tests/test_characters.py`.
- CI untuk commit perubahan ini belum terkonfirmasi saat log dibuat.
- Lulus CI tidak dianggap sebagai penerimaan visual; artefak enam pose tetap harus diperiksa.

## Langkah berikutnya

1. Tambahkan kontrak sambungan anchor dan validasi referensinya saat load.
2. Bangun ulang fixture dengan viewBox rapat, segmen bahu/lengan atas/siku/lengan bawah/pergelangan/telapak, serta ruas jari yang overlap.
3. Tambahkan enam kategori pose ekstrem dan artefak CI.
4. Jalankan CI, periksa hasil visual, lalu audit ulang PR #5 dan PR dasar #4.
5. Jangan merge otomatis.
