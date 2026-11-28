# Log kerja — Penyelarasan Character System di atas main

Tanggal: 2026-11-29

- Character System dipindahkan di atas main setelah fondasi, kontrak, renderer, dan Scene/Asset System digabung.
- Rebase mempertahankan seluruh perubahan rig, pose, transformasi, anchor, IK, renderer Skia, pengujian, dan diagnostik pada PR ini.
- Tes lengkap dan benchmark/diagnostik yang disediakan workflow harus lulus pada commit terbaru sebelum merge.
- Pemeriksaan visual fixture pada tahap ini hanya bukti perilaku teknis; bukan klaim aset produksi.
