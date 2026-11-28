# Log Kerja — Adopsi IK dan Titik Kait Rig Humanoid

Tanggal: 2026-11-28
Cabang: `fondasi/tahap-4-character-system`
PR: #5

## Audit referensi NewMotion

Membaca implementasi aktual `rangka()`, `ik2()`, `POSE`, `poseGerak()`, `boneka()`, `KAIT`, dan `kaitDunia()` pada `mesin-video/papan/cerita.js`, serta modul Python `gerak.py`, `integrasi.py`, `kemampuan_tokoh.py`, dan `adapter_visual_tokoh.py`.

Temuan utama: `ik2()` memakai hukum cosinus untuk menentukan dua kandidat sendi, membatasi jarak target ke jangkauan dua ruas, lalu memilih sisi tekukan. `rangka()` menggunakan hasilnya untuk lutut dan titik pijak kaki. NewMotion menggambar sebagian anggota tubuh sebagai polyline; Video2d sudah memiliki hierarki node dan pivot eksplisit, sehingga algoritma IK diadaptasi ke struktur node tersebut, bukan menyalin geometri renderer JavaScript.

## Implementasi

- Menambahkan `characters/kinematics.py`: solver IK dua ruas, pemilihan tekukan melalui pole/bend direction, penjepitan target di luar jangkauan, dan konversi sudut dunia menjadi delta rotasi lokal rig.
- Menambahkan `characters/anchors.py`: transformasi titik affine dan kontrak lima titik kait tubuh. Titik kait memakai anchor lokal node dan mengikuti seluruh transformasi parent.
- Mengekspor API IK dan titik kait dari paket `video2d.characters`.
- Menambahkan tes untuk panjang ruas, arah tekukan, target di luar jangkauan, nilai finite, transformasi anchor, kelengkapan nama titik kait, dan konversi pose IK melalui simpul siku eksplisit.
- Menambahkan skrip lembar diagnostik enam panel yang membangun satu humanoid modular dan memanggil `render_scene()` backend Skia. Panel mencakup berdiri, mengangkat tangan, menjangkau, melangkah, rangka/pivot/titik kait, dan target IK.
- Menambahkan skrip diagnostik ke workflow CI dan mendokumentasikan hasil audit/adopsi.

## Batas adopsi

- Diadaptasi: hukum cosinus dan pembatasan jangkauan `ik2()`; node pivot eksplisit dan koordinat dunia Video2d tetap menjadi pemilik geometri.
- Ditunda: jadwal gerak, `poseGerak()` penuh, deteksi katalog kemampuan, dan adapter arahan visual karena menunggu Motion System/kontrak arahan.
- Tidak diadopsi: `KAIT` untuk benda, kostum, ekspresi wajah, dan sistem pengarah cerita. Titik kait tugas ini hanya anatomi tubuh.

## Verifikasi

Commit perubahan mendorong workflow CI pada cabang PR #5. Hasil akhir, jumlah tes, inspeksi visual, dan lokasi artefak dicatat pada bagian Verifikasi dan inspeksi visual di bawah.

PR tidak di-merge.


## Hasil verifikasi dan inspeksi visual

- Workflow PR #5 run **46149568754** pada commit `3ad7a10edaf528f9aaaefc3e2256b928c16caf14` berstatus sukses.
- Job `test`: **57 passed**. Ini mencakup tes aset, IK/titik kait, rig karakter, renderer, scene, dan validasi.
- Job `benchmark`: sukses. Langkah `Render lembar diagnostik rig, titik kait, dan IK melalui Skia` serta unggah artefak selesai.
- PNG `benchmark-output/character-rig-ik-sheet.png` dihasilkan dengan ukuran 1080×840. Skrip memeriksa bahwa anchor telapak tangan mencapai sasaran IK dan kedua anchor sole mencapai sasaran pijakan sebelum render.
- Inspeksi PNG final menunjukkan kepala/leher tersambung, pose berdiri dengan lengan rileks, pose angkat tangan dan jangkau berhasil, pose melangkah menampilkan satu kaki menopang dan satu kaki terangkat, serta panel rangka/pivot/titik kait/target IK terbaca.
- Artefak debug sementara mengungkap lintasan SVG torso dan kaki yang keluar dari viewBox sehingga menimbulkan piksel liar. Batas lintasan dikoreksi, frame mentah diperiksa kembali tanpa artefak, lalu keluaran debug sementara dihapus dari skrip.
- Ada satu run perantara gagal karena ekspektasi tes belum disesuaikan setelah margin 0,5 px diadopsi. Ekspektasi diperbaiki; run berikutnya lulus. Ada juga tes keunikan anchor yang kemudian ditambahkan dan tervalidasi pada run sukses 57 tes.

Artefak CI final: run `46148863546`, artifact ID `15264248972`.
PR #5 tetap terbuka, berstatus draft, dan tidak di-merge.
