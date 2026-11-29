# Motion System Video2d

## Status

Implementasi awal berada di `video2d.motion`. Motion System mengevaluasi keadaan dari frame integer absolut; tidak menyimpan posisi frame sebelumnya dan tidak memakai waktu sistem. Renderer Skia hanya menerima keadaan hasil evaluasi.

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

## Bukti dan batas status

Tes integrasi memakai fixture citra untuk memeriksa transformasi dan jalur Skia. Fixture tersebut bukan bukti kualitas aset produksi. Bukti visual penerimaan wajib memakai aset sumber independen melalui AssetRegistry, lalu dirender oleh `render_scene()`. Sampai artefak itu dihasilkan dan diperiksa dari CI, tahap ini belum boleh dinyatakan selesai.
