# Arsitektur Video2d

## 1. Alur utama

```text
Spesifikasi JSON
      |
      v
Validator
      |
      v
Project dan Scene Loader
      |
      v
Scene Orchestrator
      |
      +---- Asset System
      +---- Character System
      +---- Environment System
      +---- Motion System
      +---- Camera System
      +---- Effects System
      |
      v
Timeline Evaluation
      |
      +---- Audio System (opsional, frame-ke-sampel)
      |
      v
Render Composition
      |
      v
Frame Sequence
      |
      v
Video Encoder / Audio Mux
      |
      v
Video Output
```

Alur ini adalah batas tanggung jawab konseptual. Implementasi internal dapat berkembang selama kontrak antarmodul tetap jelas.

## 2. Lapisan sistem

### 2.1 Specification dan Validation

Membaca dan memvalidasi dokumen proyek. Memastikan versi skema, struktur, tipe data, referensi aset, dan rentang nilai benar. Tidak menggambar atau mengubah keputusan adegan.

### 2.2 Core dan Scene Orchestrator

Mengelola siklus hidup proyek, identitas adegan, registrasi komponen, dan koordinasi evaluasi. Tidak mengimplementasikan detail gambar, rig, atau codec.

### 2.3 Asset System

Menyelesaikan identitas aset menjadi sumber daya yang dapat digunakan engine. AssetRegistry memetakan ID ke metadata dan path lokal yang telah diperiksa agar tetap berada di root proyek. Metadata geometri/anchor dapat dimuat dari sidecar opsional. Pengelolaan cache dan variasi aset belum diimplementasikan. Tidak menentukan kapan aset bergerak.

### 2.4 Character System

Mendefinisikan struktur karakter, bagian tubuh, relasi rig, pivot, anchor geometri, data pose, dan IK. Tidak memiliki timeline global dan tidak merender seluruh adegan.

### 2.5 Environment System

Menyediakan latar, bidang, properti lingkungan, dan susunan kedalaman. Tidak mengendalikan aksi karakter. Aset lingkungan dapat mengekspos anchor permukaan melalui kontrak Universal Anchor yang sama dengan karakter dan properti.

### 2.6 Motion System

`video2d.motion` memiliki model gerakan, keyframe, interpolasi, komposisi track, dan evaluator frame absolut. `MotionEvaluator` menghasilkan `MotionFrame` tanpa menyimpan keadaan frame sebelumnya. Adapter `apply_motion_to_scene` menghasilkan Scene baru untuk transformasi instance; track node rig dikirim ke `CharacterRig.evaluate()` sebagai delta lokal. Renderer Skia hanya mengonsumsi hasil evaluasi melalui `render_scene(..., frame=...)` atau `motion_frame=...`; renderer tidak menghitung keyframe. Gerakan pada kontrak proyek memerlukan versi `1.1.0`, sedangkan proyek `1.0.0` tetap tanpa properti gerakan. Universal Anchor menerima transformasi instance/rig yang telah dievaluasi; solver global multi-constraint dan retensi koneksi sepanjang waktu belum didukung.

### 2.7 Camera System

Mengubah koordinat dunia menjadi tampilan kamera, termasuk framing, posisi, zoom, dan gerakan kamera. Tidak mengubah data gerakan asli objek.

### 2.8 Effects System

Mengevaluasi efek visual yang dinyatakan dalam spesifikasi, seperti transparansi, bayangan, mask, dan partikel. Tidak mengatur urutan waktu global.

### 2.9 Timeline System

Modul `video2d.timeline` memiliki model rentang proyek/adegan dan pemetaan waktu global ke lokal. Timeline menghitung offset kumulatif dari urutan Scene, memakai interval frame setengah terbuka `[awal, akhir)`, serta menyediakan konversi detik-frame dengan pembulatan terpusat. Evaluasi frame acak dilakukan langsung melalui pencarian rentang; tidak ada simulasi frame sebelumnya atau akumulasi delta. Timeline mengembalikan konteks adegan dan frame lokal, lalu pemanggil meneruskan frame lokal ke Motion/Renderer (parameter `frame`) dan Particle (parameter `particle_frame`). Camera, Environment, dan Effects tetap pemilik model masing-masing; Timeline tidak menggambar atau mengevaluasi ulang sistem yang belum memiliki animasi temporal. Model transisi saat ini hanya metadata rentang dan validasi adjacency, bukan efek visual atau overlap renderer.

### 2.10 Rendering dan Encoding

Rendering mengubah keadaan adegan yang sudah dievaluasi menjadi frame. Renderer mengonsumsi model Scene dan meminta sumber melalui AssetRegistry; ia tidak memiliki registri atau resolver path sendiri. Skia menjadi backend rasterisasi dan komposisi produksi. Pillow menjadi format pertukaran RGBA.

Modul `video2d.encoding` memiliki dua tanggung jawab yang berdekatan tetapi terpisah:
- `FrameSequence` memvalidasi spesifikasi proyek, membangun `ProjectTimeline`, memetakan setiap frame proyek ke adegan/frame lokal, lalu meminta hasil dari `render_scene()` secara lazy. Ia tidak mengimplementasikan rasterisasi atau encoder.
- `FFmpegEncoder` menerima frame RGBA berurutan melalui stdin FFmpeg dan mengemasnya menjadi MP4 H.264 tanpa audio. Encoder tidak mengetahui Scene, aset, rig, Motion, atau struktur JSON.

Output sementara ditempatkan di direktori tujuan dan menggantikan output akhir hanya setelah proses encoding sukses. Audio/mixing merupakan tahap terpisah; Tahap 8 tidak menambah properti audio ke JSON.

### 2.11 Audio System

`video2d.audio` memvalidasi sumber audio lokal, mendekode dan me-resample sumber ke PCM stereo 48 kHz, memetakan penempatan frame melalui `ProjectTimeline`, lalu mencampur sumber menjadi satu buffer PCM. Audio System tidak merender frame, mengubah durasi Timeline, atau menjalankan layanan suara eksternal. `FFmpegEncoder` tetap menjadi pemilik encoding/mux MP4; ia menerima hasil audio opsional tanpa membuat FrameSequence bergantung pada audio.

## 3. Aturan aliran data

- Spesifikasi mentah divalidasi sebelum dipakai untuk rendering.
- Aset dirujuk dengan ID melalui AssetRegistry, bukan disalin berulang ke setiap adegan.
- SceneInstance menyimpan transformasi pemakaian aset; definisi aset tetap terpisah.
- Pengurutan instance Scene menggunakan layer menaik dan urutan deklarasi stabil untuk layer yang sama.
- Pengurutan node karakter menggunakan render order global menaik, lalu urutan deklarasi node yang stabil untuk nilai setara. Kedalaman hierarki hanya menentukan transformasi parent-child, bukan urutan gambar.
- Sistem gerakan menghasilkan transformasi; sistem rendering mengonsumsi transformasi tersebut. Evaluasi dilakukan dari frame absolut dan tidak mengakumulasi delta waktu.
- Kamera mengonsumsi keadaan dunia dan menghasilkan tampilan.
- Timeline memberikan waktu evaluasi yang eksplisit.
- Encoder menerima frame yang sudah selesai, bukan objek adegan mentah.
- Modul tidak boleh mengubah data internal modul lain tanpa antarmuka resmi.

## 4. Koordinat dan waktu

Kontrak versi 1.0.0 menetapkan:
- koordinat layar menggunakan piksel;
- titik asal layar berada di kiri atas;
- sumbu X bertambah ke kanan;
- sumbu Y bertambah ke bawah;
- posisi dan ukuran menggunakan satuan piksel;
- durasi adegan menggunakan jumlah frame integer;
- frame rate dinyatakan dalam frame per detik;
- interval frame adegan menggunakan batas awal inklusif dan akhir eksklusif.

Durasi dalam detik dihitung dari jumlah frame dibagi frame rate. Representasi waktu internal lain diperbolehkan jika konversinya terpusat dan deterministik.

## 5. Determinisme

Evaluasi adegan harus dapat meminta keadaan pada waktu tertentu tanpa bergantung pada berapa lama proses sebelumnya berjalan. Hindari animasi yang hanya mengandalkan akumulasi delta waktu dari loop. Sumber acak harus memiliki seed yang dapat ditentukan.

## 6. Keputusan teknologi

Python ditetapkan sebagai bahasa utama orkestrasi dan logika engine.

Skia (`skia-python`) menjadi backend produksi untuk rasterisasi dan komposisi. Jalur CPU merupakan baseline wajib; GPU merupakan optimasi opsional. Pillow dipertahankan sebagai format pertukaran RGBA dan utilitas diagnostik, bukan pengganti backend karakter Skia. CairoSVG masih dapat dipakai sebagai jalur transisi untuk mengonversi SVG sebelum didekode Skia.

FFmpeg menjadi kandidat untuk encoding video. Pemilihan final harus diuji pada pipeline nyata.

## 7. Batas dependensi

- Core tidak bergantung pada implementasi renderer tertentu.
- Character dan Environment tidak boleh mengimpor modul aplikasi produksi.
- Motion tidak boleh bergantung pada backend gambar.
- Renderer mengonsumsi model adegan yang telah dievaluasi.
- Encoding tidak mengetahui struktur karakter atau objek.
- Universal Anchor tidak bergantung pada backend renderer.
- Hindari dependensi melingkar.

## 8. Universal Anchor dan metadata aset

Kontrak Universal Anchor berada pada `video2d.titik_kait` dan tidak membedakan karakter, benda, lingkungan, atau komponen aset. `AnchorDefinition` menyimpan ID lokal aset, posisi lokal X/Y, orientasi opsional, semantic tags, kategori kompatibilitas, radius kontak opsional, kapasitas koneksi opsional, dan metadata tambahan. ID anchor bebas; nama anchor tidak dipakai untuk memilih perilaku atau jenis benda.

Perbedaan tanggung jawab:
- **Pivot** adalah pusat transformasi lokal node/aset.
- **Anchor** adalah referensi posisi/orientasi lokal untuk koneksi atau kontak.
- **Constraint** adalah aturan yang membatasi hubungan antar-anchor, misalnya posisi, orientasi, toleransi, dan radius kontak.

Ketiganya dapat memiliki posisi numerik yang sama, tetapi tidak saling menggantikan.

Aset visual dapat memiliki sidecar bernama `<nama-berkas-aset>.anchors.json`. Sidecar tidak mengubah JSON proyek 1.0.0. Isinya memuat `asset_id`, `geometry.width/height`, `geometry.origin`, `geometry.pivot`, dan daftar `anchors`. Setiap anchor memakai kontrak `AnchorDefinition.from_dict`.

Jalur integrasi:
1. Sidecar dibaca dan divalidasi oleh AssetRegistry.
2. AssetRegistry menyimpan metadata pada AssetRecord tanpa mengubah definisi aset atau skema proyek.
3. SceneInstance menyimpan transformasi pemakaian aset secara independen.
4. `anchor_asset_for_instance(record, instance)` menghasilkan AnchorAsset ber-ID instance dengan matriks dunia dari transformasi Scene dan pivot metadata.
5. `resolve_anchor` mengubah koordinat lokal menjadi posisi/orientasi dunia.

Karakter dapat masuk ke kontrak yang sama melalui `anchor_asset_from_rig`, yang menggabungkan matriks dunia node CharacterRig dengan matriks instance. Lima alias `hand_left`, `hand_right`, `foot_left`, `foot_right`, dan `body_center` tetap tersedia melalui adapter legacy `resolve_body_anchors`; lima alias tersebut bukan batas nama atau jumlah anchor Universal Anchor.

`validate_interaction()` memvalidasi referensi aset/anchor, kompatibilitas kategori, tag wajib, kapasitas, dan constraint setiap pasangan dalam AnchorInteraction. Interaksi dapat merepresentasikan banyak pasangan. Fungsi ini tidak menghitung solusi global untuk beberapa constraint yang saling memengaruhi.

`align_anchor_assets()` menghitung transformasi target untuk menyelaraskan satu pasangan anchor. Fungsi ini bukan solver multi-anchor. Solver global, penyelesaian konflik, collision detection umum, dan pemeliharaan koneksi sepanjang waktu tetap menjadi pekerjaan Interaction/Motion System.

Renderer Skia hanya menggambar geometri dengan transformasi yang telah ditentukan. Renderer tidak menebak anchor, tidak memeriksa nama/jenis benda, dan tidak memiliki tanggung jawab Universal Anchor.

Scene saat ini berupa daftar instance datar; nested transform belum didukung. Sidecar bersifat opsional agar proyek lama tetap kompatibel. Aset tanpa sidecar tetap dapat dirender, tetapi tidak dapat menjadi endpoint Universal Anchor melalui adapter Asset/Scene.
