# Log kerja — Butir D baseline Character System

Tanggal: 2026-11-29

## Perubahan

- Menyalin folder `aset_uji/` dari arsip pengguna: enam SVG karakter, satu SVG
  bangku, `CATATAN_PERANCANG.md`, dan `LICENSE.txt` CC0 1.0. SVG tidak diedit.
- Membuat sidecar terpisah untuk setiap SVG setelah membaca dimensi kanvas dan
  mengukur titik pada geometri sumber.
- Mencatat selisih kepala: titik dasar/leher aktual pada SVG berada di y=70,
  sedangkan catatan perancang awal menyebut y=64 (selisih 6 px). Sidecar memakai
  hasil ukur SVG; tidak ada koreksi pada sumber.
- Mengoreksi satu baris pada `CATATAN_PERANCANG.md`: dasar leher y=70 dan
  tengah leher y=64.
- Menambah tes integrasi yang memuat sidecar melalui AssetRegistry, membuat
  SceneInstance, memvalidasi kontak panggul badan–permukaan bangku, dan
  merender seluruh komposisi melalui render_scene().
- Menandai folder sebagai aset uji, bukan aset produksi.

## Validasi

- Pengukuran berkas: tujuh ukuran SVG cocok dengan dimensi kanvas pada catatan.
- CI PR #15, run **46210075615** (workflow **CI**): job `test` dan
  `benchmark` sama-sama berhasil; langkah pengujian pytest selesai dengan
  status sukses.

## Batas

Tidak ada perubahan renderer, fitur produksi, atau aset di luar arsip pengguna.
