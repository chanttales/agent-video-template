---
name: slowframe-editorial-ivory
description: Ubah klip talking-head menjadi video vertikal 9:16 bergaya esai sinematik - gambar penuh layar yang pelan mengecil ke dalam bingkai gading, kata tebal rapat bertemu kata miring serif, kilau merah saat kata muncul, gangguan blok saat berpindah, dan gambar suasana hitam-putih atau senja (jam, kerumunan, jam pasir, kantor malam, ruang sore, laut, keluarga, kota) yang dibuat dengan kode. Pakai untuk renungan, filosofi, waktu, hidup, keluarga, kekayaan, kutipan, merek premium, atau saat pengguna minta gaya "cinematic", "elegan", "editorial", "aesthetic". Render ringan, tanpa 3D.
---

# Slowframe Editorial Ivory

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong atau diubah.

Ide intinya: **satu gambar, satu kata yang ditekankan.** Kata biasa tebal, kata yang berarti miring. Baca `references/gaya.md` sebelum menyusun adegan.

## Alur

`K` = folder skill ini, `V` = video, `P` = folder kerja. `export NODE_PATH=$(npm root -g)`.

1. `bash K/scripts/setup.sh` (sekali saja).
2. `python3 K/scripts/transcribe.py V P/words.json --lang id`. Bandingkan baris `CTC` dan `TEXT`, tulis transkrip yang benar ke berkas, ulangi dengan `--text berkas.txt`. Kata yang masih ragu disampaikan ke pengguna.
3. Ambil frame rekaman: `python3 K/scripts/film.py V P/film`, lalu `python3 K/scripts/film.py V --find` untuk daftar ganti kamera.
4. Foto sendiri atau berlisensi bebas (opsional): `python3 K/scripts/foto.py add P FILE nama` atau `foto.py search P "..."`, lalu `bg: photo`. Foto CC BY wajib disebut di caption.
5. Tulis `P/project.json` lewat skrip Python kecil supaya waktunya bisa diambil dari `words.json`, dan salin `K/assets/tachverse-*.svg` ke `P`. Contoh yang bisa langsung dirender: `assets/contoh-*.json`.
6. Pratinjau: `node K/scripts/render.mjs P V x --stills 0.5,1.4,... P/st && python3 K/scripts/sheet.py P/st P/st.jpg`. Satu frame di akhir tiap adegan dan satu di tengah tiap perpindahan. LIHAT, perbaiki, ulangi.
7. `node K/scripts/render.mjs P V OUT.mp4`, lalu cek frame dari MP4 jadinya.

## project.json

- `fps`, `duration` (akhir ucapan + sekitar 2,5 detik), `logo`, `colors`, `sfx[]` {`at`,`type`} untuk bunyi tambahan, `endcard` {`at`,`wordmark`}.
- `scenes[]`: `at`, `bg`, `in` (perpindahan masuk), `items[]`.
- Setiap item: `type`, `at`, `to`, `x`, `y`, `size`. Teks memakai `w` [indeks kata awal, akhir] supaya muncul tepat saat diucapkan; `t` mengganti tulisannya; tanpa `at`, mulai dari kata pertama.
- `film` {`n`} = jumlah file di `film/`. `wordmark`: tulisan merek kecil di bawah.
- `bg`: `film` (rekaman; `crop` [x,y,lebar,tinggi], `zoom` [awal, akhir], `cx`, `cy`), `page` (rekaman lanskap di halaman gading; `crop`, `y`, `h`, `note`), `photo` (`src`, `color`), atau gambar bawaan: `clock` `crowd` `glass` `desks` `room` `tower` `sea` `family`.
- `frame` = detik gambar mulai mengecil ke bingkai gading. `mono` hitam-putih, `dim` gelapnya gambar, `plate` {`speed`} untuk `clock` dan `glass`.
- `in`: `glitch` (blok), `veil` (kabur gading), `drift` (naik), `cut`.
- `set`: susunan kata; `rows` [{`s`, `w`, `t`, `size`, `c`, `al`, `keep`}] dengan `s` `k` (kecil), `b` (tebal), `i` (miring). `y` = garis baris pertama. `dark` untuk tulisan di halaman gading, `bar: 0` tanpa bidang biru.
- `count` (angka berputar; `b`), `arc` (panah lengkung; `from`,`to_`).

## Aturan

- Satu baris `i` per susunan, untuk kata yang paling berarti. Warna `gold` paling banyak dua kali.
- Gambar harus menjawab ucapannya, bukan sekadar cantik. Gambar yang sama boleh kembali sekali sebagai gema.
- Jangan memakai potongan film, foto tanpa izin, atau tanda air kreator lain.
- `glitch` tidak berturut-turut lebih dari dua kali.
- Teks yang sudah menempel di rekaman: minta versi bersihnya. Bila tidak ada, tutup atau potong, lalu sampaikan ke pengguna.
- Angka, grafik, dan pengukur yang tidak diucapkan hanyalah ilustrasi. Sampaikan ke pengguna.
- Merek bawaan Tachverse; merek lain cukup mengganti `logo` dan `wordmark`.

Font: Inter Tight dan Playfair Display, OFL. Semua gambar bawaan dibuat dengan kode (`scripts/plates.js`).
