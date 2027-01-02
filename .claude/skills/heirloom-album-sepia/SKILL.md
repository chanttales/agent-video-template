---
name: heirloom-album-sepia
description: Ubah klip talking-head menjadi video vertikal 9:16 bergaya album foto keluarga tua - rekaman pembicara bergerak di dalam foto cetak sepia bertepi gerigi, tulisan tangan yang tertulis saat diucapkan, bingkai oval dengan siluet, cabang pohon keluarga, pelat nama kuningan, dan halaman album yang dibalik. Pakai untuk cerita pribadi, keluarga, orang tua, warisan, masa kecil, sejarah, nostalgia, asal-usul, atau saat pengguna minta gaya "album lama", "vintage", "jadul", "sepia", "kenangan". Render ringan, tanpa 3D.
---

# Heirloom Album Sepia

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong atau diubah.

Ide intinya: **ceritanya sudah tersimpan di album.** Rekaman menjadi foto yang masih hidup, dan orang yang diceritakan muncul di sebelahnya. Baca `references/gaya.md` sebelum menyusun adegan.

## Alur

`K` = folder skill ini, `V` = video, `P` = folder kerja. `export NODE_PATH=$(npm root -g)`.

1. `bash K/scripts/setup.sh` (sekali saja).
2. `python3 K/scripts/transcribe.py V P/words.json --lang id`. Bandingkan baris `CTC` dan `TEXT`, tulis transkrip yang benar ke berkas, ulangi dengan `--text berkas.txt`. Kata yang masih ragu disampaikan ke pengguna.
3. Ambil frame rekaman: `python3 K/scripts/film.py V P/film`, lalu `python3 K/scripts/film.py V --find` untuk daftar ganti kamera. Ganti kamera dicatat di `shots`.
4. Foto lama milik pengguna (opsional): `python3 K/scripts/foto.py add P FILE nama`, lalu pakai sebagai `src` pada `print`.
5. Tulis `P/project.json` lewat skrip Python kecil supaya waktunya bisa diambil dari `words.json`, dan salin `K/assets/tachverse-*.svg` ke `P`. Contoh yang bisa langsung dirender: `assets/contoh-*.json`.
6. Pratinjau: `node K/scripts/render.mjs P V x --stills 0.5,1.4,... P/st && python3 K/scripts/sheet.py P/st P/st.jpg`. Satu frame di akhir tiap adegan dan satu di tengah tiap perpindahan. LIHAT, perbaiki, ulangi.
7. `node K/scripts/render.mjs P V OUT.mp4`, lalu cek frame dari MP4 jadinya.

## project.json

- `fps`, `duration` (akhir ucapan + sekitar 2,5 detik), `logo`, `colors`, `sfx[]` {`at`,`type`} untuk bunyi tambahan, `endcard` {`at`,`wordmark`}.
- `scenes[]`: `at`, `bg`, `in` (perpindahan masuk), `items[]`.
- Setiap item: `type`, `at`, `to`, `x`, `y`, `size`. Teks memakai `w` [indeks kata awal, akhir] supaya muncul tepat saat diucapkan; `t` mengganti tulisannya; tanpa `at`, mulai dari kata pertama.
- `film` {`n`} = jumlah file di `film/`. `shots` [[detik, [x,y,lebar,tinggi]]]: bagian frame yang dipakai sejak detik itu. Rekaman lanskap di antara latar blur: isi bidang lanskapnya saja.
- `bg`: `leaf` (halaman krem), `dark` (halaman cokelat tua, tulisan otomatis putih).
- `in`: `turn` (halaman dibalik), `bulb` (lampu kilat).
- `print`: rekaman di dalam foto cetak; `width`, `height`, `rot`, `fx`, `fy` (bagian yang dipertahankan), `src` untuk foto sendiri, `color` untuk warna asli.
- `write`: tulisan tangan; `hand` `apple` untuk kata penting, `cetak` untuk huruf buku, kosong untuk catatan; `br` [kata per baris], `c` `rust`/`gold`, `under` garis bawah, `max` lebar.
- `oval`: siluet umum; `who` `bapak`/`ibu`, `s` ukuran. `plate`: pelat nama. `branch`: cabang (`from`,`to_`).
- `art`: `kind` `bank`, `board` (papan kurva), `ledger` (buku kas), `tax` (formulir), `key`. `tape`, `stars` (`n`,`r`,`gap`).

## Aturan

- Orang yang diceritakan digambar sebagai siluet umum. Foto aslinya hanya bila pengguna mengirimkannya.
- Nama jabatan dan hubungan keluarga harus persis seperti yang diucapkan.
- Kunci `w` selalu berarti indeks kata; ukuran foto memakai `width` dan `height`.
- Selang-seling `leaf` dan `dark`. `bulb` paling banyak dua kali.
- Teks yang sudah menempel di rekaman: minta versi bersihnya. Bila tidak ada, tutup atau potong, lalu sampaikan ke pengguna.
- Angka, grafik, dan pengukur yang tidak diucapkan hanyalah ilustrasi. Sampaikan ke pengguna.
- Merek bawaan Tachverse; merek lain cukup mengganti `logo` dan `wordmark`.

Font: Caveat dan EB Garamond (OFL), Homemade Apple (Apache 2.0).
