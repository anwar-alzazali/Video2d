# Kontrak JSON Video2d

## 1. Status dokumen

Dokumen ini menetapkan rancangan kontrak awal versi `1.0-draft`. Ini belum merupakan JSON Schema final dan belum menjanjikan bahwa seluruh properti sudah didukung engine. Implementasi harus mengikuti skema tervalidasi setelah tahap desain selesai.

## 2. Prinsip kontrak

- JSON adalah format pertukaran antara pengarah dan engine.
- Engine tidak membutuhkan LLM untuk membaca atau menjalankan spesifikasi.
- Properti harus eksplisit dan terdokumentasi.
- ID harus stabil dan unik dalam ruang lingkup yang ditentukan.
- Referensi aset harus dapat diselesaikan.
- Input yang tidak dikenal atau tidak valid harus ditangani sesuai kebijakan versi skema, bukan diabaikan diam-diam.
- Kontrak harus berversi.

## 3. Bentuk tingkat atas

Dokumen proyek memiliki bagian konseptual:
- `version`: versi kontrak;
- `project`: pengaturan kanvas, frame rate, dan metadata proyek;
- `assets`: daftar sumber aset dan identitasnya;
- `scenes`: daftar adegan dan isinya;
- `timeline`: urutan serta waktu adegan;
- `audio`: opsional, untuk referensi audio dan sinkronisasi setelah dukungan audio dirancang.

## 4. Jenis aset Hybrid 2D

Jenis representasi awal:
- `vector`: bentuk atau ilustrasi vektor;
- `raster`: gambar bitmap;
- `rig`: definisi karakter atau objek berbagian;
- `composite`: komposisi beberapa sumber visual.

Setiap jenis harus memiliki metadata dan aturan pemuatan yang jelas. Ekstensi berkas tidak boleh menjadi satu-satunya penentu jenis aset.

## 5. Model adegan

Sebuah adegan dapat berisi:
- latar dan elemen lingkungan;
- instance karakter;
- objek dan properti;
- kamera;
- efek;
- aksi atau track animasi.

Setiap instance memiliki ID, referensi aset atau definisi, transformasi, urutan layer, dan properti yang relevan. Properti yang tidak berlaku untuk jenis instance tertentu tidak boleh diterima tanpa aturan eksplisit.

## 6. Transformasi

Transformasi dasar:
- posisi `x` dan `y`;
- skala `x` dan `y`;
- rotasi dalam derajat;
- anchor atau pivot;
- opacity dalam rentang 0 sampai 1.

Koordinat kanvas menggunakan piksel, titik asal kiri atas, X ke kanan, dan Y ke bawah. Urutan transformasi dan pewarisan transformasi harus didefinisikan secara formal sebelum skema final.

## 7. Waktu dan animasi

- Durasi dan waktu dinyatakan dalam detik.
- Frame rate dinyatakan dalam frame per detik.
- Track animasi memiliki target, properti, dan keyframe.
- Keyframe memiliki waktu dan nilai.
- Jenis interpolasi harus disebutkan secara eksplisit atau mengikuti default kontrak yang terdokumentasi.
- Evaluasi pada waktu tertentu harus dapat dilakukan tanpa bergantung pada riwayat pemanggilan.

Jenis gerakan tingkat tinggi seperti `walk` boleh menjadi kemudahan di atas sistem animasi, tetapi harus memiliki definisi parameter, rig yang didukung, dan hasil deterministik. Nama aksi saja tidak cukup untuk menjamin perilaku.

## 8. Contoh konseptual

Contoh ini hanya menggambarkan bentuk awal dan belum menjadi skema final:

```json
{
  "version": "1.0-draft",
  "project": {
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "background": "#20242b"
  },
  "assets": [
    {
      "id": "latar_utama",
      "type": "raster",
      "source": "assets/backgrounds/latar-utama.webp"
    },
    {
      "id": "tokoh_utama",
      "type": "rig",
      "source": "assets/characters/tokoh-utama/character.json"
    }
  ],
  "scenes": [
    {
      "id": "adegan_001",
      "duration": 5,
      "instances": [
        {
          "id": "latar_001",
          "asset": "latar_utama",
          "transform": {
            "x": 0,
            "y": 0,
            "scale_x": 1,
            "scale_y": 1,
            "rotation": 0,
            "opacity": 1
          },
          "layer": 0
        },
        {
          "id": "tokoh_001",
          "asset": "tokoh_utama",
          "transform": {
            "x": 540,
            "y": 1200,
            "scale_x": 1,
            "scale_y": 1,
            "rotation": 0,
            "opacity": 1
          },
          "layer": 10
        }
      ]
    }
  ]
}
```

## 9. Hal yang wajib diputuskan sebelum skema final

- Apakah durasi adegan bersifat inklusif atau eksklusif pada batas akhir.
- Aturan konversi detik ke nomor frame dan pembulatan.
- Urutan transformasi dan pewarisan dari parent.
- Sistem koordinat lokal, dunia, dan kamera.
- Struktur rig dan identitas tulang.
- Bentuk keyframe dan kurva interpolasi.
- Transisi antaradegan.
- Kebijakan aset eksternal dan path aman.
- Perilaku terhadap properti yang tidak dikenal.
- Audio, subtitle, dan sinkronisasi.

Keputusan tersebut harus diuji dengan contoh nyata dan dicatat sebelum skema dinyatakan stabil.
