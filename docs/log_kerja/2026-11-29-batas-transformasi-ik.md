# Log kerja — Batas transformasi IK dua ruas

Tanggal: 2026-11-29

## Verifikasi cabang induk

PR #9 pada commit cdc8f81ee05cc978502ca5aff662344687025f54 lulus CI run 46196978310:
- test: sukses
- benchmark: sukses

Run sebelumnya gagal karena dua fixture render karakter belum menyatakan geometry.width/height. Fixture diperbarui agar bounds sama dengan dimensi citra; kontrak produksi tidak dilonggarkan.

## Temuan audit berikutnya

pose_delta_for_limb mengonversi sudut dunia ke sudut lokal dengan mengurangkan orientasi parent. Cara ini valid untuk parent yang merupakan transformasi rotasi dan skala seragam. Pada parent dengan skala non-uniform atau shear, arah sumbu lokal tidak lagi sekadar penjumlahan sudut; delta rotasi saja tidak dapat menjamin target IK.

## Perubahan

- characters/kinematics.py: periksa kolom matriks parent; tolak skala non-uniform/shear dengan KinematicsError yang menjelaskan batas dukungan.
- tests/test_kinematics.py: uji parent non-uniform ditolak dan parent skala seragam diterima.
- docs/TAHAP_4_CHARACTER_SYSTEM.md: dokumentasikan batas matematis dan satuan panjang ruas.

## Verifikasi

- CI induk PR #9: test dan benchmark sukses.
- CI cabang ini: menunggu.
- Tidak ada visual sintetis yang dibuat.
- Bukti visual aset sumber aktual masih tertunda.

## Status

Cabang ini bertumpuk di atas PR #9. Belum di-merge. Tahap 4 tetap BELUM LULUS.
