# Cache Dekode Aset pada Jalur Frame

## Tujuan

Menghindari pembacaan dan dekode ulang aset raster/SVG yang sama pada setiap
frame dalam satu iterasi FrameSequence. Cache hanya mempercepat penyediaan
citra Skia; cache bukan sumber kebenaran dan tidak mengubah spesifikasi proyek.

## Kontrak

- FrameSequence.iter_frames() membuat satu cache lokal ketika generator mulai
  dijalankan dan meneruskannya ke setiap pemanggilan render_scene().
- Cache hidup hanya selama satu iterasi. Blok finally mengosongkannya saat
  iterasi selesai normal, generator ditutup sebelum selesai, atau terjadi error.
- render_scene(..., asset_cache=None) mempertahankan perilaku tanpa cache
  untuk pemanggil lama yang tidak memberikan argumen baru.
- Kunci cache adalah pasangan tipe aset dan path aset yang telah diselesaikan
  oleh AssetRegistry. Waktu modifikasi file tidak menjadi bagian kunci.
- Asumsi validitas: file aset tidak berubah selama satu ekspor/iterasi cache
  berlangsung. Karena cache hanya hidup selama iterasi tersebut, perubahan
  aset di antara ekspor berikutnya akan dibaca pada iterasi baru. Mengubah
  file aset di tengah ekspor tidak didukung dan dapat membuat frame berikutnya
  memakai hasil dekode yang tersimpan sebelum perubahan.
- Hanya hasil dekode sukses yang disimpan.
- Registry aset tetap dibangun melalui AssetRegistry; cache tidak mengganti
  validasi referensi, resolver path, atau metadata aset.
- Cache tidak dibagikan antariterasi, proyek, atau pemanggilan independen.

## Batas

Tidak ada perubahan pada encoder FFmpeg, CLI, kontrak JSON, urutan komposisi,
transformasi, rasterisasi, atau format keluaran. Cache tidak melakukan
pramuat dan tidak menyimpan seluruh frame.

## Catatan pengukuran lanjutan

_load_rig() masih mem-parsing rig karakter pada setiap frame. Biayanya belum
diukur. Jangan menambahkan cache rig sebelum benchmark terpisah mengukur
biaya parsing tersebut dan menunjukkan bahwa optimasi layak dilakukan.

## Verifikasi

Tes khusus memeriksa kesamaan byte pixel dengan jalur tanpa cache, serta
pengosongan cache ketika generator ditutup di tengah iterasi dan ketika render
melempar error.
