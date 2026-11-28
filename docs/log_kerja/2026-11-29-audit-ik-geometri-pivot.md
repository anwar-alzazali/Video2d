# Log kerja — Audit IK, dimensi rig, dan tipe pivot

Tanggal: 2026-11-29

## Dasar audit

CI PR #8 pada run 46196470834 lulus untuk job test dan benchmark. Audit berikutnya menelusuri solver IK, parser CharacterNode, validasi aset rig, dan jalur render Skia.

## Temuan

1. Saat target IK berimpit dengan root, implementasi lama menghitung cross product pole terhadap dirinya sendiri sehingga sisi tekukan tidak mengikuti pole.
2. Renderer rig tidak membandingkan geometry.width/height node dengan ukuran citra hasil decode.
3. validate_assets tidak mewajibkan bounds lokal pada node yang memiliki aset visual.
4. Parser CharacterNode memakai bool() untuk allow_external_pivot. String "false" dapat berubah menjadi True; alasan pivot juga belum dipastikan bertipe teks.

## Perubahan

- characters/kinematics.py: penanganan target-root degenerat dengan garis target bantu tegak lurus pole; arah tekukan menghadap pole. Jika pole juga berada di root, bend_direction menjadi fallback.
- characters/rig.py: node visual wajib memiliki bounds; bounds dibandingkan dengan sidecar; helper validasi ukuran citra aktual disediakan.
- rendering/skia_backend.py: dimensi citra setiap node rig diperiksa setelah decode dan sebelum digambar.
- characters/model.py: allow_external_pivot harus boolean JSON dan external_pivot_reason harus teks.
- tests/test_kinematics.py: kasus pole, target-root, ukuran citra dan bounds.
- tests/test_characters.py: fixture aset valid kini menyatakan geometri; tes tipe metadata pivot.
- docs/TAHAP_4_CHARACTER_SYSTEM.md: temuan dan kontrak diperbarui.

## Verifikasi

- CI PR #8 run 46196470834: test sukses dan benchmark sukses.
- CI PR #9: belum ada hasil yang terkonfirmasi pada saat log ditulis.
- Tidak ada aset humanoid/properti sintetis yang dibuat.
- Belum ada bukti visual aktual; aset sumber independen dan sidecar belum tersedia.

## Status

PR ini bertumpuk di atas PR #8. Belum di-merge. Tahap 4 tetap BELUM LULUS sampai CI head terbaru lulus, integrasi renderer diuji dengan aset sumber nyata, dan audit kontrak tersisa diselesaikan.
