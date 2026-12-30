# Gaya Pixelrun

## Bahan

| Unsur | Nilai |
|---|---|
| Kisi | 216 x 384 sel, 5 px per sel, tanpa penghalusan |
| Langit siang | `#e8431c` ke `#ffe79a`, enam pita dengan dither Bayer 4x4 |
| Langit gelap | `#1d1233` ke `#e2501f` |
| Garis luar / kertas | `#1d1233` / `#fff1cf` |
| Pelari | `#2ee6d0`, satu-satunya warna dingin di layar |
| Bahaya / penekanan | `#d8322a` / `#ffd65c` |
| Huruf | Jersey 10; dialog 136 px (`talk`) atau 106 px (`play`), menyusut sampai muat |

## Pembicara

Terang-gelap wajah dipetakan ke delapan warna senja dengan dither, lalu diberi garis krem satu sel. Detailnya cukup dari wajah selebar 200 px, jadi rekaman kecil tetap tajam. Kalau wajah terlalu gelap, naikkan `gain` (bawaan 1,25).

## Gerak

- Pelari 8 frame per putaran, langkahnya mengikuti `speed`.
- Caption diketik per huruf, paling lama 0,18 detik per kata.
- Transisi: ubin 24 sel menutup lalu membuka, 0,17 detik per arah.
- Judul jatuh 0,22 detik. Getaran layar 0,35 detik.
- Garis pindai tipis di seluruh layar.

## Susunan cerita

1. `talk` + judul besar dari kata kunci pertama; saat kata beratnya diucapkan, judul jatuh.
2. Pelari menabrak kotak tanya: rasa penasaran.
3. Masalah di dunia nyata: `office`, `compare`.
4. Bos muncul dalam tema gelap, lalu naik tingkat.
5. Akibatnya: `lose`, lalu layar `stats`.
6. Waktu berjalan cepat: `calendar`.
7. Kegelapan mengejar, `gauge` naik, `treadmill` rusak: inti pesannya.
8. `talk` untuk kalimat penutup, logo tersusun dari balok yang jatuh.

Tidak semua langkah wajib. Ambil yang ada di ucapan.

## Ruang (sel)

Status y 22-36, judul y 44-82, adegan y 44-250, dialog y 268-334. Bagian bawahnya kosong untuk tombol aplikasi.
