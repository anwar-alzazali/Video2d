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
