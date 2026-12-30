---
name: pawnstage-cinema-mono
description: Ubah klip talking-head menjadi video vertikal 9:16 dengan adegan 3D ala studio memakai Three.js - bidak catur, tumpukan koin emas, rumah kayu, surat dengan stempel, huruf besar bercahaya, cahaya jendela, dan pembicara yang tampil di layar laptop di atas meja; warna hitam dan putih dengan aksen merah. Tanpa Blender. Pakai untuk klip soal uang, ekonomi, ketimpangan, mindset, risiko, bisnis, atau keputusan yang cocok dijelaskan lewat metafora benda, saat rekaman aslinya lanskap, atau saat pengguna minta gaya "3D", "sinematik", "catur", "metafora". Ini pilihan pertama untuk gaya bidak catur; pakai pawnstage-cinema-mono (Blender, jauh lebih lama) hanya kalau pengguna minta pantulan dan cahaya paling realistis. Untuk dunia mini 3D pakai tinyworld-isometric-purple; untuk hitungan angka pakai papertrail-receipts-blue; untuk naik-turun harga pakai plotline-charts-green; untuk opini pakai loudword-kinetics-red atau scrapcut-collage-lime; untuk langkah kerja pakai popwindow-desktop-pink; untuk perjuangan pakai pixelrun-arcade-orange.
---

# Pawnstage Studio Mono

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong atau diubah.

Ide intinya: **setiap kalimat dimainkan oleh benda sungguhan.** Orang = bidak, uang = koin emas, laporan = kertas di meja. Satu adegan, satu benda, satu kata merah. Baca `references/gaya.md` sebelum menyusun adegan.

## Alur

`K` = folder skill ini, `V` = video, `P` = folder kerja. Skrip `.mjs` perlu Playwright: `export NODE_PATH=$(npm root -g)`.

1. `bash K/scripts/setup.sh` (sekali saja; memasang model suara; Three.js sudah ada di folder skill).
2. `python3 K/scripts/transcribe.py V P/words.json --lang id`. Bandingkan baris `CTC` dan `TEXT`, tulis transkrip yang benar ke berkas, lalu ulangi dengan `--text berkas.txt`. Kata yang masih ragu disampaikan ke pengguna.
3. Gambar pembicara: `python3 K/scripts/wide.py V P/speaker --band y:h --ranges 0-DURASI`. `y:h` = bidang gambar dalam piksel. Rekaman lanskap di antara latar blur: ambil bidang tengahnya saja. Rekaman vertikal penuh: ambil potongan 16:9 di sekitar wajah.
4. Tulis `P/project.json` (lebih mudah lewat skrip Python kecil), salin `K/assets/tachverse-*.svg` ke `P`.
5. **Pratinjau dulu.** Di salinan folder kerja: `node K/scripts/scenes.mjs P2 --width 540 --stills 1.2,3.4`, lalu `node K/scripts/render.mjs P2 V x --stills 1.2,3.4 P2/st` dan `python3 K/scripts/sheet.py P2/st P2/st.jpg`. Pakai detik dari frame yang dirender (lihat `step`). Perbaiki sampai semua adegan benar.
6. `node K/scripts/scenes.mjs P` di latar belakang, kira-kira 1,6 detik per frame di 4 inti CPU (sekitar 20 menit untuk 45 detik video). Kalau terputus, jalankan lagi: frame yang sudah ada dilewati. Setelah mengubah satu adegan, hapus frame adegan itu di `P/plates` lalu jalankan dengan `--shots id`. Di komputer dengan kartu grafis coba `--gpu`; baris pertama menyebut kartu yang dipakai (`SwiftShader` = masih CPU). `--samples 16 --scale 1` lebih halus tetapi lebih lama.
7. `node K/scripts/render.mjs P V OUT.mp4`, lalu cek frame dan sinkron suara.

## project.json

Formatnya sama dengan `pawnstage-cinema-mono`, jadi satu proyek bisa dirender dengan keduanya.

- `shots[]`: `id`, `set`, `at`, `to`, `cam`, `props`, `lights`, `alarm`, `exposure`, `step`. Adegan harus menyambung tanpa celah. `step: 2` (bawaan) merender tiap dua frame dan mencampur sisanya; `step: 1` untuk benda yang jatuh cepat.
- Satuan: tinggi bidak = 1, lantai z = 0, kamera melihat ke +y.
- `set`: `stage` (ruang hitam, lantai mengilap; `alarm` = detik lampu jadi merah; `lights.spot` lebar sorot, `key` terang, `reveal` detik benda di belakang ikut terang), `gallery` (ruang putih, bayangan jendela), `table` (meja kayu, cahaya jendela), `desk` (ruang kerja hangat untuk laptop). `lights.look` dan `dir` mengarahkan cahaya jendela.
- `cam`: `pos` ke `pos2`, `look` ke `look2`, `fov` tegak (44-48 untuk vertikal), `focus`, `focus2` + `rack` (detik pindah fokus), `blur`, `shake`.
- `props[]` (`type`):
  - `pawn`: `x`, `y`, `scale`, `color` (`marble` `black` `gold`), `gold` (detik berubah emas), `rise` [[detik, durasi, z]], `hop` [detik], `fall` {`at`, `dir` derajat}.
  - `coins`: `n`, `scale`, `grow` [mulai, selesai]. Tinggi satu koin 0,04 x skala.
  - `house`: `scale`, `turn`. `laptop`: layarnya diisi pembicara. `books`, `box`.
  - `text`: huruf 3D. Bawaan = bercahaya dan memantul di lantai (`color` `red` `gold` `white`, `at`, `dur`, `to`, `ghost`, `from`). `solid: 1` = huruf padat (`color` nama bahan).
  - `paper`: `title`, `rows`, `label`, `big`, `foot`, `stamp` {`at`, `text`, `x`, `y`, `w`, `turn`}.
- `captions[]`: `to`, `y` (tengah blok, piksel), `ink` (`light` untuk latar gelap, `dark` untuk `gallery`), `lines[]` dengan `w` [indeks kata awal, akhir], `t` (tulisan pengganti, mis. "100 JUTA"), `size`, `c` (`red` `gold`). Teks mengecil sendiri kalau kepanjangan dan muncul mengikuti ucapan.
- `iris[]`: {`at`, `x`, `y`} lingkaran yang membuka adegan yang dimulai pada `at`.
- `endcard` (`at`, `wordmark`), `logo`, `grain`, `sfx[]` (`hit` `coin` `tick` `stamp` `shine` `switch` `whoosh`). Koin, stempel, dan lampu sudah berbunyi sendiri.
- `speakerFrames` = jumlah file di `P/speaker` (0 = tanpa pembicara). `duration` = akhir ucapan + sekitar 2,7 detik.

## Aturan

- Jumlah koin dan tinggi menara adalah ilustrasi. Angka di kertas hanya yang diucapkan atau hasil langsungnya. Beri tahu pengguna.
- Satu kata atau angka merah per blok teks. Emas hanya untuk yang untung.
- Teks di ruang kosong, tidak menutupi wajah, bidak utama, atau angka di kertas.
- Pembicara tampil paling lama tiap 12 detik, terutama saat kalimat pembuka contoh dan kesimpulan.
- Laptop, rumah, dan surat dibuat generik, tanpa logo merek. Jangan memakai logo atau rekaman dari video acuan.
- Merek bawaan Tachverse; merek lain cukup mengganti `logo` dan `wordmark` (SVG satu warna).

Lisensi: Three.js dan opentype.js MIT (`assets/LICENSE-*.txt`); font Anton dan Schibsted Grotesk OFL (`assets/fonts`).
