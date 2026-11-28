# Log Kerja — Perbaikan Anchor Multi-Node Tahap 4

Tanggal: 2026-11-29

## Temuan yang ditindaklanjuti

Adapter `anchor_asset_from_rig` hanya menerima satu `node_id`. Jika anchor anatomi dari beberapa ruas (misalnya panggul, telapak tangan, lutut, dan telapak kaki) digabung memakai satu matriks, anchor pada ruas selain node tersebut akan memakai transformasi yang salah. Matriks render karakter sendiri dievaluasi per node.

## Perubahan

- Menambahkan `anchor_assets_from_rig` untuk membentuk satu `AnchorAsset` per node yang memiliki anchor.
- Setiap aset memakai matriks dunia hasil evaluasi node masing-masing, lalu dikomposisikan dengan matriks instance yang sama.
- Metadata anchor opsional dapat diberikan per node tanpa mengubah koordinat lokal geometri.
- Mengekspor adapter dari paket `video2d.characters`.
- Menambahkan tes untuk hierarki torso-lengan dan transformasi instance non-uniform.

## Batas validasi

Perubahan ini memperbaiki fondasi pengambilan koordinat anchor lintas node. Ini belum membuktikan bahwa ilustrasi anatomi dan properti pada artefak universal-anchor yang ada merupakan geometri yang sama dengan sumber render: skrip diagnostik lama masih membuat SVG kosong dan menggambar bentuk manual terpisah. Bukti visual tersebut tetap harus dianggap belum lulus sampai fixture diganti menjadi aset yang benar-benar dirender oleh backend Skia dan overlay anchor diambil dari matriks evaluasi yang sama.

Tes dan artefak CI dari PR perbaikan ini wajib diperiksa sebelum menyatakan Tahap 4 lulus.

## Bukti render tambahan

- Menambahkan `scripts/render_anchor_contact_proof.py`.
- Skrip memakai fixture `pemeran.json` yang dihasilkan oleh `render_character_showcase.py`, merender humanoid pose duduk serta SVG properti melalui `render_scene`, lalu menumpangkan marker dari `anchor_assets_from_rig` pada frame yang sama.
- Workflow CI kini menjalankan skrip tersebut sebagai pengganti diagnostik sintetis lama.
- Gambar ini membuktikan korespondensi overlay anchor terhadap frame humanoid aktual. Posisi properti pada komposisi ini belum diklaim sebagai kontak tervalidasi; verifikasi kontak geometris tetap menjadi pekerjaan terbuka.
- Workflow CI run: 46191883474; pemeriksaan awal menunjukkan job test berjalan dan benchmark antre.

## Hasil CI dan koreksi berikutnya

- Run 46192159273: job test lulus; job benchmark gagal pada langkah render bukti anchor.
- Penyebab terukur dari log: ID aset `kursi` bertabrakan dengan ID fixture yang sudah dimuat ke `AssetRegistry`.
- Memperbaiki skrip bukti dengan namespace `proof-` untuk ID properti agar tidak menimpa identitas aset fixture.
- Kegagalan ini bukan kegagalan tes runtime anchor; ini kegagalan integrasi fixture pada skrip bukti. Run berikutnya wajib memverifikasi skrip setelah perbaikan.
