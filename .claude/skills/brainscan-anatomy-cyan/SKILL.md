---
name: brainscan-anatomy-cyan
description: Ubah klip talking-head menjadi video vertikal 9:16 bergaya layar pemindai medis - ukiran anatomi kuno (otak, jantung dan paru, kepala, sel saraf) menyala sian di layar gelap, garis pindai, garis detak jantung yang bisa berhenti, huruf yang tersusun dari kode acak, pengukur, dan jaringan saraf. Pakai untuk kesehatan, otak, belajar, pola pikir, kebiasaan, psikologi, sains, pembicara dokter, atau saat pengguna minta gaya "rontgen", "scanner", "medis", "hologram". Render ringan, tanpa 3D.
---

# Brainscan Anatomy Cyan

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong atau diubah.

Ide intinya: **gagasannya dipindai.** Organ yang dibicarakan muncul lebih dulu, lalu kata kuncinya menjadi hasil pemindaian. Baca `references/gaya.md` sebelum menyusun adegan.

## Alur

`K` = folder skill ini, `V` = video, `P` = folder kerja. `export NODE_PATH=$(npm root -g)`.

1. `bash K/scripts/setup.sh` (sekali saja).
2. `python3 K/scripts/transcribe.py V P/words.json --lang id`. Bandingkan baris `CTC` dan `TEXT`, tulis transkrip yang benar ke berkas, ulangi dengan `--text berkas.txt`. Kata yang masih ragu disampaikan ke pengguna.
3. Potong pembicara dari latarnya: `python3 K/scripts/matte.py V P/cut`. Rekaman lanskap di antara latar blur: tambah `--crop lebar:tinggi:x:y`. Ada mic atau kursi yang ikut hilang: `--poly "x,y x,y ..."`. Lihat beberapa frame sebelum lanjut.
4. Gambar lain (opsional): `python3 K/scripts/foto.py search P "heart engraving"`, pilih, lalu `foto.py pick P "heart engraving" 3 jantung --outline "x,y x,y ..."`. Ukiran hitam di kertas terang paling cocok. Hapus huruf penunjuknya.
5. Tulis `P/project.json` lewat skrip Python kecil supaya waktunya bisa diambil dari `words.json`, dan salin `K/assets/tachverse-*.svg` ke `P`. Contoh yang bisa langsung dirender: `assets/contoh-*.json`.
6. Pratinjau: `node K/scripts/render.mjs P V x --stills 0.5,1.4,... P/st && python3 K/scripts/sheet.py P/st P/st.jpg`. Satu frame di akhir tiap adegan dan satu di tengah tiap perpindahan. LIHAT, perbaiki, ulangi.
7. `node K/scripts/render.mjs P V OUT.mp4`, lalu cek frame dari MP4 jadinya.

## project.json

- `fps`, `duration` (akhir ucapan + sekitar 2,5 detik), `logo`, `colors`, `sfx[]` {`at`,`type`} untuk bunyi tambahan, `endcard` {`at`,`wordmark`}.
- `scenes[]`: `at`, `bg`, `in` (perpindahan masuk), `items[]`.
- Setiap item: `type`, `at`, `to`, `x`, `y`, `size`. Teks memakai `w` [indeks kata awal, akhir] supaya muncul tepat saat diucapkan; `t` mengganti tulisannya; tanpa `at`, mulai dari kata pertama.
- `cut` {`n`} = jumlah file di `cut/`.
- `hud` {`left`}: tulisan kecil kiri atas. `scenes[].hud`: tulisan kanan atas.
- `bg`: `scan` (layar kisi kosong), `lab` (pembicara; `h` tinggi, `xray` = detik berubah jadi hologram, `punch`).
- `in`: `sweep` (garis pindai turun), `tune` (layar terganggu).
- Teks: `word` (kata kunci; `br` [jumlah kata per baris], `c` `cyan`/`warn`), `sub` (kalimat; `hot` [urutan kata yang diwarnai]), `callout` (`p` titik, `q` ujung, `label`).
- `organ`: `src` `skill:otak.webp`, `skill:dada.webp`, `skill:kepala.webp`, `skill:neuron.webp`, atau gambar sendiri; `width`, `dur`, `beat` (berdenyut).
- `ecg` (`flat` = detik garisnya berhenti), `meter` (`a`,`b`,`label`), `gap` (dua kurva; `up`,`low`, `gap` = detik selisihnya ditandai), `net` (`r`), `list` (`rows` [[teks, detik]]), `doc` (`kind` `buku`/`artikel`/`jurnal`, `label`).

## Aturan

- Ini hiasan, bukan diagnosis. Jangan menulis nama penyakit, angka medis, atau klaim yang tidak diucapkan.
- Satu organ utama per adegan. `ecg` mendatar hanya sekali.
- `c: warn` (oranye) hanya untuk risiko atau kata bantahan.
- Teks yang sudah menempel di rekaman: minta versi bersihnya. Bila tidak ada, tutup atau potong, lalu sampaikan ke pengguna.
- Angka, grafik, dan pengukur yang tidak diucapkan hanyalah ilustrasi. Sampaikan ke pengguna.
- Merek bawaan Tachverse; merek lain cukup mengganti `logo` dan `wordmark`.

Font: Space Grotesk dan IBM Plex Mono, OFL. Gambar organ: ukiran domain publik (buku anatomi lama, lewat Wikimedia Commons), sudah dibersihkan dari tulisan. Pemotong pembicara: Robust Video Matting (GPL-3.0), diunduh terpisah.
