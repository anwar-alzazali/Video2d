# Log kerja — Baseline teknis Character System

Tanggal: 2026-11-29

## Keputusan ruang lingkup

Target sesi adalah membangun baseline perangkat lunak sampai Character System, bukan menyelesaikan seluruh pipeline produksi video. Aset produksi eksternal dan audit kualitas seni ditunda sebagai tahap validasi terpisah. Fixture matematis hanya membuktikan kontrak dan perilaku engine; tidak boleh disebut aset produksi.

## Hasil integrasi PR

| PR | Cakupan | Status |
|---|---|---|
| #1 | Fondasi arsitektur dan workflow CI | Merged |
| #2 | JSON Schema, validator, CLI, tes | Merged |
| #3 | Prototipe renderer Hybrid 2D | Merged |
| #4 | Scene System dan Asset Registry | Merged |
| #5 | Character System, rig, pose, renderer Skia | Merged |
| #6 | Anchor multi-node dengan matriks dunia per node | Merged |
| #7 | Koreksi pivot, bounds, penghapusan bukti sintetis | Merged |
| #8 | Validasi dimensi citra dan metadata pivot | Merged |
| #9 | IK degenerat dan validasi geometri rig | Merged |
| #10 | Batas transformasi IK dua ruas | Menunggu CI final dan merge |

## Penanganan looping cabang

Rantai PR lama memiliki cabang yang menyimpang jauh dari main, termasuk ratusan commit historis yang bukan perubahan PR aktif. Cabang #2, #3, #6, #7, #8, dan #9 diselaraskan dengan mempertahankan hanya delta file yang benar-benar berubah terhadap tahap induk. Riwayat duplikat tidak dibawa ke main. Semua merge dilakukan berurutan dan menggunakan merge commit.

## Gerbang baseline teknis

- Validasi struktur karakter, node root/parent, siklus, konektivitas, dan nilai finite.
- Transformasi lokal/dunia, parent-child, pivot, skala, dan urutan gambar deterministik.
- Pose immutable dan evaluasi deterministik.
- Anchor karakter dan Universal Anchor memakai matriks node/instance yang sama dengan jalur renderer.
- Validasi bounds metadata sidecar terhadap dimensi citra aktual.
- IK dua ruas mencakup target terjangkau/tidak terjangkau, target berimpit root, pole degenerat/non-finite, dan arah tekukan.
- Adapter IK menolak skala non-uniform/shear yang tidak dapat direpresentasikan oleh delta rotasi lokal saja.
- Tes dan benchmark harus sukses pada head terakhir; tidak ada tes dilemahkan.

## Yang ditunda

- Aset karakter/properti/lingkungan produksi dan inspeksi kualitas ilustrasi.
- Bukti kontak visual lintas aset sumber independen.
- Motion System, kamera, timeline, audio, dan ekspor video.

## Status pada saat log diperbarui

PR #1–#9 sudah digabung. PR #10 sedang difinalisasi. Baseline belum diumumkan sampai PR #10 masuk main dan CI main pasca-merge sukses. SHA baseline akan dicatat setelah gerbang itu lulus.
