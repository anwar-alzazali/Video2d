# Log Kerja — Perbaikan Visual Character System

- **Tanggal:** 2026-11-28
- **Repositori:** `anwar-alzazali/Video2d`
- **Cabang:** `fondasi/tahap-4-character-system`
- **PR:** #5 (tetap draft, belum di-merge)

## Audit awal

Fixture lama membuat semua SVG dalam kanvas 96×96 dan hanya merender tiga gambar. Bentuk kepala/badan sangat sederhana, lengan dan kaki tidak memiliki rantai sendi lengkap, dan tidak ada relasi anchor parent-child. Rig memvalidasi bounds anchor individual, tetapi belum memeriksa apakah dua anchor sambungan berimpit setelah transformasi dunia.

## Perubahan

- Menambahkan daftar sambungan internal pada CharacterDefinition tanpa mengubah JSON proyek publik 1.0.0.
- CharacterRig memvalidasi keberadaan node dan anchor, hubungan parent langsung, serta jarak anchor dalam ruang dunia (toleransi 0,01 px) pada setiap evaluasi pose.
- Menambahkan tes sambungan valid, celah anchor, anchor yang tidak dikenal, dan kestabilan sambungan saat child berotasi.
- Mengganti fixture SVG seragam dengan geometri intrinsik dan viewBox khusus untuk torso, kepala, wajah, bahu, segmen lengan, telapak, jari, paha, betis, dan sepatu.
- Menambah sepuluh pose render pada resolusi 480×480.
- Memperbarui dokumentasi Tahap 4.

## Batas yang belum boleh dianggap selesai

- Lima ekspresi telah dirender sebagai artefak terpisah dengan mengganti aset mulut modular. API ekspresi runtime tetap belum tersedia.
- Struktur jari fixture masih merupakan bentuk awal; artikulasi ruas belum membuktikan gerak mengepal dan rentang pose yang baik secara visual.
- Pemeriksaan gambar sepuluh pose pada ukuran aktual masih menunggu artefak Actions dari commit terbaru.
- Tes penggunaan ulang definisi karakter yang sama pada dua adegan telah ditambahkan. Pengujian visual otomatis terhadap celah/occlusion belum lengkap.

## Verifikasi

- CI sebelumnya menemukan kesalahan penempatan anchor pada fixture; koordinat siku dan pergelangan dikoreksi berdasarkan hasil evaluasi dunia, bukan dengan mengendurkan validasi.
- Run terbaru pada saat log dibuat masih berjalan. Hasil akhir pytest, render sepuluh pose, dan inspeksi visual harus dicatat setelah artefak tersedia.

## Keputusan

PR #5 tetap terbuka. CI hijau saja tidak cukup untuk penerimaan visual. Tidak ada perubahan pada backend Skia, schema proyek publik, Scene System, Asset System, Motion System, atau encoder.

## Inspeksi visual artefak

Artefak commit `ac61b3b` memuat sepuluh pose dan lima ekspresi. Pada lembar kontak 480×480, siluet dasar sudah terbaca dan ekspresi mulut dapat dibedakan. Namun pose mengepal/menunjuk masih belum cukup meyakinkan sebagai gestur tangan yang presisi, dan pose duduk/ekstrem masih tampak mekanis. Karena itu penerimaan visual final belum diberikan. Revisi berikutnya menegaskan tekukan jari pada pose mengepal/menunjuk dan CI terbaru harus memverifikasi ulang seluruh lembar.


## Audit lanjutan setelah inspeksi lembar kontak

Inspeksi PNG memperlihatkan beberapa relasi visual penting belum tercatat sebagai `connections`, meskipun hierarki parent-child sudah ada. Fixture kini mendaftarkan sambungan torso–bahu, bahu–lengan atas, telapak–empat jari, jari proksimal–distal, telapak–ibu jari, torso–pinggul, dan pergelangan kaki–sepatu. Posisi ruas distal diselaraskan dengan anchor ujung ruas proksimal.

Dua tes tambahan memastikan daftar sambungan benar-benar dimuat dari definisi karakter dan menolak koneksi yang melompati parent langsung. CI pada commit sebelumnya hijau, tetapi perubahan ini memerlukan run baru dan render ulang; belum ada klaim lulus sampai artefak baru diperiksa.
