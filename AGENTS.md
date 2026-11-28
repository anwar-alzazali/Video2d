# Aturan Kerja Agen — Video2d

Dokumen ini berlaku untuk seluruh perubahan kode, dokumentasi, pengujian, dan rancangan di repositori.

## 1. Tujuan proyek

Bangun fondasi mesin animasi 2D Hybrid yang menerima spesifikasi JSON tervalidasi dan menghasilkan animasi secara deterministik. Jangan mengubah proyek menjadi aplikasi pengarah cerita atau sistem produksi video serbaguna.

## 2. Bahasa dan penamaan

- Gunakan Bahasa Indonesia untuk dokumentasi, komentar, pesan pengujian, dan penjelasan keputusan.
- Nama modul, kelas, fungsi, dan variabel harus konsisten serta deskriptif. Istilah teknis umum boleh menggunakan bahasa Inggris jika lebih tepat.
- Hindari singkatan yang tidak jelas.

## 3. Aturan arsitektur

- Baca `docs/ARSITEKTUR.md` dan `docs/ATURAN_MODUL.md` sebelum mengubah struktur.
- Setiap kemampuan mempunyai satu pemilik modul.
- Jangan menyalin logika modul lain. Tambahkan antarmuka atau perluas kontrak pemiliknya.
- Hindari dependensi melingkar.
- Modul berkomunikasi melalui kontrak yang eksplisit, bukan mengakses detail internal modul lain.
- Jangan menambahkan lapisan abstraksi tanpa kebutuhan nyata dan contoh penggunaan.
- Jangan membuat sistem plugin, event bus, atau dependency injection yang kompleks sebelum terbukti diperlukan.

## 4. Aturan spesifikasi JSON

- `docs/KONTRAK_JSON.md` adalah acuan format spesifikasi.
- Perubahan format harus disertai perubahan versi atau aturan kompatibilitas yang terdokumentasi.
- Tolak input yang tidak valid dengan pesan kesalahan yang menunjukkan lokasi dan penyebabnya.
- Jangan diam-diam mengubah input yang salah menjadi nilai default yang dapat mengubah hasil animasi.
- Jangan menambahkan properti JSON yang belum memiliki definisi, pemilik, dan pengujian.

## 5. Aturan aset dan visual

- Aset harus memiliki identitas stabil dan metadata minimum.
- Pisahkan definisi aset dari instance aset di dalam adegan.
- Jangan mengunci engine pada satu gaya gambar, genre, rasio video, atau jenis karakter.
- Hybrid 2D berarti vektor, raster, dan rig dapat hidup dalam komposisi yang sama; bukan berarti setiap aset wajib memakai semua teknik.
- Hormati lisensi dan sumber setiap aset eksternal.

## 6. Determinisme dan waktu

- Evaluasi animasi berdasarkan waktu eksplisit dan bukan jeda eksekusi komputer.
- Hindari ketergantungan pada nilai acak tanpa seed yang dinyatakan.
- Pengujian harus dapat mengulang hasil dengan input dan versi yang sama.
- Tentukan satuan waktu dan koordinat secara konsisten sesuai kontrak JSON.

## 7. Pengujian dan bukti

- Setiap fitur harus memiliki pengujian yang sesuai: unit, integrasi, visual, atau performa.
- Perubahan renderer harus menyertakan bukti frame atau hasil render yang dapat dibandingkan.
- Jangan menyatakan fitur selesai hanya karena kode berhasil diimpor atau satu contoh berhasil dijalankan.
- Jalankan pemeriksaan yang relevan melalui GitHub Actions bila workflow tersedia.
- Jangan menghapus atau melemahkan pengujian untuk membuat CI hijau tanpa alasan teknis yang terdokumentasi.

## 8. Proses perubahan

- Periksa struktur dan implementasi yang sudah ada sebelum membuat file atau modul baru.
- Perubahan arsitektur harus memperbarui dokumentasi terkait.
- Pisahkan perubahan besar menjadi tahap kecil yang dapat diaudit.
- Jangan menggabungkan perubahan yang belum lulus pengujian dan pemeriksaan.
- Jangan mengklaim telah menjalankan tes, render, atau audit jika belum benar-benar dilakukan.

## 9. Larangan khusus

- Jangan memasukkan LLM sebagai dependensi runtime renderer.
- Jangan menaruh keputusan cerita atau pemilihan adegan di dalam renderer.
- Jangan membuat duplikasi fungsi dengan nama berbeda di beberapa modul.
- Jangan menetapkan teknologi backend final tanpa prototipe dan hasil pengukuran.
- Jangan menambahkan fitur produksi, bot, atau paket genre ke inti engine pada tahap fondasi.
