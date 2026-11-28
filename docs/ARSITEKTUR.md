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
      v
Render Composition
      |
      v
Frame Sequence
      |
      v
Video Encoder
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

Menyelesaikan identitas aset menjadi sumber daya yang dapat digunakan engine. AssetRegistry memetakan ID ke metadata dan path lokal yang telah diperiksa agar tetap berada di root proyek. Pengelolaan cache dan variasi aset belum diimplementasikan. Tidak menentukan kapan aset bergerak.

### 2.4 Character System

Mendefinisikan struktur karakter, bagian tubuh, relasi rig, titik pivot, dan data pose. Tidak memiliki timeline global dan tidak merender seluruh adegan.

### 2.5 Environment System

Menyediakan latar, bidang, properti lingkungan, dan susunan kedalaman. Tidak mengendalikan aksi karakter.

### 2.6 Motion System

Mengevaluasi gerakan berdasarkan waktu: transformasi, interpolasi, pose, dan interaksi. Menghasilkan keadaan objek yang siap dikomposisikan. Tidak menggambar piksel.

### 2.7 Camera System

Mengubah koordinat dunia menjadi tampilan kamera, termasuk framing, posisi, zoom, dan gerakan kamera. Tidak mengubah data gerakan asli objek.

### 2.8 Effects System

Mengevaluasi efek visual yang dinyatakan dalam spesifikasi, seperti transparansi, bayangan, mask, dan partikel. Tidak mengatur urutan waktu global.

### 2.9 Timeline System

Menentukan waktu lokal dan global, urutan adegan, serta sinkronisasi elemen. Menjadi sumber waktu resmi untuk evaluasi animasi.

### 2.10 Rendering dan Encoding

Rendering mengubah keadaan adegan yang sudah dievaluasi menjadi frame. Renderer mengonsumsi model Scene dan meminta sumber melalui AssetRegistry; ia tidak memiliki registri atau resolver path sendiri. Encoding menggabungkan frame dan, bila diperlukan, audio menjadi berkas video. Keduanya merupakan tanggung jawab berbeda.

## 3. Aturan aliran data

- Spesifikasi mentah divalidasi sebelum dipakai untuk rendering.
- Aset dirujuk dengan ID melalui AssetRegistry, bukan disalin berulang ke setiap adegan.\n- SceneInstance menyimpan transformasi pemakaian aset; definisi aset tetap terpisah.\n- Pengurutan layer stabil dan tidak mengubah urutan deklarasi sumber.
- Sistem gerakan menghasilkan transformasi; sistem rendering mengonsumsi transformasi tersebut.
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

Pilihan pustaka gambar/komposisi belum dibakukan. Prototipe awal menggunakan Pillow untuk komposisi dan CairoSVG untuk dekode vektor SVG. Skia tetap menjadi kandidat pembanding dan belum dipilih. Perbandingan harus memakai workload identik serta mencatat kualitas hasil, waktu render, penggunaan memori, dan kemudahan distribusi.

FFmpeg menjadi kandidat untuk encoding video. Pemilihan final harus diuji pada pipeline nyata.

## 7. Batas dependensi

- Core tidak bergantung pada implementasi renderer tertentu.
- Character dan Environment tidak boleh mengimpor modul aplikasi produksi.
- Motion tidak boleh bergantung pada backend gambar.
- Renderer mengonsumsi model adegan yang telah dievaluasi.
- Encoding tidak mengetahui struktur karakter atau objek.
- Hindari dependensi melingkar.
