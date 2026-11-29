# Log kerja — Butir D baseline Character System

Tanggal: 2026-11-29

## Perubahan

- Menyalin folder `aset_uji/` dari arsip pengguna: enam SVG karakter, satu SVG
  bangku, `CATATAN_PERANCANG.md`, dan `LICENSE.txt` CC0 1.0. SVG tidak diedit.
- Membuat sidecar terpisah untuk setiap SVG setelah membaca dimensi kanvas dan
  mengukur titik pada geometri sumber.
- Mencatat selisih kepala: titik dasar/leher aktual pada SVG berada di y=70,
  sedangkan catatan perancang menyebut y=64 (selisih 6 px). Sidecar memakai
  hasil ukur SVG; tidak ada koreksi pada sumber.
- Menambah tes integrasi yang memuat sidecar melalui AssetRegistry, membuat
  SceneInstance, memvalidasi kontak panggul badan–permukaan bangku, dan
  merender seluruh komposisi melalui render_scene().
- Menandai folder sebagai aset uji, bukan aset produksi.

## Validasi

- Pengukuran berkas: tujuh ukuran SVG cocok dengan dimensi kanvas pada catatan.
- Pengujian lokal: belum dijalankan pada lingkungan lokal sesi ini.
- CI: menunggu workflow pada PR D.

## Batas

Tidak ada perubahan renderer, fitur produksi, atau aset di luar arsip pengguna.
