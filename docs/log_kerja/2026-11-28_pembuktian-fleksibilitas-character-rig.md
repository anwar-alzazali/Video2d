# Log kerja — Pembuktian fleksibilitas dan ketahanan Character Rig 2D

Tanggal: 2026-11-28  
Repository: `anwar-alzazali/Video2d`  
PR: #5 — `fondasi/tahap-4-character-system`

## Audit awal

- PR #5 terbuka, berstatus draft, dan tidak di-merge.
- Head awal yang diaudit: `b8f97fff4d2f6a8c16d331aff21167d625f8c161`.
- CI awal: run `46149660903`, status sukses.
- Implementasi telah memiliki CharacterDefinition/CharacterRig, hierarki transformasi, lima alias titik kait, solver IK dua ruas, renderer Skia, fixture humanoid, dan lembar diagnostik.
- Kekurangan yang terlihat: belum ada fixture stickman; lembar diagnostik utama baru menampilkan empat kategori pose; fixture humanoid showcase belum memiliki pose menjangkau berbasis IK dalam katalog pose; visual kepalan masih terbaca sebagai tangan terbuka; pose silang belum benar-benar menyilangkan lengan.
- Dokumentasi arsitektur bertentangan mengenai apakah Skia sudah menjadi backend utama.

## Perubahan

1. `rig.py`: pengurutan komposisi global kini memakai `render_order`/nilai urutan gambar lalu urutan deklarasi node. Tidak lagi memakai urutan depth-first traversal sebagai pemutus seri.
2. `model.py`: menerima `render_order` sebagai nama konseptual baru dan tetap mendukung `draw_order` lama.
3. `tests/test_characters.py`: menambahkan regresi untuk node bersaudara dan turunan lintas kedalaman dengan urutan deklarasi yang berbeda dari traversal hierarki.
4. `tests/test_character_flexibility.py`: menambahkan tes kontrak yang sama pada fixture stickman dan humanoid, solver IK umum, determinisme, dan tidak adanya mutasi definisi.
5. `scripts/render_character_showcase.py`: memperkuat sudut fleksi jari untuk pose mengepal/menunjuk dan menambahkan pose gabungan condong-menyilang.
6. `scripts/render_character_flexibility_diagnostics.py`: menambahkan fixture stickman, pose menjangkau yang dihitung IK untuk humanoid, serta lembar perbandingan, enam pose, detail tangan, occlusion, dan pose stickman. Frame dibuat lewat `render_scene`/Skia; Pillow hanya menyusun lembar bukti.
7. `.github/workflows/ci.yml`: menjalankan skrip diagnostik fleksibilitas setelah showcase dan diagnostik IK.
8. Dokumentasi `ARSITEKTUR.md`, `ROADMAP.md`, `DESAIN_GEOMETRI_ANCHOR_RIG.md`, dan `TAHAP_4_CHARACTER_SYSTEM.md` diselaraskan mengenai kontrak rig, titik kait, IK, render order, backend Skia, dan batas Motion System.

## Commit perubahan

- `ee31819d50c0cd463c8bfe1401566ba15cb383ad` — perbaikan urutan gambar global.
- `c851a33a5e0192a0cf6cf81b0674c9427c8b980a` — dukungan alias `render_order`.
- `41adf549812d83245ab4a73cc824a9af1ce6a965` — tes urutan gambar.
- `57b37689ab76f3518c1940fa2cf5858c66d56607` — tes fleksibilitas lintas bentuk.
- `d6c38fcf60b196c608b97d707a8c883e7fcd7eae` — perbaikan pose tangan dan silang.
- `80ac2c8747f9779f8f76bdd16021bff12bfea425` — skrip diagnostik fleksibilitas Skia.
- `fe0e126e636ee43b1553f76ae7ed33be6003cdc9` — integrasi skrip diagnostik ke CI.
- `7bb44db427c53a378c0fcaae40797d714fc6aa95` — penyelarasan arsitektur dan backend.
- `11a4c44076168b9bc1c8a094cd4dc9be3d3e5f98` — pembaruan gerbang roadmap.
- `cae7e3e3fd985725114ac27fee85ca19b0e7f941` — pembaruan desain geometri/anchor.
- `a0368221780b3ddbed6b4d20e0d7ce5fcc6f57a6` — pembaruan dokumen Tahap 4.

## Perbaikan lanjutan setelah inspeksi visual

Inspeksi artefak awal menemukan beberapa masalah visual yang kemudian diperbaiki:
- Render order lengan dibuat berbeda: lengan kiri berada di belakang torso, lengan kanan di depan; lengan bawah kiri dinaikkan ke depan torso untuk memperlihatkan overlap silang.
- Pose tangan dekat wajah diturunkan agar telapak berada di sisi wajah, bukan menutup mata.
- Sudut jari pada pose mengepal diperkuat; pose menunjuk mempertahankan telunjuk terulur dan melipat jari lain.
- Sudut siku pose condong-menyilang diperbaiki agar kedua lengan saling melintas.
- Skala stickman diperbesar pada lembar perbandingan; pose silang stickman disesuaikan agar siku terlihat.
- Anchor tambahan `center`, `palm`, dan `sole` dipakai untuk memetakan body_center, titik tangan, dan titik kaki secara anatomis.
- Buffer hasil decode aset disalin ke `skia.Data` sebelum `Image.MakeFromEncoded`. Perbaikan ini menyelesaikan regresi render raster rig yang terdeteksi oleh tes reuse definisi karakter.

## Status verifikasi akhir

**CI: SUKSES**

- Head PR: `df5799cfa9729035fa5e82e44492ba5fe3738768`.
- Workflow run: `46152161895` — [GitHub Actions](https://github.com/anwar-alzazali/Video2d/actions/runs/46152161895).
- Job `test`: sukses, **61 tes lulus** (`61 passed in 0.59s`).
- Job `benchmark`: sukses; render fixture, diagnostik IK, dan skrip fleksibilitas semuanya selesai.
- Artefak: `benchmark-renderer-a9cf43f24c8c65105a694a824873a3dcf57c3649`, tersedia pada halaman run di atas.
- Artefak visual diperiksa langsung: perbandingan stickman/humanoid, enam pose humanoid, pose stickman, detail tangan, occlusion, serta rangka/anchor/IK. Frame berasal dari backend Skia; Pillow hanya menyusun lembar.
- Status PR tetap terbuka dan tidak di-merge.

## Hasil inspeksi visual

- Stickman dan humanoid menggunakan kontrak rig dan jalur renderer yang sama, tetapi geometri dan proporsinya berbeda.
- Enam kategori pose humanoid berhasil dirender. Pose menjangkau menggunakan hasil solver IK; pose mengepal dan menunjuk memiliki siluet berbeda.
- Pose duduk memperlihatkan fleksi pinggul dan lutut serta overlap paha/betis. Pose condong-menyilang memperlihatkan lengan depan dan belakang yang melintas di atas torso.
- Lembar diagnostik menunjukkan lima titik kait tubuh, pivot, anchor, serta target IK tangan dan kaki.
- Pose stickman memperlihatkan berdiri, tangan terangkat, siku menekuk, menjangkau, melangkah, duduk/menekuk lutut, dan gerak badan sederhana.

## Kekurangan yang masih tersisa

- Pose duduk masih berupa pose duduk stilisasi tanpa properti kursi; hal ini disengaja karena sistem interaksi benda/kursi berada di luar lingkup.
- Bentuk kepalan dan jari sudah terbukti sebagai geometri terpisah, tetapi belum merupakan model tangan anatomis deformable atau sistem finger animation yang lengkap.
- IK telah menjadi fondasi untuk target anatomi; interpolasi gerak, timeline, dan blending pose tetap harus dibangun di Motion System.
- Belum ada deformasi mesh/skinning, editor karakter, ekspor video lengkap, atau interaksi benda.

**Kesimpulan:** kriteria penerimaan Character System untuk fleksibilitas stickman/humanoid, pose, tangan, anchor, IK, render order, tes, dokumentasi, dan artefak CI telah terpenuhi. Tahap 4 siap menjadi fondasi Motion System. PR #5 tetap tidak di-merge sesuai instruksi.
