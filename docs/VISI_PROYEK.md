# Visi Proyek Video2d

## 1. Pernyataan visi

Video2d dibangun sebagai fondasi mesin animasi 2D Hybrid yang mampu mengubah spesifikasi adegan terstruktur menjadi video animasi yang konsisten, dapat diuji, dan dapat digunakan ulang.

Engine adalah pelaksana spesifikasi. Engine bukan penulis naskah dan bukan pengarah cerita berbasis AI.

## 2. Hasil yang ingin dicapai

Pengguna atau sistem pengarah dapat menyediakan spesifikasi JSON yang menjelaskan:
- properti proyek seperti ukuran frame dan frame rate;
- daftar adegan dan durasinya;
- aset visual yang digunakan;
- posisi, skala, rotasi, dan urutan layer;
- struktur karakter dan pose;
- gerakan serta interaksi;
- kamera dan efek;
- kebutuhan sinkronisasi waktu.

Engine memvalidasi spesifikasi, memuat aset, mengevaluasi keadaan adegan pada setiap waktu, merender frame, dan menyerahkan hasilnya kepada encoder.

## 3. Makna Hybrid 2D

Hybrid 2D adalah kemampuan menggabungkan beberapa representasi visual dalam satu sistem komposisi:

1. **Vektor:** bentuk geometris, jalur, ilustrasi, dan elemen yang dapat diskalakan.
2. **Raster:** PNG, WebP, dan gambar berlapis.
3. **Rig 2D:** karakter atau objek yang tersusun dari bagian-bagian dengan hubungan transformasi.
4. **Efek visual:** bayangan, transparansi, mask, partikel, dan komposisi visual.

Tidak semua aset harus menggunakan semua representasi. Engine menyediakan antarmuka komposisi bersama agar teknik yang berbeda dapat bekerja dalam satu adegan.

## 4. Prinsip desain

- Modular, dengan kepemilikan tanggung jawab yang tegas.
- Deterministik dan dapat direproduksi.
- Berbasis waktu, bukan kecepatan loop komputer.
- Aset dan adegan dapat digunakan ulang.
- Tidak bergantung pada genre tertentu.
- Tidak membutuhkan LLM saat rendering.
- Memiliki kontrak JSON berversi.
- Kualitas dan performa dibuktikan melalui pengujian.

## 5. Di luar ruang lingkup inti

Hal-hal berikut tidak menjadi tanggung jawab engine inti:
- memahami makna naskah atau menentukan alur cerita;
- menulis dialog dan narasi;
- memverifikasi dalil atau sumber pengetahuan;
- memilih genre dan aturan editorial;
- bot Telegram, dashboard, antrean pekerjaan, dan distribusi;
- layanan TTS atau pengelolaan akun penyedia audio.

Sistem eksternal dapat mengintegrasikan kemampuan tersebut melalui spesifikasi dan antarmuka yang terdokumentasi.

## 6. Ukuran keberhasilan

Fondasi dianggap berhasil apabila satu proyek uji dapat:
- memuat aset vektor dan raster secara bersamaan;
- menampilkan karakter ber-rig dan objek biasa dalam satu adegan;
- mengevaluasi gerakan pada waktu tertentu secara konsisten;
- menggerakkan kamera tanpa merusak koordinat dunia;
- menyusun beberapa adegan dalam timeline;
- menghasilkan video dengan durasi dan frame rate yang sesuai;
- mengulang render dengan hasil yang konsisten dalam batas determinisme yang ditetapkan.
