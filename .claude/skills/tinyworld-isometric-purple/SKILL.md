---
name: tinyworld-isometric-purple
description: Ubah klip talking-head menjadi video vertikal 9:16 dengan dunia miniatur 3D isometrik - pembicara berwarna berdiri seperti raksasa di belakang maket kecil di latar ungu, bangunan, orang, kendaraan, dan barang muncul tepat saat disebut, kamera menggeser dari pulau ke pulau, caption huruf balok 3D. Pakai untuk klip yang membandingkan dua orang, dua pilihan, atau dua gaya hidup, menceritakan keseharian, tempat, perjalanan, atau sistem, atau saat pengguna minta gaya "tinyworld", "isometrik", "miniatur", "3D", "maket". Untuk hitungan angka pakai papertrail-receipts-blue; untuk naik-turun harga pakai plotline-charts-green; untuk opini pakai loudword-kinetics-red.
---

# Tinyworld Isometric Purple

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong atau diubah.

Ide intinya: **setiap kata benda jadi mainan di atas pulau.** Satu tokoh = satu pulau = satu warna, dari awal sampai akhir. Baca `references/gaya.md` sebelum menyusun adegan.

## Alur

`K` = folder skill ini, `P` = folder kerja, `V` = video. `export NODE_PATH=$(npm root -g)` bila Playwright terpasang global.

1. Sekali saja: `bash K/scripts/setup.sh`
2. `python3 K/scripts/transcribe.py V P/words.json --lang id`, lalu `python3 K/scripts/matte.py V P/speaker` (berwarna). Mic bolong: tambah `--keep x,y,w,h`.
3. Baca transkrip utuh. Betulkan salah dengar lewat `fix` (indeks -> teks, `""` = sembunyikan) dan waktu lewat `time`. Kata bertanda `check` wajib dicek. Potongan yang maknanya janggal ditranskrip ulang sendiri. Yang tetap ragu, laporkan ke pengguna.
4. Lihat lembar frame sumber. Sisipan atau ganti sudut kamera di tengah klip ditutup dengan layout `world` (tanpa wajah) yang sudah selesai bergeser sebelum sisipan mulai.
5. Salin `K/assets/tachverse-*.svg` ke `P`, susun `P/project.json`. Contoh yang bisa langsung dirender: `assets/contoh-*.json`.
6. Pratinjau: `node K/scripts/render.mjs P V x --stills 0,1.5,... P/st && python3 K/scripts/sheet.py P/st P/st.jpg`. LIHAT hasilnya: satu frame per ilustrasi, satu di tengah tiap perpindahan.
7. Render: `node K/scripts/render.mjs P V hasil.mp4`, lalu periksa frame dari MP4 jadinya.

## project.json

Untuk klip di atas 20 detik, tulis `project.json` lewat skrip Python kecil; daftar bendanya panjang.

- `beats[]`: `at`, `layout` (`desk` wajah + maket di depan, `world` maket saja, `hero` wajah saja, `end` penutup), `move`.
- `camera[]`: kunci pertama posisi awal (`x`, `y`, `z`, `size` = lebar pandang dalam satuan dunia). Kunci berikutnya `at`, `dur`, dan nilai yang berubah; `az` memutar, `whip: 1` memberi bunyi.
- `things[]`: `type`, `pos` [x, y, z], `rot` (derajat), `s`, `color`, `id`, `on` (id induk; posisi jadi relatif), `at`/`to` (muncul/hilang), `drop` (tinggi jatuh), `hop` [detik], `snd` (`false` = bisu), `keys[]` (`at`, `dur`, `pos`/`rot`/`s`, `ease` `lin`/`back`, `snd`).
- Jenis benda:
  - alas: `island` (`w`, `d`, `side`; kunci `lift` menaikkan pulau jadi menara), `road` (`l`, `w`), `group`
  - bangunan: `house`, `kos` (`floors`), `tower` (`h`, `w`), `monument`, `tree`
  - orang: `person` (`hair`), `crowd` (`n`, `gap`, `split` = detik saat orang yang seragam berubah warna dan tinggi)
  - kendaraan: `moto` (`rider`), `car`, `bus`
  - barang: `table`, `bowl`, `laptop`, `parcel`, `key`, `router`, `bolt`, `coin`, `basket`
  - tulisan: `sign` (`text`, `w`, `h`), `slab` (papan rebah), `label` (pil di atas benda), `clock` (`hour`, juga sebagai kunci), `logo`
- `sky[]`: `at`, `dur`, `dusk` 0-1 (siang ke sore).
- `mark`: indeks kata -> warna. `breaks`: indeks kata yang memulai caption baru.
- Warna: `a` mint, `b` oranye, `yellow`, `red`, `blue`, `pink`, `lilac`, `cream`, `white`, `dark`, atau hex. Timpa lewat `colors`.
- `logo`, `corner: false`, `endcard` (`at`, `wordmark`, `size`, `y`), `sfx[]` (`pop` `thud` `wipe`).
- `speakerFrames` = jumlah file di `P/speaker` (0 = tanpa pembicara). `duration` = akhir ucapan + sekitar 2,5 detik.

## Aturan

- Koordinat: kanan layar = `(d, 0, -d)`, ke arah penonton = `(e, 0, e)`. Taruh semua pulau di garis `(d, 0, -d)` supaya pindah adegan selalu bergeser ke samping. Papan dan label barang diputar 45 derajat agar menghadap kamera.
- Di `desk`, maket tidak boleh menutupi mulut. Besarkan `size` sampai atapnya di bawah dagu: sekitar 15 untuk satu rumah, 17 untuk kos, 21 untuk dua pulau.
- Benda muncul tepat saat disebut, dan benda yang sama kembali dipakai saat disebut lagi.
- Merek yang disebut pembicara cukup di caption. Bendanya generik, tanpa logo.
- Perbandingan tanpa angka ditunjukkan lewat `lift`; jangan mengarang nilai. Beri tahu pengguna bahwa tingginya ilustrasi.
- Paling sedikit satu adegan `world` tiap 15 detik supaya ada napas dari wajah.
- Mulai perpindahan di jeda bicara.
- Merek bawaan Tachverse; merek lain cukup mengganti `logo` dan `wordmark` (SVG satu warna). Logo otomatis jadi 3D.

Lisensi: RobustVideoMatting GPL-3.0; three.js MIT (`assets/LICENSE-three.txt`); font Gabarito OFL (`assets/fonts`).
