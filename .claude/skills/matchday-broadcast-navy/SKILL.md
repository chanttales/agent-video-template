---
name: matchday-broadcast-navy
description: Ubah klip talking-head menjadi video vertikal 9:16 bergaya siaran pertandingan bola di TV - stadion malam biru tua, papan skor yang berubah, kartu pemain berisi wajah pembicara, lower third, papan LED, papan taktik dengan pemain yang bertahan dan menyerang, dan konfeti saat gol. Pakai untuk bisnis, strategi, persaingan, mental bertahan, motivasi, perbandingan dua pihak, atau saat pengguna minta gaya "sepak bola", "siaran olahraga", "scoreboard", "match day". Render ringan, tanpa 3D.
---

# Matchday Broadcast Navy

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong atau diubah.

Ide intinya: **argumen pembicara adalah pertandingan.** Dua gagasan yang berlawanan menjadi dua tim, dan skor berubah saat salah satunya menang. Baca `references/gaya.md` sebelum menyusun adegan.

## Alur

`K` = folder skill ini, `V` = video, `P` = folder kerja. `export NODE_PATH=$(npm root -g)`.

1. `bash K/scripts/setup.sh` (sekali saja).
2. `python3 K/scripts/transcribe.py V P/words.json --lang id`. Bandingkan baris `CTC` dan `TEXT`, tulis transkrip yang benar ke berkas, ulangi dengan `--text berkas.txt`. Kata yang masih ragu disampaikan ke pengguna.
3. Potong pembicara dari latarnya: `python3 K/scripts/matte.py V P/cut`. Rekaman lanskap di antara latar blur: tambah `--crop lebar:tinggi:x:y`. Ada mic atau kursi yang ikut hilang: `--poly "x,y x,y ..."`. Lihat beberapa frame sebelum lanjut.
4. Bila ingin menampilkan rekaman utuh sebagai latar (`bg: film`): `python3 K/scripts/film.py V P/film`.
5. Tulis `P/project.json` lewat skrip Python kecil supaya waktunya bisa diambil dari `words.json`, dan salin `K/assets/tachverse-*.svg` ke `P`. Contoh yang bisa langsung dirender: `assets/contoh-*.json`.
6. Pratinjau: `node K/scripts/render.mjs P V x --stills 0.5,1.4,... P/st && python3 K/scripts/sheet.py P/st P/st.jpg`. Satu frame di akhir tiap adegan dan satu di tengah tiap perpindahan. LIHAT, perbaiki, ulangi.
7. `node K/scripts/render.mjs P V OUT.mp4`, lalu cek frame dari MP4 jadinya.

## project.json

- `fps`, `duration` (akhir ucapan + sekitar 2,5 detik), `logo`, `colors`, `sfx[]` {`at`,`type`} untuk bunyi tambahan, `endcard` {`at`,`wordmark`}.
- `scenes[]`: `at`, `bg`, `in` (perpindahan masuk), `items[]`.
- Setiap item: `type`, `at`, `to`, `x`, `y`, `size`. Teks memakai `w` [indeks kata awal, akhir] supaya muncul tepat saat diucapkan; `t` mengganti tulisannya; tanpa `at`, mulai dari kata pertama.
- `cut` {`n`} = jumlah file di `cut/`. `film` {`n`} bila dipakai.
- `score` {`a`,`b`,`from` (detik jam tanding),`rate`,`goals`[{`at`,`side`}]}: papan skor di atas. `league`: tulisan berjalan di tepi lapangan.
- `bg`: `studio` (pembicara di stadion; `h` tinggi, `punch` = detik kamera mendekat), `arena` (stadion kosong; `blur`), `pitch` (lapangan dari atas), `film` (rekaman).
- `in`: `wipe` (sapuan berlogo), `flash` (kilat kamera), atau kosong.
- Teks: `lower` (kalimat di bawah), `big` (kata raksasa; `strike` = detik dicoret, `slab` = di atas bidang warna, `c` `sky`/`red`).
- Grafik: `led` (`label`,`a`,`b`,`from_at`,`to_at`), `curve`, `share` (`a`,`b`,`v` bagian kiri 0-1), `card` (`name`,`no`,`pos`,`crop`,`stats`).
- Lapangan: `team` (`p` [[x,y,x akhir,y akhir,nomor]], `c`, `go`), `wall` (`span` [x1,x2,y]), `run` (`a`,`b`,`bend`), `ball` (`path`,`dur`,`hop`). x dari -34 sampai 34, y dari 0 (gawang sendiri) ke atas.
- `hero` (bola besar), `confetti`.

## Aturan

- Hanya gol bila pembicara benar-benar menyimpulkan sesuatu. Paling banyak tiga.
- Jangan memakai nama klub, liga, atau pemain sungguhan.
- Satu adegan `pitch` per gagasan bertahan atau menyerang, selalu dengan gerak yang selesai dalam 1 detik.
- Teks yang sudah menempel di rekaman: minta versi bersihnya. Bila tidak ada, tutup atau potong, lalu sampaikan ke pengguna.
- Angka, grafik, dan pengukur yang tidak diucapkan hanyalah ilustrasi. Sampaikan ke pengguna.
- Merek bawaan Tachverse; merek lain cukup mengganti `logo` dan `wordmark`.

Font: Barlow Condensed, OFL. Pemotong pembicara: Robust Video Matting (GPL-3.0), diunduh terpisah.
