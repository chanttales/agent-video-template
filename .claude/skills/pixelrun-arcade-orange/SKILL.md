---
name: pixelrun-arcade-orange
description: Ubah klip talking-head menjadi video vertikal 9:16 bergaya game arcade 8-bit - pembicara jadi pixel-art warna senja, caption diketik di kotak dialog RPG dengan potret bicara, cerita dimainkan oleh pelari kecil, bos robot, bar status, nyawa, dan kegelapan yang mengejar, latar oranye. Pakai untuk klip soal perjuangan, persaingan, karier, PHK, AI, target, motivasi, atau peringatan, saat rekaman aslinya kecil, buram, atau lanskap di antara latar blur (pixel-art menyamarkan resolusi rendah), atau saat pengguna minta gaya "pixel", "8-bit", "game", "arcade", "retro". Untuk perbandingan dua kehidupan pakai tinyworld-isometric-purple; untuk hitungan angka pakai papertrail-receipts-blue; untuk naik-turun harga pakai plotline-charts-green; untuk opini pakai loudword-kinetics-red.
---

# Pixelrun Arcade Orange

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong atau diubah.

Ide intinya: **ucapannya adalah sebuah level.** Penonton = pelari, masalah = bos atau kegelapan yang mengejar, keadaan = bar status. Baca `references/gaya.md` sebelum menyusun adegan.

## Alur

`K` = folder skill ini, `P` = folder kerja, `V` = video. `export NODE_PATH=$(npm root -g)` bila Playwright terpasang global.

1. Sekali saja: `bash K/scripts/setup.sh`
2. `python3 K/scripts/transcribe.py V P/words.json --lang id`. Kalau pengguna memberi transkrip, simpan ke berkas dan tambah `--text berkas.txt`: teksnya dipakai apa adanya, hanya waktunya yang dicari.
   Lalu potong latar: `python3 K/scripts/matte.py V P/speaker`. Kalau rekamannya lanskap kecil di antara latar blur, cari batas gambarnya dan pakai `--crop w:h:x:y --width w` dengan kotak persegi di sekitar badan (tangan ikut masuk).
3. Baca transkrip utuh. Betulkan salah dengar lewat `fix` (indeks -> teks, `""` = sembunyikan) dan waktu lewat `time`. Kata bertanda `check` wajib dicek. Potongan yang maknanya janggal ditranskrip ulang sendiri. Yang tetap ragu, laporkan ke pengguna.
4. Lihat lembar frame sumber. Sisipan atau ganti sudut kamera ditutup dengan layout `play`. Atur `face` (x, y pusat wajah dan `w` lebar kotak potret, dalam piksel frame `P/speaker`).
5. Salin `K/assets/tachverse-*.svg` ke `P`, susun `P/project.json`. Contoh yang bisa langsung dirender: `assets/contoh-*.json`.
6. Pratinjau: `node K/scripts/render.mjs P V x --stills 0,1.5,... P/st && python3 K/scripts/sheet.py P/st P/st.jpg`. LIHAT hasilnya: satu frame per ilustrasi, satu di tengah tiap perpindahan.
7. Render: `node K/scripts/render.mjs P V hasil.mp4`, lalu periksa frame dari MP4 jadinya.

## project.json

Untuk klip di atas 20 detik, tulis `project.json` lewat skrip Python kecil.

- Semua posisi dalam sel: layar 216 x 384 sel, satu sel 5 px. Tanah di y 250. `y` = bagian bawah benda, `x` = tengah.
- `beats[]`: `at`, `layout` (`talk` pembicara besar, `play` adegan game + potret kecil di dialog), `theme` (`day` `dark`), `cut: 1` memaksa transisi ubin. Ganti layout atau tema otomatis memicu transisi.
- `speed[]`: [[detik, durasi, sel per detik]], laju lari. `hearts`: detik saat nyawa berkurang (maksimal 3). `shake`: [[detik, sel]].
- `scenes[]` (`type`, `at`, `to`, `front: 1` = di depan):
  - `title`: `text`, `size`, `y`, `color`, `slam` (detik jatuh dan memerah), `enter` `drop`/`pop`/`none`. Mengecil sendiri kalau kepanjangan.
  - `runner`: `x`, `xs` [[detik, durasi, x]], `hops`, `high`, `tired`.
  - `qblock`: kotak tanya; `hit`, `text`. Lompatan (`hops`) dimulai 0,25 detik sebelum `hit`; `off` = jarak dari pelari.
  - `flag`: tiang bendera; `text`, `hold` (detik saat posisinya di `x`).
  - `office`: gedung yang ditinggal pegawainya; `text`, `stamp`, `stampText`.
  - `compare`: dua kerumunan; `items` (`label`, `x`, `n`, `at`, `color`).
  - `boss`: robot; `name`, `y`, `scale`, `bar` [mulai, penuh], `up` (detik naik tingkat), `name2`, `alarm`.
  - `lose`: `n` pegawai, `zap` (detik mulai), `safe` (indeks yang selamat).
  - `stats`: `title`, `rows` (`label`, `icon` `parents`/`save`/`pay`/kosong, `at`, `from`, `to`, `color`, `end`, `endColor`), paling banyak 3.
  - `calendar`: `pages` (`text`, `at`, `n`, `cols`, `ch`, `rate`).
  - `treadmill`: `text`, `stop` (detik rusak dan dicoret). `void`: `w`, `ws`, `text`. `gauge`: `label`, `from`, `keys`.
- `mark`: indeks kata -> warna blok (`red` bahaya, `teal` baik, `gold` penekanan). `breaks`: indeks kata yang memulai dialog baru; titik otomatis memulai yang baru.
- `face`, `talkScale`, `talkY`, `gain` (terang wajah) mengatur pembicara.
- `sfx[]`: `jump` `coin` `blip` `hit` `zap` `power` `alarm`. Adegan sudah berbunyi sendiri.
- `header`, `logo`, `corner: false`, `endcard` (`at`, `wordmark`, `size`, `text`), `colors`.
- `speakerFrames` = jumlah file di `P/speaker` (0 = tanpa pembicara). `duration` = akhir ucapan + sekitar 2,8 detik.

## Aturan

- Bar, nyawa, dan jumlah orang adalah ilustrasi. Jangan beri angka yang tidak diucapkan, dan beri tahu pengguna.
- Nama produk atau perusahaan yang disebut pembicara cukup sebagai tulisan. Bosnya robot generik, tanpa logo.
- Jangan meniru karakter, tokoh, atau bunyi dari game yang sudah ada.
- `dark` hanya untuk ancaman. Kembali ke `day` setelahnya.
- Judul besar mengulang kata yang diucapkan saat itu, bukan kalimat baru.
- Wajah besar (`talk`) kembali paling lama tiap 20 detik.
- Mulai perpindahan di jeda bicara.
- Merek bawaan Tachverse; merek lain cukup mengganti `logo` dan `wordmark` (SVG satu warna).

Lisensi: RobustVideoMatting GPL-3.0; font Jersey 10 OFL (`assets/fonts`).
