# Kontrak Tahap 8 — Video Output

## Tujuan

Mengekspor proyek Video2d yang valid menjadi berkas MP4 tanpa audio. Timeline tetap menjadi sumber waktu tunggal; Skia tetap menjadi backend rasterisasi dan komposisi; FFmpeg hanya mengemas frame RGBA yang telah selesai.

Tidak ada perubahan JSON Schema proyek 1.0.0 atau 1.1.0.

## Pipeline

1. Baca spesifikasi JSON dan validasi melalui `validate_project`.
2. Bangun `FrameSequence` dari spesifikasi dan root proyek.
3. Bangun `ProjectTimeline` dari FPS dan urutan adegan.
4. Untuk setiap frame absolut `0..total_frames-1`, panggil `locate_frame`.
5. Pilih Scene berdasarkan `scene_id`, lalu render dengan `scene_frame` lokal melalui `render_scene`.
6. Hasil frame RGBA dialirkan ke stdin FFmpeg.
7. FFmpeg mengodekan H.264 ke MP4 tanpa audio.
8. Setelah proses sukses dan jumlah frame sesuai, berkas sementara menggantikan output tujuan secara atomik.

## API Python

### FrameSequence

`FrameSequence.from_project(project, project_root)` memvalidasi proyek dan root aset. Properti:
- `fps`, `width`, `height`, `total_frames`.
- `len(sequence)` mengembalikan total frame.
- `iter_frames()` atau iterasi langsung menghasilkan `RenderedFrame` satu per satu.

`RenderedFrame` memuat `project_frame`, `scene_id`, `scene_frame`, dan `image` RGBA Pillow.

Frame global tidak pernah dikirim sebagai frame Motion. Renderer menerima indeks frame lokal adegan. Iterasi dapat diulang dan tidak menampung seluruh frame sekaligus.

### FFmpegEncoder

`FFmpegEncoder(executable="ffmpeg", preset="medium", crf=18, timeout_seconds=600)`.

`encode(sequence, output_path, overwrite=False)`:
- hanya menerima `FrameSequence`;
- hanya menerima ekstensi `.mp4`;
- menolak output yang sudah ada kecuali `overwrite=True`;
- mengirim raw RGBA ke FFmpeg melalui stdin;
- menghasilkan H.264 dengan FPS dan dimensi asli dari FrameSequence; memakai `yuv420p` untuk kanvas berdimensi genap dan `yuv444p` untuk kanvas ganjil agar tidak melakukan padding/scaling;
- menonaktifkan audio dengan `-an`;
- menulis file sementara di direktori output, lalu `os.replace` setelah sukses;
- menghapus file sementara dan menghentikan proses bila terjadi kegagalan.

Kegagalan API menghasilkan `FrameSequenceError` atau `VideoOutputError`; tidak ada output parsial yang menggantikan file lama.

## CLI

`video2d-export proyek.json hasil.mp4`

Opsi:
- `--ffmpeg`: path executable FFmpeg.
- `--preset`: preset libx264.
- `--crf`: nilai 0 sampai 51.
- `--overwrite`: izinkan mengganti output yang sudah ada.

Perintah tetap terpisah dari `video2d-validate` agar alur validasi lama tidak berubah.

## Encoding dan kualitas

- Encoder kandidat: FFmpeg `libx264`.
- Pixel format output: `yuv420p` untuk kompatibilitas pemutar umum.
- Default CRF 18 dan preset medium; keduanya dapat diubah lewat API/CLI.
- Tidak ada audio, subtitle, mixing, atau multi-track pada Tahap 8.
- FFmpeg merupakan executable sistem; tidak ada binding Python tambahan.

## Hasil benchmark penerimaan CI

Run CI PR #26 (`46224159575`): 260 pengujian lulus dalam 1,81 detik. Job benchmark Video Output menghasilkan 60 frame 320x180 pada 30 FPS, durasi FFprobe 2,000 detik, H.264, tanpa audio; waktu encode 0,2402 detik (249,74 frame/detik), ukuran MP4 26.232 byte pada preset ultrafast/CRF 18. Angka adalah pengukuran fixture pada runner GitHub Actions, bukan jaminan latensi universal. Artefak MP4 diunduh dan diperiksa.

## Validasi penerimaan

- FrameSequence mengikuti urutan Scene dalam JSON dan batas frame Timeline.
- Jumlah frame MP4 sama dengan total frame proyek.
- Metadata FFprobe menunjukkan FPS, lebar, tinggi, codec, dan jumlah frame yang benar.
- Input proyek tidak dimutasi; iterasi ulang menghasilkan byte frame yang sama.
- Kegagalan render/encode tidak merusak output sebelumnya.
- CI menguji integrasi FFmpeg/FFprobe dan mengukur throughput encoder pada fixture 60 frame.

## Perluasan Tahap 10 — audio opsional

Sejak Tahap 10, `FFmpegEncoder.encode` menerima argumen opsional `audio: AudioMix | None`. Bila `audio` tidak diberikan, perilaku Tahap 8 tetap sama: FFmpeg memakai `-an` dan menghasilkan MP4 tanpa stream audio. Bila `AudioMix` diberikan, encoder menambahkan input PCM stereo dan memetakan stream audio sebagai AAC-LC; encoder tidak mendekode sumber atau melakukan mixing.

CLI `video2d-export` membaca properti audio proyek 1.2.0, meminta `AudioSystem` menyiapkan mix, lalu meneruskannya ke encoder. Detail model sumber, validasi, pemetaan sampel, dan mixing adalah milik [Kontrak Tahap 10](TAHAP_10_AUDIO.md).

## Di luar Tahap 8

Audio, sinkronisasi audio, dan mixing berada di Tahap 10. Efek transisi visual, editor visual, dan ekspor multi-track tetap ditunda.
