---
name: frontpage-tabloid-yellow
description: Ubah klip talking-head menjadi video vertikal 9:16 bergaya koran kuning - halaman depan dengan kepala koran, judul raksasa yang tercetak kata demi kata, pembicara jadi guntingan cetak titik hitam-putih, sobekan kertas, cap merah, ledakan harga, hujan uang, surat tagihan, dan koran yang berputar masuk. Pakai untuk peringatan, kritik, pendapat keras, utang, kesalahan, fakta mengejutkan, berita, atau saat pengguna minta gaya "koran", "tabloid", "headline", "breaking". Render ringan, tanpa 3D.
---

# Frontpage Tabloid Yellow

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong atau diubah.

Ide intinya: **setiap kalimat adalah judul berita.** Satu kata paling keras tercetak paling besar, sisanya disobek dan ditempel. Baca `references/gaya.md` sebelum menyusun adegan.

## Alur

`K` = folder skill ini, `V` = video, `P` = folder kerja. `export NODE_PATH=$(npm root -g)`.

1. `bash K/scripts/setup.sh` (sekali saja).
2. `python3 K/scripts/transcribe.py V P/words.json --lang id`. Bandingkan baris `CTC` dan `TEXT`, tulis transkrip yang benar ke berkas, ulangi dengan `--text berkas.txt`. Kata yang masih ragu disampaikan ke pengguna.
3. Potong pembicara dari latarnya: `python3 K/scripts/matte.py V P/cut`. Rekaman lanskap di antara latar blur: tambah `--crop lebar:tinggi:x:y`. Ada mic atau kursi yang ikut hilang: `--poly "x,y x,y ..."`. Lihat beberapa frame sebelum lanjut.
4. Tulis `P/project.json` lewat skrip Python kecil supaya waktunya bisa diambil dari `words.json`, dan salin `K/assets/tachverse-*.svg` ke `P`. Contoh yang bisa langsung dirender: `assets/contoh-*.json`.
5. Pratinjau: `node K/scripts/render.mjs P V x --stills 0.5,1.4,... P/st && python3 K/scripts/sheet.py P/st P/st.jpg`. Satu frame di akhir tiap adegan dan satu di tengah tiap perpindahan. LIHAT, perbaiki, ulangi.
6. `node K/scripts/render.mjs P V OUT.mp4`, lalu cek frame dari MP4 jadinya.

## project.json

- `fps`, `duration` (akhir ucapan + sekitar 2,5 detik), `logo`, `colors`, `sfx[]` {`at`,`type`} untuk bunyi tambahan, `endcard` {`at`,`wordmark`}.
- `scenes[]`: `at`, `bg`, `in` (perpindahan masuk), `items[]`.
- Setiap item: `type`, `at`, `to`, `x`, `y`, `size`. Teks memakai `w` [indeks kata awal, akhir] supaya muncul tepat saat diucapkan; `t` mengganti tulisannya; tanpa `at`, mulai dari kata pertama.
- `cut` {`n`} = jumlah file di `cut/`.
- `masthead` {`name`,`left`,`right`}: kepala koran untuk `bg: front`.
- `bg`: `front` (halaman depan), `yellow`, `paper` (koran pudar), `red`, `black`. `speaker` {`h`,`x`,`tone`} menaruh guntingan pembicara di bawah; `rays` = y pusat sinar; `slam` [detik] = kilat putih.
- `in`: `spin` (koran berputar masuk), `rip` (halaman disobek), `cut` (langsung, dengan hentakan).
- Teks: `head` (`rows` baris judul dalam huruf besar, otomatis selebar halaman; `c`, `box`, `maxz`, `width`), `strip` (kalimat di sobekan kertas; `bg`), `stamp` (cap), `burst` (ledakan; `r`).
- `art`: `kind` `house`, `shop`, `glass`, `note`. `rain` (hujan uang; `n`). `panel` (guntingan; `top`,`kind`,`cap`,`cap_at`,`rot`,`from`). `bill` (`title`,`rows` [[teks, detik, sorot]]). `cross` (silang merah).

## Aturan

- Judul hanya berisi kata yang diucapkan. Jangan membuat berita, kutipan, atau nama media palsu. Kepala koran bawaan "Kabar Tachverse" jangan diganti dengan nama media sungguhan.
- Kata kasar ditulis dengan bintang ("g*blok") kecuali pengguna minta lain. Suaranya tetap.
- `spin` paling banyak tiga kali, `red` dengan sinar sekali saja.
- Teks yang sudah menempel di rekaman: minta versi bersihnya. Bila tidak ada, tutup atau potong, lalu sampaikan ke pengguna.
- Angka, grafik, dan pengukur yang tidak diucapkan hanyalah ilustrasi. Sampaikan ke pengguna.
- Merek bawaan Tachverse; merek lain cukup mengganti `logo` dan `wordmark`.

Font: League Gothic, UnifrakturCook, Old Standard TT, OFL. Semua gambar dibuat dengan kode. Pemotong pembicara: Robust Video Matting (GPL-3.0), diunduh terpisah.
