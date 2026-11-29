# Tahap 9 — Validasi Produksi

## Tujuan
Membuktikan pipeline dapat dipakai pada lebih dari satu proyek, adegan, dan beban ekspor yang lebih panjang. Tahap ini memvalidasi sistem yang ada; bukan alasan menambah format JSON, plugin, audio, atau lapisan abstraksi baru.

## Matriks validasi
| Area | Bukti | Kriteria lulus |
|---|---|---|
| Variasi proyek | Proyek 1.0.0 dan 1.1.0, ukuran kanvas dan FPS berbeda | Frame, dimensi, FPS, dan urutan adegan sesuai kontrak |
| Penggunaan ulang aset | ID aset sama dipakai instance berbeda pada adegan berbeda | Isi visual muncul pada kedua adegan tanpa berbagi transformasi |
| Determinisme frame | Iterasi ulang FrameSequence | Indeks dan byte RGBA identik |
| Determinisme ekspor | Dua MP4 dari input sama didekode menjadi RGBA | Byte frame hasil decode identik |
| Beban panjang | 300 frame, dua adegan, 320x180, 30 FPS | FFprobe: H.264, 300 frame, durasi 10 detik, dimensi dan FPS tepat |
| Memori | tracemalloc selama ekspor streaming | Catat peak alokasi Python; bukan klaim total RSS/native memory |
| Kegagalan | Tes encoder Tahap 8 | Output lama tidak rusak dan file sementara dibersihkan |

## Temuan arsitektur yang perlu dipantau
render_scene membangun AssetRegistry untuk setiap frame dan mendekode aset saat menggambar. Penggunaan ulang ID aset saat ini membuktikan kebenaran referensi dan konsistensi instance, tetapi belum membuktikan cache dekode lintas frame. Jangan mengklaim cache aset atau efisiensi reuse sebelum ada pengukuran dan desain lifecycle yang teruji.

Batas memori benchmark: tracemalloc hanya mengukur alokasi Python. Memori native Skia/Pillow dan proses FFmpeg tidak seluruhnya tercakup; pengukuran RSS proses terpisah diperlukan sebelum menetapkan anggaran memori produksi.

## Batas cakupan
- Tidak mengubah JSON Schema 1.0.0/1.1.0.
- Tidak menambah audio, subtitle, mixing, transisi visual, atau multi-track.
- Tidak mengklaim kualitas artistik aset hanya dari keberhasilan encoding.
- Tidak menganggap penggunaan ulang aset berarti cache tersedia.
- Hasil benchmark adalah pengukuran runner CI, bukan jaminan performa semua perangkat.

## Gerbang penyelesaian
Tahap 9 baru selesai setelah tes validasi produksi dan benchmark 300 frame lulus di CI, metadata MP4 diverifikasi, laporan memori dibaca dengan batas pengukuran yang jelas, dan dokumentasi menyebutkan kemampuan serta keterbatasan yang benar-benar teruji.
