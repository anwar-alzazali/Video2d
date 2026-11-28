# Log kerja — Audit IK dan geometri aset rig

Tanggal: 2026-11-29

## Dasar audit

CI PR #8 pada run 46196470834 selesai sukses untuk job test dan benchmark. Audit berikutnya memeriksa solver IK, validasi aset rig, adapter anchor karakter, dan jalur render Skia.

## Temuan

1. Pada target IK yang tepat berimpit dengan root, solver lama mengganti vektor target dengan vektor pole lalu menghitung cross product pole terhadap dirinya sendiri. Nilainya nol, sehingga sisi tekukan selalu jatuh ke fallback positif dan pole tidak benar-benar menentukan arah tekukan.
2. Renderer rig menggambar aset bagian tanpa mencocokkan geometry.width/height node dengan dimensi citra hasil decode. Akibatnya, anchor/pivot yang memakai koordinat lokal berbeda dapat meleset terhadap gambar.
3. validate_assets hanya memeriksa jenis aset dan belum mewajibkan bounds lokal untuk node visual.

## Perubahan

- characters/kinematics.py: penanganan degenerat target-root; garis target bantu tegak lurus pole sehingga arah tekukan mengikuti sisi pole. Pole yang juga berada di root memakai bend_direction. Pole non-finite tetap ditolak.
- characters/rig.py: node visual wajib memiliki bounds; bounds dibandingkan dengan metadata geometri sidecar; helper validasi ukuran citra aktual ditambahkan.
- rendering/skia_backend.py: setiap citra node rig diperiksa terhadap bounds node setelah dekode dan sebelum dirender.
- tests/test_kinematics.py: regresi pole pada target-root, pole berimpit root, input pole non-finite, bounds hilang, dan dimensi citra cocok/tidak cocok.
- docs/TAHAP_4_CHARACTER_SYSTEM.md: temuan dan perubahan didokumentasikan.

## Verifikasi

- CI induk PR #8 run 46196470834: test sukses dan benchmark sukses.
- Perubahan cabang ini: CI baru belum tersedia saat log ditulis.
- Tidak membuat aset gambar, karakter humanoid, properti, atau geometri sintetis.
- Belum ada bukti visual aktual karena aset sumber independen belum tersedia.

## Status

PR ini bertumpuk di atas PR #8. Tidak ada merge. Tahap 4 tetap BELUM LULUS sampai CI cabang ini lulus, audit kontrak rig/IK/renderer diselesaikan, dan aset sumber independen beserta sidecar aktual tersedia untuk bukti render produksi.
