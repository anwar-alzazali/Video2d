# Log kerja — Baseline teknis Character System

Tanggal: 2026-11-29

## Keputusan ruang lingkup

Target pekerjaan adalah membangun baseline perangkat lunak sampai Character System, bukan menyelesaikan seluruh pipeline produksi video. Aset produksi eksternal dan audit kualitas seni menjadi tahap validasi terpisah. Fixture matematis hanya membuktikan kontrak dan perilaku engine; tidak boleh disebut aset produksi.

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
| #10 | Batas transformasi IK dua ruas | Merged |

## Penanganan looping cabang

Cabang-cabang lama yang menyimpang jauh dari main diselaraskan dengan mempertahankan hanya delta file yang benar-benar berubah terhadap tahap induk. Riwayat duplikat tidak dibawa ke main. PR #1–#10 digabung berurutan dengan merge commit. Tidak ada PR terbuka tersisa dalam rantai baseline ini.

## Gerbang teknis yang dipenuhi

- Validasi struktur karakter, node root/parent, siklus, konektivitas, dan nilai finite.
- Transformasi lokal/dunia, parent-child, pivot, skala, dan urutan gambar deterministik.
- Pose immutable dan evaluasi deterministik.
- Anchor karakter dan Universal Anchor memakai matriks node/instance yang sama dengan jalur renderer.
- Validasi bounds metadata sidecar terhadap dimensi citra aktual.
- IK dua ruas mencakup target terjangkau/tidak terjangkau, target berimpit root, pole degenerat/non-finite, dan arah tekukan.
- Adapter IK menolak skala non-uniform/shear yang tidak dapat direpresentasikan oleh delta rotasi lokal saja.
- CI main pasca-merge: run 46200016284, job test dan benchmark sukses.

## Yang ditunda

- Aset karakter/properti/lingkungan produksi dan inspeksi kualitas ilustrasi.
- Bukti kontak visual lintas aset sumber independen.
- Motion System, kamera, timeline, audio, dan ekspor video.

## SHA baseline

Commit baseline kode: `4f218d9a3329cd9de4d25dd3d4a34915d580af0f`.

Status: **BASELINE TEKNIS CHARACTER SYSTEM STABIL**. Pekerjaan berikutnya dapat bercabang dari main setelah commit pencatatan status ini dan CI dokumentasi pasca-commit lulus.

CI dokumentasi: perubahan pencatatan status ini berada pada commit main setelah commit baseline kode di atas. Status akhir baru ditetapkan setelah workflow CI pada head main terbaru lulus.
