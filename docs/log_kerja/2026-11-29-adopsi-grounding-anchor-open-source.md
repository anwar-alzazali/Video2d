# Log kerja — Grounding rig berbasis anchor dan audit renderer open source

Tanggal: 2026-11-29
Cabang: `tahap-1/fixture-visual`
PR: #36

## Referensi yang diperiksa

1. Godot Engine 4.5 `Skeleton2D` dan `Bone2D`:
   - Skeleton menyimpan hierarki tulang dan rest pose.
   - Rest transform setiap tulang relatif terhadap parent.
   - Pose override dinyatakan dalam ruang lokal tulang.
   - Sumber: https://docs.godotengine.org/en/4.5/classes/class_skeleton2d.html
     dan https://docs.godotengine.org/en/4.4/classes/class_bone2d.html
2. Implementasi Godot `scene/2d/skeleton_2d.cpp`:
   - Rest transform parent dikomposisikan dengan rest transform child.
   - Panjang dan sudut tulang dihitung dari posisi child dalam ruang lokal parent.
   - Sumber: https://github.com/godotengine/godot/blob/master/scene/2d/skeleton_2d.cpp
3. OpenBone runtime:
   - Matriks dunia tulang dihitung dari matriks parent dan transform lokal.
   - Attachment vertices dipetakan dari ruang lokal ke dunia memakai matriks tulang.
   - Runtime memiliki spesifikasi dan conformance fixtures lintas runtime.
   - Sumber: https://github.com/UXCentury/open-bone dan
     https://github.com/UXCentury/open-bone/blob/main/docs/runtime-spec.md

## Perbandingan dengan Video2d

- `CharacterRig._local_matrix` dan `_multiply` sudah menerapkan komposisi affine parent × local serta pivot.
- `CharacterRig.evaluate` mengevaluasi hierarki parent-before-child dan menghasilkan matriks dunia setiap node.
- `resolve_body_anchors` sudah dapat mengubah anchor anatomi lokal menjadi posisi dunia rig.
- Karena kemampuan tersebut sudah tersedia, tidak ada alasan menyalin runtime Godot/OpenBone atau mengganti backend Skia.
- OpenBone/Godot tidak diperlakukan sebagai sumber fitur auto-grounding yang tidak mereka klaim. Yang diadopsi adalah prinsip transformasi hierarki, rest/local pose, dan evaluasi titik lokal melalui matriks dunia.

## Temuan khusus PR #36

Fixture sebelumnya menempatkan instance karakter pada `y=240`, sementara permukaan tanah berada pada `y=800`. Tidak ada anchor telapak pada kedua node betis dan tidak ada assertion kontak tanah. Karena itu, CI dapat lulus meskipun karakter melayang.

## Perubahan

- Tambahkan anchor `telapak` pada geometri kedua node betis, pada koordinat lokal sepatu.
- Hitung posisi dunia kedua telapak melalui `resolve_body_anchors`.
- Hitung translasi instance dari selisih garis tanah dan posisi anchor telapak.
- Tegaskan kedua kaki memiliki tinggi kontak yang sama dan keduanya tepat menyentuh garis tanah setelah transformasi instance.
- Pertahankan Character System Python dan renderer Skia; tidak menyalin kode pihak ketiga.

## Batas

Ini adalah grounding fixture uji integrasi, bukan klaim bahwa seluruh scene production sudah memiliki solver foot-placement otomatis. Perluasan ke sistem penempatan karakter produksi harus menjadi perubahan kontrak terpisah dengan input bidang pijak eksplisit.

## Verifikasi

Menunggu GitHub Actions pada commit perubahan ini. PNG hasil render wajib diperiksa sebelum PR dinyatakan siap digabung.
