---
name: popwindow-desktop-pink
description: Ubah klip talking-head menjadi video vertikal 9:16 bergaya desktop komputer yang penuh jendela pop-up - pembicara tampil di jendela kamera dengan kepala keluar dari bingkai, caption tebal dengan kata kunci diseleksi kotak biru, kursor yang mengeklik, peringatan bertumpuk, dan papan alur kerja yang tersambung satu per satu, latar merah muda. Pakai untuk klip soal kerja, marketing, konten, bisnis, sales, funnel, sistem, otomasi, AI, coding, atau langkah kerja, saat pembicara menyebut proses berurutan, atau saat pengguna minta gaya "desktop", "pop-up", "window", "UI", "workflow". Untuk perjuangan dan peringatan pakai pixelrun-arcade-orange; untuk perbandingan dua kehidupan pakai tinyworld-isometric-purple; untuk hitungan angka pakai papertrail-receipts-blue; untuk naik-turun harga pakai plotline-charts-green; untuk opini pakai loudword-kinetics-red.
---

# Popwindow Desktop Pink

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong atau diubah.

Ide intinya: **layarnya adalah komputer si pembicara.** Setiap hal yang disebut terbuka sebagai jendela tepat saat diucapkan, dan kursor yang mengerjakannya. Baca `references/gaya.md` sebelum menyusun adegan.

## Alur

`K` = folder skill ini, `P` = folder kerja, `V` = video. `export NODE_PATH=$(npm root -g)` bila Playwright terpasang global.

1. Sekali saja: `bash K/scripts/setup.sh`
2. `python3 K/scripts/transcribe.py V P/words.json --lang id`. Kalau pengguna memberi transkrip, simpan ke berkas dan tambah `--text berkas.txt`: teksnya dipakai apa adanya, hanya waktunya yang dicari.
   Lalu potong latar: `python3 K/scripts/matte.py V P/speaker`.
   Kalau ada sisipan kamera lebar (gambar lanskap di antara latar blur), jangan dibuang: `python3 K/scripts/wide.py V --find` menampilkan detik potongannya, lalu `python3 K/scripts/wide.py V P/wide --band y:h --ranges mulai-akhir,...` menyimpan bidang gambarnya. Tempel rentang frame yang dicetak ke `wide` di `project.json`.
3. Baca transkrip utuh. Betulkan salah dengar lewat `fix` (indeks -> teks, `""` = sembunyikan) dan waktu lewat `time`. Kata bertanda `check` wajib dicek. Potongan yang maknanya janggal ditranskrip ulang sendiri. Yang tetap ragu, laporkan ke pengguna.
4. Lihat lembar frame sumber. Atur `face` (`x` pusat wajah, `top` pucuk rambut, dalam piksel frame 1080x1920). Cek satu frame sebelum dan sesudah setiap batas sisipan.
5. Salin `K/assets/tachverse-*.svg` ke `P`, susun `P/project.json`. Contoh yang bisa langsung dirender: `assets/contoh-*.json`.
6. Pratinjau: `node K/scripts/render.mjs P V x --stills 0,1.5,... P/st && python3 K/scripts/sheet.py P/st P/st.jpg`. LIHAT hasilnya: satu frame per ilustrasi, satu di tengah tiap perpindahan.
7. Render: `node K/scripts/render.mjs P V hasil.mp4`, lalu periksa frame dari MP4 jadinya.

## project.json

Untuk klip di atas 20 detik, tulis `project.json` lewat skrip Python kecil.

- Posisi dalam piksel, `x` `y` = pojok kiri atas jendela. Waktu dalam detik.
- `beats[]`: `at`, `layout` (`cam` pembicara besar, `split` jendela di atas dan pembicara di bawah, `full` papan besar dan pembicara kecil). `layouts` mengganti ukurannya.
- `windows[]`: `type`, `at`, `to`, `x`, `y`, `w`, `h`, `title`, `color`. Yang belakangan tampil di depan. Pilihan umum: `drag` [[detik, durasi, x, y, skala]], `copies` + `every` `dx` `dy` (bertumpuk), `hang` (detik jendela macet), `behind: 1`, `snd` (bunyi, atau `false`).
  - `alert`: `text`, `icon`, `size`, `buttons`, `press` [indeks, detik].
  - `post`: contoh postingan; `like` (detik). `doc`: `lines` (`at`, `text`, `dur`, `box`, `done`, `strike`), `size`.
  - `code`: `lines`, `strike`. `search`: `text`, `dur`. `progress`: `text`, `keys` [[detik, 0-1]], `notes` [[detik, teks]].
  - `chart`: `up` (detik naik), `label`. `report`: `rows` (`l`, `bar`, `to`, `c`, `hot`).
  - `shop`: `text`. `copy`: `from`, `to_`, `text`, `go`, `dur`. `chat`: `items` (`at`, `text`, `me`, `c`).
  - `flow`: `nodes` (`id`, `x`, `y`, `text`, `icon`, `at`; posisi pusat di dalam jendela), `links` [[dari, ke, detik, warna putus-putus]], `run` (detik semuanya jalan dan tercentang).
  - `icon`: ikon lepas di desktop; `icon`, `text`.
- Ikon: `warn` `x` `ok` `ask` `lead` `inbox` `funnel` `call` `chart` `ai` `shop` `file` `folder` `bin` `user`.
- `cursor[]`: [detik tiba, x, y, klik 0/1, durasi gerak].
- `mark`: indeks kata yang diseleksi. `breaks`: indeks kata yang memulai caption baru; tanda baca otomatis memulai yang baru. `fix`: {indeks: teks}, `time`: {indeks: detik}.
- `wide`: [[frame awal, frame akhir]] sisipan kamera lebar. `wideX` (0-1) = posisi orangnya. `face` = `x`, `top`.
- `off`: detik layar mati, `endcard` (`at`, `title`, `wordmark`), `header`, `logo`, `colors`, `sfx[]` (`click` `pop` `error` `type` `done` `whoosh` `off`). Jendela dan klik sudah berbunyi sendiri.
- `speakerFrames` = jumlah file di `P/speaker` (0 = tanpa pembicara). `duration` = akhir ucapan + sekitar 2,7 detik.

## Aturan

- Grafik dan bar tidak diberi angka yang tidak diucapkan. Persen di `progress` hanya kemajuan animasi. Beri tahu pengguna bahwa itu ilustrasi.
- Jendelanya generik. Jangan meniru tampilan, ikon, bunyi, atau logo sistem operasi dan aplikasi yang ada.
- Paling banyak tiga jendela berbeda sekaligus. Isi jendela memakai kata yang diucapkan.
- Kursor berhenti di pojok, jangan di atas teks atau mulut.
- Jangan biarkan papan `flow` kosong lebih dari satu detik.
- Wajah besar (`cam`) kembali paling lama tiap 20 detik, kecuali saat papan alur berjalan.
- Merek bawaan Tachverse; merek lain cukup mengganti `logo` dan `wordmark` (SVG satu warna).

Lisensi: RobustVideoMatting GPL-3.0; font Schibsted Grotesk OFL (`assets/fonts`).
