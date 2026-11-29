# Log Kerja — Implementasi Awal Tahap 10 Audio System

Tanggal: 2026-11-29  
Cabang: `tahap-10-audio-system`  
Basis: `03eefe86dec3bec177ac5501bdfe255eaa250623`

## Hasil audit integrasi

- `ProjectTimeline` sudah menjadi sumber waktu tunggal dan memakai FPS integer serta pecahan eksak.
- `FrameSequence` menghasilkan frame secara lazy dan tidak perlu mengetahui sumber audio.
- `FFmpegEncoder` Tahap 8 secara eksplisit memakai `-an`; jalur itu dipertahankan untuk proyek tanpa audio.
- FFmpeg dan FFprobe tersedia di workflow CI; NumPy sudah menjadi dependensi proyek.

## Keputusan implementasi

Diterapkan rekomendasi kontrak: properti audio hanya untuk proyek 1.2.0; AAC-LC 48 kHz stereo; input mono/stereo; peak mix di atas full scale ditolak tanpa normalisasi otomatis.

## Perubahan

- Menambahkan `video2d.audio` untuk validasi runtime, dekode FFmpeg, resampling 48 kHz stereo, pemotongan sumber, penempatan frame, marker, mixing PCM float, dan deteksi peak.
- Menambahkan pemetaan frame absolut ke indeks sampel di pemilik waktu `ProjectTimeline`.
- Memperluas skema/validator untuk audio opsional proyek 1.2.0 tanpa mengubah perilaku 1.0.0/1.1.0.
- Memperluas `FFmpegEncoder` untuk menerima `AudioMix` opsional dan mem-mux AAC; tanpa audio tetap memakai `-an`.
- Menghubungkan AudioSystem ke CLI ekspor dan menambahkan tes pemetaan sampel, validasi, mixing, marker, path, peak, mux, serta identitas frame visual.
- Menyelaraskan kontrak JSON, arsitektur, aturan modul, roadmap, dan dokumen Tahap 10.

## Batas verifikasi

Belum ada klaim tes lokal. Verifikasi implementasi menunggu GitHub Actions pada cabang ini. Tes penerimaan wajib mencakup jumlah sampel target, FFprobe, kompatibilitas proyek lama, dan byte RGBA yang sama antara ekspor dengan/tanpa audio.

## Koreksi dan perluasan verifikasi

Run CI pertama PR #32: benchmark lulus; 271 tes lulus dan 3 tes baru gagal. Pemeriksaan log menunjukkan:
- Tes batas sampel meminta frame 24 dari Timeline yang hanya berdurasi 10 frame; durasi fixture tes diperbaiki menjadi 24 frame.
- FFmpeg melakukan upmix mono dengan atenuasi bawaan sekitar 3 dB. Implementasi kini memakai filter pan eksplisit untuk menduplikasi kanal mono ke kiri/kanan pada level yang sama, sesuai kontrak. Ini juga membuat pengujian peak di atas full scale benar-benar menguji kondisi yang dimaksud.

Run CI berikutnya pada commit koreksi: seluruh 274 tes lulus. Ditambahkan pengujian tambahan untuk input 44.100 Hz yang di-resample ke 48.000 Hz, padding sumber pendek, dan trimming sumber panjang. Hasil CI untuk commit yang memuat tes tambahan ini masih menunggu.

## Penyelarasan pemetaan dan durasi AAC

Konversi detik-ke-sampel untuk batas potongan sumber dan marker kini memakai `ProjectTimeline.seconds_to_sample`, sehingga seluruh pemetaan waktu proyek/sumber melewati pemilik konversi yang sama.

Uji mux diperketat: selain codec, kanal, sample rate, dan jumlah frame video, tes memeriksa `duration_ts × time_base` serta jumlah PCM hasil decode yang dibatasi pada durasi Timeline. AAC dapat memiliki sampel priming/padding saat didekode tanpa batas; sampel tersebut bukan durasi program dan tidak boleh dibandingkan mentah terhadap target.

## Sinkronisasi dokumentasi dan validasi numerik

Dokumen Tahap 8 kini menjelaskan bahwa perilaku tanpa audio tetap menjadi default, sementara Tahap 10 memperluas encoder dengan `AudioMix` opsional. Tes validator juga mencakup gain negatif, NaN, dan Infinity.

Sinyal audio uji dibuat secara sintetis saat tes berjalan; tidak memakai rekaman pihak ketiga. Catatan fixture dan dedikasi CC0 1.0 disediakan pada `tests/fixtures/audio/`.

## Verifikasi final di main

PR #32 berhasil digabung dengan squash pada commit `c9344bd5773e81f0c3671c3af8ff6f184b5abdf7`. CI pasca-merge main run #1081 (`46230494000`) sukses untuk `test` dan `benchmark`. Pada commit PR terakhir, 279 tes lulus dan kedua job CI sukses.

Tes pemetaan frame-ke-sampel diperluas untuk seluruh FPS kontrak: 24, 25, 30, 48, 50, dan 60, pada sample rate 44.100 serta 48.000 Hz. Perubahan pengujian dan penyelarasan status roadmap ini merupakan penutupan dokumentasi/verifikasi, bukan perubahan runtime.

## Status roadmap final

PR #33 memperluas uji pemetaan sampel ke seluruh FPS kontrak. CI pasca-merge dokumentasi/tes pada main run #1085 (`46230685302`) sukses dengan 285 tes dan benchmark. Status Tahap 10 pada roadmap kini menandai seluruh kriteria penerimaan sebagai terpenuhi.

## Audit kompatibilitas lanjutan setelah merge

Audit pasca-merge menemukan bahwa skema JSON 1.2.0 mempertahankan properti `motions`, tetapi pemeriksaan versi di validator runtime masih hanya mengizinkan gerakan pada 1.1.0. Ini membuat kombinasi audio + motion pada 1.2.0 ditolak meskipun skema menerimanya. Koreksi mengizinkan `motions` pada 1.1.0 dan 1.2.0, menambahkan tes gabungan, serta menyelaraskan paragraf kompatibilitas dokumen. Koreksi dikirim sebagai PR terpisah agar bug kompatibilitas tidak tertutup oleh status CI Tahap 10 sebelumnya.
