# Motion System Video2d

## Status

Implementasi inti berada di `video2d.motion` dan telah digabung ke `main` melalui PR #16. CI pada commit merge `59987f39563dca4ff02c2ec0717ed6c09ef257c1` lulus untuk job `test` dan `benchmark` (run `46216422667`).

Motion System mengevaluasi keadaan dari frame integer absolut; tidak menyimpan posisi frame sebelumnya dan tidak memakai waktu sistem. Renderer Skia hanya menerima keadaan hasil evaluasi.

**Status penerimaan:** penerimaan end-to-end dengan aset sumber independen telah dijalankan dan diperiksa melalui CI. Demo memakai tujuh SVG CC0 karakter/properti yang disimpan terpisah dari kode, masing-masing dengan sidecar anchor aktual. `render_scene()` membangun AssetRegistry, menyelesaikan aset dari SceneInstance, lalu merender melalui Skia pada frame 0, 15, dan 29. Ini memenuhi validasi teknis Motion System; aset demo tetap aset uji, bukan aset produksi atau tolok ukur kualitas seni.

## API utama

- `Motion.from_dict(data)`: memvalidasi definisi gerakan.
- `MotionEvaluator(motions)`: memvalidasi ID dan kepemilikan track.
- `MotionEvaluator.evaluate(frame)`: menghasilkan `MotionFrame`.
- `MotionFrame.by_target()`: mengomposisikan properti berdasarkan prioritas dan mode.
- `apply_motion_to_scene(scene, frame)`: membuat Scene baru dengan transformasi instance yang sudah dievaluasi.
- `CharacterRig.evaluate(pose_id, node_transforms)`: menggabungkan delta node dengan pose tanpa memutasi definisi.
- `render_scene(project, scene, root, frame=n)`: mengevaluasi `scene.motions` dan mengirim hasil ke backend Skia.
- `anchor_assets_for_scene_instance(..., node_transforms=...)`: menyelesaikan anchor dari transformasi rig hasil gerakan.

## Bentuk data

Gerakan didefinisikan di dalam objek adegan pada kontrak proyek 1.1.0:

```json
{
  "version": "1.1.0",
  "scenes": [{
    "id": "adegan-1",
    "duration_frames": 60,
    "instances": [
      {"id": "bola-1", "asset": "bola", "layer": 1}
    ],
    "motions": [{
      "id": "bola-menggelinding",
      "duration_frames": 60,
      "tracks": [{
        "target_instance": "bola-1",
        "property": "x",
        "priority": 0,
        "blend": "replace",
        "keyframes": [
          {"frame": 0, "value": 100, "interpolation": "ease_in_out"},
          {"frame": 30, "value": 500, "interpolation": "linear"},
          {"frame": 59, "value": 900}
        ]
      }]
    }]
  }]
}
```

Akar proyek tetap memerlukan `project` dan `assets` sesuai kontrak lengkap. Contoh di atas hanya memperlihatkan bagian adegan yang memuat motion.

## Semantik

- Frame adalah integer lokal adegan dan memakai rentang `[0, duration_frames)`.
- Keyframe wajib terurut naik, unik, dan berada sebelum akhir durasi gerakan.
- Satu keyframe menghasilkan nilai konstan. Sebelum keyframe pertama dan sesudah keyframe terakhir, nilai batas ditahan.
- Interpolasi milik keyframe kiri untuk interval menuju keyframe berikutnya.
- `step` menahan nilai kiri hingga batas akhir interval; `linear` memakai (t); `ease_in` memakai (t^2); `ease_out` memakai (1-(1-t)^2); `ease_in_out` memakai (3t^2-2t^3).
- `replace` menetapkan nilai pada prioritasnya. Prioritas lebih tinggi dievaluasi setelah prioritas lebih rendah. `add` hanya tersedia untuk `x`, `y`, dan `rotation_deg`; ia menambahkan offset pada nilai replace atau transformasi dasar bila tidak ada replace. Pada prioritas sama, replace diterapkan sebelum add. Skala dan opacity hanya mendukung replace.
- Dua track replace untuk target, properti, dan prioritas sama ditolak.
- Track instance memakai nilai transformasi Scene. Track node rig memakai delta lokal: posisi dan rotasi dijumlahkan, skala dikalikan.
- Track node hanya untuk aset rig. Opacity per-node belum didukung.
- Setelah `duration_frames` gerakan berakhir dan tidak lagi menulis properti; transformasi dasar Scene kembali menjadi sumber nilai. Ini adalah perilaku release, bukan hold permanen.

## Anchor dan batas constraint

Anchor benda mengikuti transformasi instance yang dihasilkan `apply_motion_to_scene`. Anchor karakter dapat dievaluasi memakai `node_transforms` yang sama dengan CharacterRig. Constraint pasangan yang sudah didukung akan divalidasi oleh rig/Universal Anchor. Belum ada solver global multi-constraint, collision detection, atau retensi koneksi dinamis lintas beberapa benda. Gerakan yang memutus sambungan rig yang dideklarasikan ditolak oleh validasi CharacterRig, bukan diperbaiki otomatis.

## Kompatibilitas

- Proyek 1.0.0 tetap menggunakan struktur lama dan tidak boleh memuat `motions`.
- Proyek dengan `motions` wajib memakai versi 1.1.0.
- Properti tak dikenal ditolak oleh JSON Schema.
- Migrasi dari 1.0.0 ke 1.1.0 harus eksplisit; tidak ada perubahan versi otomatis.

## Bukti dan batas penerimaan

Bukti CI untuk PR #16 dan merge ke `main` mencakup:
- Frame demo awal, tengah, dan akhir yang dirender melalui jalur Skia; artefak visual dan evaluasi transformasinya telah diperiksa.
- Benchmark Motion untuk track tunggal, komposisi 200 track, rig 200 node, 100 instance, dan evaluasi frame berulang.
- Benchmark jalur produksi `video2d.rendering.render_scene()` pada backend Skia.

Hasil benchmark adalah pengukuran pada runner GitHub Actions, bukan jaminan latensi universal. Benchmark renderer tersebut mengukur jalur produksi Skia, bukan perbandingan Pillow dan Skia.

**Penerimaan end-to-end terpenuhi:** aset CC0 independen beserta sidecar anchor aktual dimuat melalui AssetRegistry dan SceneInstance, kemudian dirender dengan `render_scene()` pada Skia. Artefak frame awal/tengah/akhir dan `evaluations.json` dari CI run `46217065044` telah diperiksa. Transformasi karakter bergerak dari x=90 ke 125 ke 165; anchor panggul mengikuti x=130 ke 165 ke 205; bangku bergerak dari x=360 ke 330 ke 300 dan anchor permukaan duduk mengikutinya. Bukti ini memverifikasi jalur gerak dan anchor pada aset uji independen. Ini tidak menyatakan kualitas aset produksi telah tervalidasi.
