# Log Kerja — Cache Dekode Aset

Tanggal: 2026-11-29

## Ruang lingkup

Implementasi cache hasil dekode aset untuk satu umur iterasi
FrameSequence.iter_frames(). Perubahan kode produksi dibatasi pada
src/video2d/encoding/frame_sequence.py dan
src/video2d/rendering/skia_backend.py.

## Dasar perubahan

- Baseline: main pada a9f4fb039d8f316e1f68df91994c7f1a0899a596.
- PR #28 diperiksa; berkas yang diubah PR tersebut tidak mencakup kedua
  berkas produksi sasaran.
- Cabang dibuat langsung dari SHA baseline main, tidak dari tag lama dan
  tidak ditumpuk di atas PR #28.

## Implementasi

- Cache lokal dibuat saat generator mulai berjalan.
- Backend Skia menerima parameter opsional asset_cache; nilai default
  None mempertahankan jalur tanpa cache bagi pemanggil lama.
- Hasil dekode raster/SVG yang sukses digunakan ulang selama iterasi.
- Kunci cache hanya pasangan tipe dan path; waktu modifikasi file tidak
  diperiksa karena cache berumur satu iterasi ekspor.
- Asumsi operasional ditulis: aset tidak boleh berubah selama ekspor berjalan.
  Perubahan aset di tengah ekspor tidak didukung.
- Cache dikosongkan melalui finally, termasuk saat generator ditutup atau
  render gagal.

## Pengujian yang ditambahkan

- Perbandingan byte pixel hasil iterasi bercache dengan render tanpa cache.
- Cache kosong setelah generator dihentikan di tengah iterasi.
- Cache kosong setelah render melempar error.

## Catatan pengukuran lanjutan

_load_rig() masih melakukan parsing rig karakter pada setiap frame. Biayanya
belum diukur. Catat sebagai kandidat investigasi performa; lakukan benchmark
terlebih dahulu sebelum mengusulkan atau mengerjakan cache rig. Tidak ada
perubahan kode terkait _load_rig() pada PR ini.

## Status

Implementasi dan pengujian ditambahkan pada cabang kerja. Hasil eksekusi tes,
CI, dan pemeriksaan akhir dicatat setelah benar-benar tersedia; tidak ada
klaim keberhasilan sebelum verifikasi.
