# Kontrak dan Desain Tahap 10 — Audio System

Status: IMPLEMENTASI SELESAI DAN TERVERIFIKASI DI MAIN melalui PR #32 dan finalisasi tes/dokumen PR #33. CI main run #1085 (`46230685302`) sukses: 285 tes dan job `benchmark` lulus.  
Versi dokumen: 1.0.0.

## 1. Tujuan dan batas

Audio System menambahkan stream audio pada ekspor MP4 tanpa mengubah sumber waktu visual. Timeline tetap menjadi satu-satunya sumber waktu proyek; FrameSequence tetap menentukan urutan dan jumlah frame. Audio System memvalidasi berkas, rentang sumber, penempatan, gain, marker, sinkronisasi sampel, dan hasil mixing. FFmpeg menangani encoding/muxing pada batas ekspor.

Timeline memiliki urutan adegan, FPS, rentang frame global/lokal, dan konversi frame/detik. Audio System tidak menggambar, mengevaluasi gerakan, mengubah durasi adegan, atau membuat jam proyek kedua. Renderer dan FrameSequence tidak boleh bergantung pada panjang audio.

Engine hanya menerima berkas audio lokal dan metadata waktunya. Tidak ada akses jaringan, LLM, pemanggilan layanan suara, pemrosesan genre, atau keputusan narasi saat render. Berkas yang dibuat di luar engine diperlakukan sebagai sumber biasa; ElevenLabs hanya contoh penyedia eksternal non-normatif, bukan ketergantungan atau format khusus.

## 2. Model sumber audio

Satu sumber adalah berkas lokal yang dirujuk relatif terhadap root proyek. Path harus tetap berada di dalam root proyek, dapat dibaca, dan bukan URL, stream jaringan, atau perangkat input.

Informasi konseptual minimum per sumber:

| Properti | Kontrak |
|---|---|
| ID sumber | Unik dalam proyek; menjadi referensi track dan marker |
| Path | Path relatif terhadap root proyek |
| Rentang sumber | `source_in_seconds` inklusif, `source_out_seconds` eksklusif |
| Penempatan | `start_frame` absolut pada Timeline |
| Gain | Pengali amplitudo linear, finite, >= 0; nilai bawaan 1,0 |
| Marker | Daftar penanda waktu opsional relatif terhadap awal berkas |

Sample rate, jumlah kanal, codec, dan durasi aktual dibaca dari berkas, bukan dipercaya dari metadata spesifikasi. Rentang sumber memakai interval setengah terbuka `[source_in_seconds, source_out_seconds)`; awal >= 0, akhir > awal, dan akhir tidak melebihi durasi sumber yang terdeteksi. Durasi potongan adalah selisih kedua batas. Tidak ada time-stretch atau perubahan kecepatan pada iterasi pertama.

Penempatan dimulai pada `Timeline.frame_to_seconds(start_frame)`. Waktu akhir proyek adalah waktu mulai ditambah durasi potongan sumber. Rentang proyek audio juga setengah terbuka. Rentang boleh melewati batas video; aturan pemotongan/pengisian pada Bagian 5 berlaku. Offset negatif ditolak pada iterasi pertama. Setiap track dihitung langsung dari frame awal absolut, bukan dari akumulasi durasi track sebelumnya.

Gain adalah pengali linear, bukan desibel: 1,0 mempertahankan amplitudo, 0,5 menjadi setengah, 0,0 membisukan. Gain diterapkan satu kali per sumber sebelum penjumlahan. Nilai NaN, tak hingga, atau negatif ditolak. Tidak ada gain otomatis atau kompensasi berdasarkan isi audio.

## 3. Cue dan marker generik

Marker adalah metadata waktu pada sumber; marker tidak memodifikasi audio dan tidak memicu perilaku engine. Setiap marker memuat ID unik dalam sumber, `source_time_seconds` relatif terhadap awal berkas, `kind` generik (misalnya `word_start`, `word_end`, `cue`, `event`), dan `label` opsional.

Waktu marker harus finite, >= 0, dan berada dalam durasi sumber. Marker di luar potongan boleh tetap tersimpan sebagai metadata sumber, tetapi tidak diproyeksikan ke rentang proyek aktif. Marker di dalam potongan dipetakan dengan:

`project_marker_time = project_start_seconds + (source_time_seconds - source_in_seconds)`

Marker tidak boleh menggeser frame visual, mengubah durasi adegan, atau mengubah FPS. Urutan marker menurut waktu sumber; ID membedakan marker pada waktu yang sama. Tidak ada properti wajib yang khusus penyedia.

## 4. Sinkronisasi Timeline dan konversi sampel

### 4.1 Sumber waktu dan pembulatan

Semua waktu proyek diturunkan dari frame absolut Timeline. Dilarang membuat jam proyek sendiri, menambah delta durasi frame berulang, atau menggunakan waktu dinding.

Gunakan rasio eksak:

- Waktu frame: `t = frame / fps`.
- Batas sampel pada frame absolut: `sample_index = round_half_up(frame × sample_rate / fps)`.
- Batas akhir video untuk `N` frame: `target_samples = round_half_up(N × sample_rate / fps)`.

`round_half_up` berarti pecahan tepat 0,5 dibulatkan menjauhi nol. Karena frame dan jumlah sampel tidak negatif, ini berarti integer terdekat dengan tie ke atas. Hitung dari frame absolut; jangan membulatkan sampel-per-frame lalu menjumlahkan hasilnya.

Konversi frame/detik tetap milik Timeline. Pemetaan batas frame ke indeks sampel dilakukan melalui satu fungsi konversi terpusat pada integrasi Timeline–Audio. Semua track dan marker menggunakan fungsi yang sama. Marker di antara batas frame dipetakan satu kali dari waktu proyek absolut ke sampel dengan half-up yang sama. Waktu desimal dibaca sebagai desimal eksak sebelum pemetaan.

### 4.2 Contoh hitungan

Pada 30 FPS, satu frame = 1/30 detik.

| Sample rate | Sampel/frame | Sampel pada frame 30 | Durasi 30 frame |
|---:|---:|---:|---:|
| 44.100 Hz | 44.100 / 30 = 1.470 | 44.100 | 1 detik |
| 48.000 Hz | 48.000 / 30 = 1.600 | 48.000 | 1 detik |

Jika sumber mulai pada frame 15, waktu mulai = 15/30 = 0,5 detik. Batas sampel = 22.050 pada 44.100 Hz atau 24.000 pada 48.000 Hz. Nilai dihitung langsung dari frame 15.

Rasio pecahan memperlihatkan mengapa akumulasi dilarang: pada 24 FPS dan 44.100 Hz, batas absolut frame 1, 2, 3 adalah 1.838, 3.675, 5.513 sampel. Selisih per frame menjadi 1.838, 1.837, 1.838. Ini benar karena setiap batas dihitung dari frame absolut; menambah 1.838 sampel untuk setiap frame akan menimbulkan drift.

### 4.3 Akurasi

Batas video adalah tepat `total_frames / fps`. Jumlah sampel output ditentukan oleh rumus target di atas. Kesalahan kuantisasi satu batas waktu maksimal setengah sampel sebelum pembulatan. Timestamp audio dalam MP4 dapat mengikuti time base stream/container. Verifikasi memeriksa `duration_ts × time_base` terhadap durasi target dan menghitung sampel hasil decode yang dibatasi pada durasi tersebut. Dekode AAC tanpa batas dapat memuat sampel priming/padding codec di luar rentang program; sampel itu tidak dihitung sebagai durasi program. Selisih timestamp program yang diterima maksimal satu sampel keluaran. Frame visual tetap tepat `Timeline.total_frames`.

## 5. Aturan durasi

Durasi video selalu milik Timeline; audio tidak memperpanjang atau mempersingkat video.

- Audio lebih panjang: potong hasil mix tepat pada batas sampel target video.
- Audio lebih pendek: isi sisa durasi dengan keheningan digital hingga jumlah sampel target.
- Beberapa sumber berbeda durasi: tiap sumber berhenti pada akhir rentangnya; mix berlanjut selama masih ada sumber aktif, lalu hasil akhir dipotong/diisi hingga batas video.
- Track yang mulai di tengah video memberi hening sebelum sampel awalnya; track lain tetap berjalan.
- Track yang melewati akhir video hanya menyumbang bagian di dalam rentang video.
- Tanpa sumber audio: ekspor tetap menghasilkan MP4 tanpa stream audio, seperti Tahap 8.

Hal visual yang tidak boleh berubah: FPS, `total_frames`, urutan/batas adegan Timeline, pemetaan frame global ke frame lokal, urutan iterasi FrameSequence, byte RGBA setiap frame, dimensi, dan metadata video. Penambahan audio tidak boleh mengubah satu pun nilai tersebut.

## 6. Mixing minimum dan batas iterasi pertama

Wajib: beberapa sumber dengan rentang tumpang tindih; gain linear per sumber sebelum penjumlahan; penempatan sesuai Timeline; satu hasil mix untuk satu stream audio MP4; konversi format teknis input sebelum mixing; hening pada bagian tanpa sumber; trimming/padding akhir sesuai durasi video; galat eksplisit untuk sumber, rentang, metadata, atau gain tidak valid.

Rekomendasi internal: mixing floating-point agar penjumlahan tidak terkuantisasi ke integer pada setiap langkah. Jika hasil penjumlahan melewati full scale, gagalkan ekspor dengan galat yang jelas, bukan clipping diam-diam atau perubahan gain otomatis.

Tidak termasuk: ducking/side-chain, normalisasi loudness LUFS atau peak otomatis, limiter, compressor, equalizer, reverb, echo, fade otomatis, pan, multikanal, time-stretch, pitch-shift, sinkronisasi berbasis pengenalan isi, dan pengeditan gelombang suara. Alasan: iterasi pertama harus membuktikan penempatan, mixing transparan, dan mux deterministik sebelum menambah pemrosesan dinamis dan state tambahan. Sumber yang sudah diproses dapat disiapkan di luar engine.

Rekomendasi keluaran: satu stream AAC-LC, 48.000 Hz, stereo di MP4. Sumber mono diduplikasi ke kanal kiri/kanan dengan level sama; stereo dipertahankan; sumber lebih dari dua kanal ditolak. Sample rate input yang berbeda di-resample sebelum mixing. AAC-LC dipilih untuk kompatibilitas MP4 dan ukuran berkas; 48 kHz umum pada alur video dan menghasilkan rasio sampel/frame bulat untuk FPS Timeline 24, 25, 30, 48, 50, 60. Ini rekomendasi, bukan klaim bahwa semua berkas sumber harus 48 kHz.

## 7. Kompatibilitas dan versi

Proyek JSON 1.0.0 dan 1.1.0 tetap valid dan berperilaku sama. Tanpa properti audio, ekspor tidak membuat stream audio kosong dan mempertahankan perilaku Tahap 8.

Properti audio merupakan properti opsional. Jika ada, ia hanya mendeskripsikan sumber, penempatan, rentang, gain, dan marker generik. Tidak ada instruksi penyedia atau perilaku genre.

Properti audio diperkenalkan secara opsional pada proyek 1.2.0. Versi 1.0.0 tetap tidak menerima `motions` atau `audio`; versi 1.1.0 menerima `motions` tetapi tidak menerima `audio`; versi 1.2.0 mempertahankan `motions` dan menerima `audio` opsional. Proyek lama tanpa properti audio tetap valid dan mengikuti jalur ekspor tanpa stream audio. Versi dokumen kontrak Audio System (1.0.0) berbeda dari versi proyek JSON. Perubahan semantik audio yang tidak kompatibel memerlukan versi kontrak/proyek baru; penambahan opsional kompatibel memakai versi minor berikutnya.

Implementasi Tahap 10 telah memperbarui JSON Schema Draft 2020-12 dan validator untuk menerima properti `audio` hanya pada proyek 1.2.0. Tidak ada migrasi otomatis: berkas proyek lama tetap menggunakan versi dan struktur aslinya. Validator runtime juga harus mempertahankan kemampuan `motions` pada versi 1.2.0, karena versi tersebut merupakan kelanjutan kompatibel dari kontrak 1.1.0.

### 7.1 Bentuk data proyek 1.2.0

Bentuk eksternal yang dipakai implementasi awal:

```json
{
  "version": "1.2.0",
  "audio": {
    "sources": [
      {
        "id": "narasi_utama",
        "path": "audio/narasi.wav",
        "source_in_seconds": 0,
        "source_out_seconds": 12.5,
        "start_frame": 30,
        "gain": 0.8,
        "markers": [
          {
            "id": "kata_001",
            "source_time_seconds": 1.25,
            "kind": "word_start",
            "label": "kata pertama"
          }
        ]
      }
    ]
  }
}
```

Properti `audio` berada pada tingkat atas proyek dan opsional pada versi 1.2.0. `audio.sources` adalah daftar sumber lokal. `path` relatif terhadap root proyek; `source_in_seconds` inklusif; `source_out_seconds` eksklusif; `start_frame` absolut pada Timeline; `gain` adalah pengali amplitudo linear; `markers` opsional. Properti audio ditolak pada versi 1.0.0 dan 1.1.0. Proyek lama tanpa audio tetap memakai jalur ekspor lama.

### 7.2 Keputusan implementasi awal

Untuk iterasi pertama, rekomendasi pada tabel keputusan diterapkan: AAC-LC 48 kHz stereo; sumber mono/stereo (mono diduplikasi); versi proyek 1.2.0; dan ekspor ditolak bila peak sampel mix melewati ±1,0. Keputusan ini tidak menambahkan normalisasi, limiter, atau pemrosesan dinamis.

## 8. Rencana verifikasi implementasi

Daftar ini adalah kriteria penerimaan; hasil implementasi dan CI terbaru dicatat pada log kerja Tahap 10.

### Durasi dan batas
- Uji audio lebih pendek, sama panjang, dan lebih panjang daripada video.
- Uji beberapa sumber tumpang tindih dan sumber yang mulai di tengah video.
- Pastikan jumlah sampel hasil sama dengan target dari `total_frames`, FPS, dan sample rate keluaran.
- Pastikan padding menghasilkan hening, trimming tidak melewati batas, dan durasi/urutan visual tetap.
- Pastikan proyek tanpa audio tidak berubah perilakunya.

### Sample rate, FPS, dan pembulatan
- Uji input 44.100 dan 48.000 Hz, termasuk resampling.
- Uji FPS 24, 25, 30, 48, 50, dan 60.
- Uji batas sampel awal/tengah/akhir yang dihitung dari frame absolut.
- Uji marker pada batas frame, di antara batas frame, pada awal/akhir potongan, dan di luar potongan.
- Uji rasio pecahan dan half-up untuk mendeteksi drift.
- Uji gain 0, 0,5, 1,0, negatif, NaN, dan tak hingga; nilai tidak valid harus ditolak.

### Jumlah frame dan determinisme visual
- Ekspor proyek yang sama dengan dan tanpa audio.
- Pastikan jumlah frame persis `Timeline.total_frames`, FPS, dimensi, dan urutan sama.
- Dekode kedua MP4 dan bandingkan byte RGBA setiap frame; harus identik.
- Pastikan iterasi ulang FrameSequence tidak dipengaruhi jumlah track atau durasi sumber.
- Pastikan kegagalan audio tidak mengganti output final lama dan berkas sementara dibersihkan.

### Metadata FFprobe
Periksa stream video: codec, width, height, `r_frame_rate`, `avg_frame_rate`, `nb_frames`, `time_base`, durasi. Periksa stream audio: codec, sample rate, kanal/channel layout, `time_base`, `duration_ts`, durasi. Periksa format/container dan durasi keseluruhan. Proyek tanpa audio harus tidak memiliki stream audio; proyek dengan audio memiliki tepat satu stream hasil mix. Jangan hanya memakai durasi desimal container; cocokkan `duration_ts × time_base` dan jumlah sampel hasil decode dengan target, toleransi timestamp maksimal satu sampel keluaran.

### Fixture dan lisensi
Buat fixture sintetis terpisah dari kode produksi, misalnya di direktori fixture pengujian audio. Gunakan sinyal yang dibuat khusus (nada tetap/sweep, impuls/click, segmen hening), bukan rekaman pihak ketiga. Lisensi: CC0 1.0 Universal; sertakan berkas lisensi dan catatan asal-usul bahwa fixture dibuat khusus untuk proyek ini. Catat parameter pembangkitan, sample rate, kanal, dan durasi agar dapat dibuat ulang. Sediakan setidaknya 44.100 dan 48.000 Hz dengan pola untuk mengukur offset, gain, overlap, trimming, dan padding. Fixture bukan aset runtime bawaan. Pembuatan fixture dan tes aktual dilakukan pada sesi implementasi, bukan perubahan dokumentasi ini.

### Jaminan determinisme
Dijamin: input, parameter, berkas sumber, dan versi toolchain yang sama menghasilkan pemetaan waktu/jumlah sampel yang sama; urutan mixing dan gain eksplisit; frame visual identik dengan ekspor tanpa audio; jumlah frame/FPS/dimensi/durasi video tetap milik Timeline; PCM sebelum codec lossy dapat dibandingkan deterministik pada lingkungan/toolchain yang sama.

Tidak dijamin: byte AAC atau seluruh MP4 bit-identik lintas versi/build FFmpeg, encoder AAC, platform, atau arsitektur; waveform decode identik lintas decoder berbeda; throughput sama pada perangkat berbeda. AAC lossy dan implementasi encoder dapat berubah, sehingga penerimaan lintas versi membandingkan metadata, batas waktu, jumlah sampel/frame, dan toleransi sinyal, bukan hash MP4.

## 9. Keputusan implementasi iterasi pertama

Pilihan berikut diterapkan pada implementasi awal sebagai keputusan desain eksplisit; perubahan berikutnya harus melalui revisi kontrak dan pengujian kompatibilitas.

| # | Keputusan | Rekomendasi | Alasan |
|---:|---|---|---|
| 1 | Satuan offset | Integer `start_frame`; marker tetap detik relatif sumber | Penempatan selaras Timeline dan bebas drift; marker tetap mendukung posisi sub-frame. |
| 2 | Codec | AAC-LC, 48 kHz, stereo | Kompatibilitas MP4 dan rasio sampel/frame bulat pada FPS yang didukung. |
| 3 | Versi properti | Opsional pada proyek 1.2.0; 1.0.0/1.1.0 tetap | Menjaga kompatibilitas dan aturan versi. |
| 4 | Kanal sumber | Mono/stereo; tolak lebih dari dua kanal | Pemetaan sederhana dan mudah diverifikasi. |
| 5 | Peak mix di atas full scale | Gagalkan ekspor; tanpa auto-normalize/limiter | Tidak mengubah gain diam-diam dan menjaga perilaku transparan. |

## 10. Gerbang Tahap 10

Tahap 10 selesai hanya setelah: sumber/rentang/offset/gain/marker tervalidasi; pemetaan sampel memakai satu konversi terpusat; audio pendek/panjang tidak mengubah waktu visual; mixing dan mux MP4 berjalan; proyek 1.0.0/1.1.0 tetap kompatibel; tes sinkronisasi/determinisme/sample rate/FPS/jumlah frame/FFprobe lulus; fixture berlisensi jelas tersedia; serta CI dan pemeriksaan wajib lulus.

Dokumen ini menetapkan desain dan kriteria penerimaan. Dokumen ini tidak menyatakan Audio System telah diimplementasikan atau diverifikasi.
