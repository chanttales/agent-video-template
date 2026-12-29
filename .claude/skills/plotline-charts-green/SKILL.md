---
name: plotline-charts-green
description: Ubah klip talking-head menjadi video vertikal 9:16 yang diceritakan lewat satu garis grafik berjalan - pembicara berwarna di depan grafik hijau, layar banjir merah saat jatuh, hijau pucat saat tumbuh pelan, caption per kata dengan label harga, dan ilustrasi penjelas (chat, free float, komisi, kail). Pakai untuk klip soal uang, saham, investasi, bisnis, risiko, atau cerita apa pun yang punya naik-turun, atau saat pengguna minta gaya "plotline", "grafik", "explainer finansial". Untuk tipografi raksasa hitam-putih-merah pakai loudword-kinetics-red.
---

# Plotline Charts Green

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong atau diubah.

Ide intinya: **alur cerita = garis harga.** Satu garis berjalan dari detik pertama sampai kartu penutup. Baca `references/gaya.md` sebelum menyusun adegan.

## Alur

`K` = folder skill ini, `P` = folder kerja, `V` = video. `export NODE_PATH=$(npm root -g)` bila Playwright terpasang global.

1. Sekali saja: `bash K/scripts/setup.sh`
2. `python3 K/scripts/transcribe.py V P/words.json --lang id`, lalu `python3 K/scripts/matte.py V P/speaker` (berwarna). Mic bolong: tambah `--keep x,y,w,h`.
3. Baca transkrip utuh. Betulkan salah dengar lewat `fix` (indeks -> teks, `""` = sembunyikan) dan waktu lewat `time`. Kata bertanda `check` wajib dicek. Potongan yang maknanya janggal ditranskrip ulang sendiri. Yang tetap ragu, laporkan ke pengguna.
4. Lihat lembar frame sumber. Kalau ada sisipan atau ganti sudut kamera di tengah klip, tutup rentangnya dengan `freeze` dan pakai layout `out`.
5. Salin `K/assets/tachverse-*.svg` ke `P`, susun `P/project.json`. Contoh yang bisa langsung dirender: `assets/contoh-*.json`.
6. Pratinjau: `node K/scripts/render.mjs P V x --stills 0,1.5,... P/st && python3 K/scripts/sheet.py P/st P/st.jpg`. LIHAT hasilnya: satu frame per ilustrasi, satu di tengah tiap perpindahan.
7. Render: `node K/scripts/render.mjs P V hasil.mp4`, lalu periksa frame dari MP4 jadinya.

## project.json

- `beats[]`: `at`, `theme` (`up` `crash` `calm`), `layout` (`hero` wajah besar, `punch` lebih dekat, `card` wajah di kartu + ruang ilustrasi, `out` tanpa wajah), `move` (detik), `capWidth`. Ganti tema otomatis memicu transisi batang.
- `chart`: `price` [[detik, 0-1]], `noise`, `window` (detik yang terlihat; membesar = zoom out), `head` (posisi x ujung garis), `opacity`, `marks[]` (label di garis), `projection` (garis putus-putus ke depan).
- `widgets[]` (`at`, `to`): `headline` (`text`), `squeeze` (`steps` [[detik, lebar]]), `bubbles` (`items` text/at/x/y/r), `chat` (`from`, `items`), `coins`, `float` (`reveal`, `pull`, `puller`, `legend`), `volume` (`label`, `base`), `hook`.
- `breaks`: indeks kata yang memulai caption baru. `shake`: [[detik, kekuatan]]. `freeze`: [[mulai, akhir]].
- `sfx[]`: `pop` `thud` `wipe` `rise` `drop`. Ilustrasi dan transisi sudah berbunyi sendiri.
- `header`, `states` (teks kanan per tema), `logo`, `endcard` (`at`, `theme`, `wordmark`, `size`), `themes` untuk menimpa warna.
- `speakerFrames` = jumlah file di `P/speaker`. `duration` = akhir ucapan + sekitar 2 detik.

## Aturan

- Grafik ini ilustrasi. Pertahankan label "Ilustrasi, bukan data pasar", jangan beri angka, nama saham, atau persentase yang tidak diucapkan.
- Teks di ilustrasi diambil dari ucapan. Kalau menambah kalimat contoh (misalnya gelembung tawaran), buat generik dan beri tahu pengguna.
- Satu ilustrasi per gagasan. Saat ilustrasi tampil, layout `card`; saat emosi, `hero` atau `punch`.
- `crash` paling banyak sekali per video. Efeknya hilang kalau diulang.
- Mulai perpindahan layout di jeda bicara.
- Merek bawaan Tachverse; merek lain cukup mengganti `logo` dan `wordmark` (SVG satu warna).

Lisensi: RobustVideoMatting GPL-3.0; font Bricolage Grotesque dan DM Mono OFL (di `assets/fonts`).
