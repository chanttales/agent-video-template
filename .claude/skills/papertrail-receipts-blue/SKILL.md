---
name: papertrail-receipts-blue
description: Ubah klip talking-head menjadi video vertikal 9:16 bergaya kolase kertas - pembicara jadi stiker foto bergaris putih di latar biru, hitungan dicetak baris demi baris di struk, coretan spidol merah, uang kertas yang dijajarkan dan disobek, lalu layar berganti kuning lewat kacamata raksasa saat sudut pandang berubah. Pakai untuk klip yang isinya hitungan atau perbandingan angka - gaji, tabungan, biaya hidup, harga, cicilan, anggaran - atau saat pengguna minta gaya "papertrail", "struk", "kolase kertas", "stiker". Untuk naik-turun harga atau saham pakai plotline-charts-green; untuk opini dan kutipan pakai loudword-kinetics-red.
---

# Papertrail Receipts Blue

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong atau diubah.

Ide intinya: **setiap angka yang diucapkan jadi benda kertas.** Biru = cara pandang awal, kuning = cara pandang baru. Baca `references/gaya.md` sebelum menyusun adegan.

## Alur

`K` = folder skill ini, `P` = folder kerja, `V` = video. `export NODE_PATH=$(npm root -g)` bila Playwright terpasang global.

1. Sekali saja: `bash K/scripts/setup.sh`
2. `python3 K/scripts/transcribe.py V P/words.json --lang id`, lalu `python3 K/scripts/matte.py V P/speaker` (berwarna). Mic bolong: tambah `--keep x,y,w,h`.
3. Baca transkrip utuh. Betulkan salah dengar lewat `fix` (indeks -> teks, `""` = sembunyikan) dan waktu lewat `time`. Kata bertanda `check` wajib dicek. Potongan yang maknanya janggal ditranskrip ulang sendiri. Yang tetap ragu, laporkan ke pengguna.
4. Hitung ulang semua angka yang diucapkan sebelum membuat struk. Kalau tidak cocok, pakai angka yang diucapkan dan laporkan ke pengguna.
5. Salin `K/assets/tachverse-*.svg` ke `P`, susun `P/project.json`. Contoh yang bisa langsung dirender: `assets/contoh-*.json`.
6. Pratinjau: `node K/scripts/render.mjs P V x --stills 0,1.5,... P/st && python3 K/scripts/sheet.py P/st P/st.jpg`. LIHAT hasilnya: satu frame per ilustrasi, satu di tengah tiap perpindahan.
7. Render: `node K/scripts/render.mjs P V hasil.mp4`, lalu periksa frame dari MP4 jadinya.

## project.json

- `beats[]`: `at`, `theme` (`blue` `yellow`), `layout` (`hero` wajah penuh + ruang ilustrasi di atas, `side` geser kanan untuk struk, `low` lebih rendah, `out` tanpa wajah), `move` (detik), `capY` (tinggi caption; `side` 1530, `low` 1600), `lensY` (tinggi mata). Ganti tema otomatis memicu kacamata, 0,75 detik.
- `receipts[]`: `title`, `sub`, `show` [[mulai, akhir], ...], `x`, `w`, `slot` (y mulut printer), `lines[]` (`at`, `l`, `r`, `bold`, `rule`, `mark` = detik stabilo, `size`, `h` tinggi baris, `red`), `notes[]` (`at`, `line`, `type` `strike`/`ring`, `text`, `dy`, `size`). Baris terakhir butuh `h` 1.3-1.55 supaya tidak tertutup printer.
- `widgets[]` (`at`, `to`, `y`):
  - `title`: `items` (`text`, `x`, `y`, `size`, `r`, `color` `mark`/`pen`). `at: -1` = sudah ada di frame pertama.
  - `calendar`: `from`, `to_`, `flip`.
  - `tags`: label harga gantung; `items` (`text`, `icon` `plate`/`pump`/`none`, `at`, `up`, `x`, `y`).
  - `stamps`: stiker panah naik; `items` (`at`, `x`, `y`, `r`). `front: true` = di depan pembicara.
  - `blocks`: `n` lembar + satu tambahan; `unit` [angka, satuan], `label`, `add`, `note`, `noteText`, `shrink`.
  - `pair`: dua tumpukan; `unit`, `items` (`label`, `n`, `at`), `arrow`, `arrowText`.
  - `tear`: satu kertas jadi dua; `labels` [kiri, kanan], `half`, `rip`, `stamp`, `stampText`, `now`, `nowText`.
- `breaks`: indeks kata yang memulai caption baru. Angka dan satuannya jangan terpisah ("4,5 juta"). `mark`: indeks kata yang ikut distabilo; angka otomatis.
- `sfx[]`: `pop` `thud` `wipe` `print` `pen` `tear`. Struk dan ilustrasi sudah berbunyi sendiri.
- `header`, `logo`, `corner: false`, `endcard` (`at`, `wordmark`, `lines` [[kiri, kanan]]), `colors` untuk menimpa warna.
- `speakerFrames` = jumlah file di `P/speaker` (0 = tanpa pembicara). `duration` = akhir ucapan + sekitar 2,5 detik.

## Aturan

- Struk hanya memuat angka yang diucapkan atau hasil hitung langsung darinya. Label seperti "contoh hitungan" dipertahankan. Teks tambahan apa pun dilaporkan ke pengguna.
- Baris struk tercetak tepat saat angkanya diucapkan, bukan sebelumnya.
- Jumlah lembar harus benar: 4 juta = 8 lembar 500 ribu.
- Kacamata satu kali per video, di kalimat yang membalik sudut pandang.
- Saat struk tampil pakai `side`. Dua ilustrasi tidak pernah tampil bersamaan di area yang sama.
- Mulai perpindahan layout di jeda bicara.
- Merek bawaan Tachverse; merek lain cukup mengganti `logo` dan `wordmark` (SVG satu warna).

Lisensi: RobustVideoMatting GPL-3.0; font Archivo, Martian Mono, dan Covered By Your Grace di `assets/fonts` beserta lisensinya.
