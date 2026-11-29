# Aturan Modul Video2d

## 1. Prinsip kepemilikan

Setiap kemampuan memiliki satu modul pemilik. Modul lain menggunakan antarmuka pemilik, bukan membuat implementasi kedua.

| Modul | Tanggung jawab tunggal | Bukan tanggung jawabnya |
|---|---|---|
| validation | Memeriksa spesifikasi dan referensi | Memperbaiki adegan atau merender |
| core | Siklus hidup proyek dan koordinasi | Detail gambar dan animasi |
| scene | Struktur serta instance adegan | Menghitung codec video |
| assets | Memuat, mengidentifikasi, dan menyediakan aset | Menggerakkan aset |
| character | Struktur tokoh, rig, pivot, pose | Timeline global dan komposisi final |
| environment | Latar dan elemen lingkungan | Aksi tokoh |
| motion | Evaluasi transformasi dan gerakan | Menggambar frame |
| camera | Transformasi tampilan kamera | Mengubah transformasi dunia |
| effects | Evaluasi parameter efek visual | Sinkronisasi seluruh proyek |
| timeline | Waktu global/lokal, urutan adegan, dan pemetaan frame-ke-sampel | Menggambar objek atau mencampur audio |
| audio | Validasi sumber, dekode, resampling, penempatan, dan mixing PCM | Mengubah Timeline, merender frame, atau mengodekan container |
| rendering | Mengubah keadaan adegan menjadi frame | Keputusan cerita |
| encoding | Mengurutkan frame proyek dan mengemas video serta audio opsional | Menggambar adegan, mengatur pose, atau mengevaluasi gerakan |

## 2. Aturan penambahan fitur

Sebelum menambahkan fitur:
1. Identifikasi kemampuan yang dibutuhkan.
2. Temukan modul pemiliknya.
3. Periksa apakah kemampuan serupa sudah ada.
4. Perluas modul pemilik bila masih satu tanggung jawab.
5. Buat modul baru hanya jika ada tanggung jawab mandiri yang jelas.
6. Dokumentasikan kontrak dan tambahkan pengujian.

Jangan membuat modul baru hanya untuk membungkus satu fungsi tanpa alasan arsitektural.

## 3. Kontrak Video Output

- `video2d.encoding.FrameSequence` adalah pemilik urutan frame proyek; ia memakai `video2d.timeline` dan `video2d.rendering.render_scene`, bukan menyalin evaluator Motion.
- `video2d.encoding.FFmpegEncoder` hanya menerima frame RGBA beserta metadata FPS/dimensi; ia tidak boleh mengimpor Scene, AssetRegistry, Character, Motion, atau modul renderer.
- Encoder mengalirkan frame satu per satu, memeriksa jumlah/urutan/dimensi, dan menulis output sementara sebelum mengganti berkas tujuan.
- Audio/mixing tidak termasuk kontrak Video Output Tahap 8.

## 3.1 Kontrak Audio System

- `video2d.audio` adalah pemilik validasi runtime sumber, dekode, resampling, marker, dan mixing PCM.
- `video2d.timeline` tetap pemilik waktu proyek dan menyediakan pemetaan frame absolut ke indeks sampel.
- `video2d.encoding.FFmpegEncoder` menerima `FrameSequence` dan `AudioMix` opsional; ia tidak mendekode atau mencampur sumber.
- Tanpa properti audio, ekspor tetap menghasilkan MP4 tanpa stream audio.
- Audio tidak boleh mengubah jumlah, urutan, waktu, atau byte RGBA frame.

## 4. Pemisahan data dan instance

- Definisi aset disimpan terpisah dari instance aset di adegan.
- Definisi rig karakter terpisah dari instance karakter.
- Data gerakan terpisah dari aset visual.
- Keadaan hasil evaluasi tidak boleh merusak definisi sumber.
- Cache tidak boleh menjadi sumber kebenaran.

## 5. Kontrak antarmodul

Setiap antarmuka harus menjelaskan:
- data masuk;
- data keluar;
- satuan dan sistem koordinat;
- siapa pemilik data;
- perilaku saat input tidak valid;
- apakah operasi mengubah data atau menghasilkan nilai baru;
- kemungkinan kegagalan dan cara melaporkannya.

Gunakan tipe data dan model yang eksplisit. Hindari dictionary bebas yang menyebarkan asumsi antarbagian.

## 6. Larangan tumpang tindih

- Jangan menghitung gerakan di renderer.
- Jangan menghitung ulang gerakan yang sudah menjadi tanggung jawab Motion System.
- Jangan membuat setiap modul memiliki parser JSON sendiri.
- Jangan membuat setiap jenis aset memiliki timeline sendiri.
- Jangan membuat Character System dan Motion System sama-sama menjadi pemilik pose.
- Jangan membuat Scene Orchestrator menggantikan fungsi semua modul.
- Jangan menyimpan logika encoding di renderer.

## 7. Kontrak Timeline

- `video2d.timeline` adalah satu-satunya pemilik waktu proyek dan pemetaan frame global/lokal.
- Rentang adegan memakai interval setengah terbuka; frame akhir suatu adegan adalah frame awal adegan berikutnya.
- Konversi detik-frame harus terpusat, deterministik, dan tidak memakai penambahan delta berulang.
- Timeline mengembalikan frame lokal; Motion, Camera, Environment, Effects, Particles, dan Renderer tetap memiliki evaluator/model masing-masing.
- Evaluasi frame mana pun harus dapat dilakukan langsung tanpa memproses frame sebelumnya.
- Transisi Tahap 7 hanya metadata dan validasi rentang; tidak menambahkan renderer transisi.

## 8. Perubahan kontrak

Perubahan yang memengaruhi lebih dari satu modul harus:
- memperbarui dokumentasi kontrak;
- memperbarui pengujian modul terkait;
- menyediakan migrasi atau perubahan versi bila format eksternal terdampak;
- menjelaskan dampak kompatibilitas.

## 9. Kapan modul boleh dipecah

Pecah modul jika tanggung jawabnya sudah berbeda secara konseptual, memiliki kontrak mandiri, dan pemisahan mengurangi ketergantungan. Jangan memecah hanya karena satu berkas menjadi panjang; evaluasi kohesi dan dependensinya terlebih dahulu.
