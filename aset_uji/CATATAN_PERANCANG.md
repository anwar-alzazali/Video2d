# Catatan perancang (pembanding independen)

Aset digambar terpisah dari kode dan sidecar. Sidecar WAJIB diukur dari file
SVG, lalu dibandingkan dengan titik niat desain di bawah. Selisih lebih dari
2 piksel berarti salah satu pihak keliru dan harus diselidiki, bukan diratakan.

Koordinat piksel lokal, (0,0) kiri-atas.

| Aset | Ukuran | Titik niat desain |
|---|---|---|
| badan | 80x120 | leher (40,14); bahu (40,14)*; pinggul (40,104) |
| kepala | 64x72 | dasar leher y=70; tengah leher y=64 |
| lengan-atas | 24x70 | bahu (12,12); siku (12,58) |
| lengan-bawah | 22x70 | siku (11,11); tangan (11,60) |
| paha | 28x90 | pinggul (14,14); lutut (14,76) |
| betis | 44x96 | lutut (22,13); pergelangan (22,82); telapak bawah y=94 |
| bangku | 120x70 | permukaan duduk (60,9); sisi kiri atas (2,2); sisi kanan atas (118,2); dasar kaki kiri (19,68) dan kanan (101,68) |

*Bahu pada badan hanya satu titik tengah; untuk tes kontak boleh dipakai
dua bahu (kiri/kanan) bila GPT menetapkan sendiri dari gambar, asal diukur.
Pivot sendi = titik sendi masing-masing bagian.
