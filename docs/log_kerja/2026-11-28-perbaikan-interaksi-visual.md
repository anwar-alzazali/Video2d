# Log Perbaikan Interaksi Visual Universal Anchor — 28 November 2026

## Temuan
- Gambar memegang cangkir sebelumnya hanya mempertemukan koordinat tangan dan pegangan; lengan lurus dan posisi cangkir membuat pose terbaca seperti memeluk.
- Skenario duduk hanya menguji panggul, punggung, dan kaki. Belum ada pasangan kontak belakang lutut dengan tepi depan dudukan.

## Perbaikan
- Pose contoh memegang cangkir diubah menjadi lengan menekuk dengan siku turun, pergelangan menuju pegangan, telapak dan jari divisualkan mengitari pegangan. Cangkir ditempatkan di sisi luar tangan, tidak di depan badan.
- Anchor genggaman diselaraskan dengan pusat pegangan cangkir pada sisi yang menghadap tangan.
- Ditambahkan anchor generik `belakang-lutut-kiri` pada karakter dan `tepi-depan-dudukan` pada kursi, serta pasangan interaksi dan garis tepi kursi pada bukti.
- Pengujian sidecar lintas aset diperluas dari 7 menjadi 8 pasangan.

## Batas klaim
Bukti tetap berupa ilustrasi Skia dan validasi pasangan anchor dari sidecar/SceneInstance. Ini belum merupakan solver pose otomatis, simulasi tekanan kontak, atau validasi geometri SVG produksi.
