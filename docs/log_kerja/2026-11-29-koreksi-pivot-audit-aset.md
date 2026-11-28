# Log Kerja — Koreksi Pivot dan Audit Bukti Aset Tahap 4

Tanggal: 2026-11-29
Branch: `perbaikan/tahap-4-pivot-dan-bukti-aset`
Basis: `perbaikan/tahap-4-anchor-node-world` (PR #6)

## 1. Temuan awal

- `_local_matrix()` memetakan pivot lokal ke `x + pivot_x, y + pivot_y`, bukan ke `x/y`.
- Skrip diagnostik membangkitkan SVG humanoid, stickman, dan properti dari string/koordinat Python.
- Skrip kontak menghitung posisi cangkir/pedang/kursi/meja berdasarkan anchor karakter, sehingga jarak nol dapat direkayasa.
- Repository belum menyediakan aset sumber visual independen beserta sidecar anchor untuk membuktikan kontak lintas aset.
- `$id` schema masih menunjuk `specs/schema/project.schema.json`, padahal file berada di `src/video2d/schema/project.schema.json`.
- README masih menyatakan Tahap 0 sebagai status proyek.

## 2. File diperiksa

- `src/video2d/characters/rig.py`
- `src/video2d/characters/model.py`
- `src/video2d/characters/anchors.py`
- `src/video2d/characters/kinematics.py`
- `src/video2d/titik_kait.py`
- `src/video2d/assets/anchors.py`
- `src/video2d/assets/registry.py`: mendukung pivot eksternal sidecar hanya dengan izin eksplisit dan alasan nonkosong.
- `tests/test_assets.py`: menguji pivot eksternal tanpa izin, dengan alasan, dan izin tanpa alasan.
- `docs/TAHAP_3_SCENE_ASSET.md`: dokumentasikan kontrak pivot eksternal.
- `src/video2d/assets/registry.py`
- `src/video2d/rendering/skia_backend.py`
- `src/video2d/scene/model.py`
- `tests/test_characters.py`
- `tests/test_character_kinematics.py`
- `tests/test_universal_anchors.py`
- `docs/TAHAP_4_CHARACTER_SYSTEM.md`
- `docs/DESAIN_GEOMETRI_ANCHOR_RIG.md`
- `docs/ROADMAP.md`
- `README.md`
- `.github/workflows/ci.yml`
- Seluruh skrip diagnostik visual yang terhubung ke workflow.

## 3. File diubah

- `src/video2d/characters/rig.py`: koreksi rumus matriks lokal dan wajibkan bounds geometri bila node memiliki anchor.
- `tests/test_characters.py`: perbarui fixture koneksi nonzero pivot sesuai kontrak; tambah validasi anchor wajib memiliki bounds dan koordinat finite.
- `tests/test_universal_anchors.py`: ubah tes integrasi agar mengukur endpoint independen; gunakan `align_anchor_assets()` untuk satu alignment yang disengaja.
- `tests/test_pivot_affine.py`: tambah uji sudut 0/90/180, skala seragam/non-uniform, dan parent-child.
- `docs/DESAIN_GEOMETRI_ANCHOR_RIG.md`: tegaskan rumus pivot.
- `src/video2d/schema/project.schema.json`: koreksi `$id` ke lokasi schema aktual.
- `.github/workflows/ci.yml`: keluarkan pembuktian visual sintetis dari CI; artefak kosong tidak diperlakukan sebagai error palsu.
- `docs/TAHAP_4_CHARACTER_SYSTEM.md` dan `docs/ROADMAP.md`: catat status audit dan gerbang yang belum terpenuhi.
- `README.md`: selaraskan status proyek dan dokumentasi.

## 4. Skrip diagnostik yang dihapus

Skrip berikut menggambar aset pengganti melalui kode Python dan tidak boleh menjadi bukti:
- `scripts/render_character_showcase.py`
- `scripts/render_character_rig_diagnostics.py`
- `scripts/render_character_flexibility_diagnostics.py`
- `scripts/render_universal_anchor_diagnostics.py`
- `scripts/render_anchor_contact_proof.py`

## 5. Masalah diperbaiki

Rumus transformasi sekarang:
`T(x,y) · R(θ) · S(sx,sy) · T(-pivot_x,-pivot_y)`.
Pivot lokal dipetakan ke posisi parent `x/y`. Pengujian lama yang mengandalkan konvensi translasi sebelumnya diperbarui.

## 6. Tes dan CI

Tes ditambahkan/diperbarui untuk:
- rotasi 0°, 90°, dan 180°;
- skala seragam dan non-uniform;
- transformasi parent-child;
- pivot lokal yang harus tetap berada tepat pada posisi parent;
- anchor karakter wajib memiliki bounds dan koordinat finite;
- endpoint sidecar diuji secara independen, tanpa menyetel seluruh posisi properti agar jaraknya nol;
- satu pasangan yang perlu diselaraskan menggunakan `align_anchor_assets()` milik engine.

Pada commit `5a16b627e3e327faeaddfbf6a0befcfcd9d1ee61`, GitHub Actions run `46196057690` dan `46196055063`: job test dan benchmark keduanya sukses. Run `46196055063` mengunggah laporan benchmark saja; tidak ada artefak visual.

Pada commit sebelumnya `aec3a328a90b09ecfdb41ef2073f69cbad7de5ca`, GitHub Actions run `46195898903`:
- job test: **97 passed** (0.79 detik);
- job benchmark: **success**.

CI yang sukses tersebut tidak menghasilkan bukti visual karakter/properti; benchmark renderer bukan pemeriksaan visual Tahap 4. Perubahan terakhir setelahnya menambah validasi pivot eksternal sidecar dan sedang menunggu CI baru.

## 7. Artefak visual

Tidak ada artefak visual Tahap 4 yang dihasilkan pada perubahan ini. Aset karakter, properti, dan lingkungan sumber beserta sidecar belum tersedia di repository. Menghasilkan gambar pengganti akan melanggar aturan tugas.

## 8. Masalah tersisa

- Perlu audit lanjutan kontrak metadata anchor, kompatibilitas, kapasitas, dan integrasi semua jenis aset; perubahan pivot eksternal sidecar perlu CI.
- Perlu fixture aset sumber independen (berkas aset + sidecar) dari sumber yang disediakan, bukan gambar yang dibuat kode.
- Perlu bukti kontak lintas instance dari transformasi masing-masing aset.
- Perlu memeriksa artefak visual aktual setelah aset tersedia.
- Perlu memastikan seluruh suite tes lulus pada head terbaru.

## 9. Status kriteria kelulusan

- Transformasi pivot rig: diperbaiki dan CI head sebelumnya lulus; validasi pivot eksternal sidecar ditambahkan dan menunggu CI baru.
- Hierarki karakter dan IK: fondasi tersedia, audit dan CI head terbaru belum selesai.
- Universal Anchor lintas aset: fondasi kode tersedia, bukti sidecar aktual belum lengkap.
- Kontak independen: belum terbukti.
- Renderer Skia produksi: implementasi tersedia, inspeksi visual aset aktual tertunda.
- Larangan gambar manual: skrip pembuat aset sintetis dikeluarkan dari workflow dan branch perbaikan.
- Dokumentasi: status dan rumus pivot diperbarui.
- Tahap 4: **BELUM LULUS**.

## 10. PR dan commit

- PR dasar #5: Character System, tetap terbuka sebagai draft.
- PR #6: adapter anchor multi-node, tetap terbuka dan tidak di-merge.
- Branch perbaikan ini ditumpuk di atas head PR #6.
- PR #7 dibuat sebagai draft di atas PR #6: https://github.com/anwar-alzazali/Video2d/pull/7. Head terbaru harus menunggu hasil CI.
