---
name: scrapcut-collage-lime
description: Ubah klip talking-head menjadi video vertikal 9:16 bergaya kolase - pembicara tetap di layar, kata kunci besar berwarna hijau limau terbang masuk huruf demi huruf di belakang kepalanya, label kertas miring, coretan tangan, latar berganti ke panggung merah atau foto, dan kolase guntingan foto hitam-putih di atas kertas putih. Foto dicari otomatis dari sumber berlisensi bebas. Bisa juga membuat video perbandingan "mentah vs jadi" untuk ditunjukkan ke calon klien. Pakai untuk opini, edukasi, ekonomi, sosial, cerita, saat wajah pembicara harus sering terlihat, atau saat pengguna minta gaya "kolase", "guntingan", "stiker", "before after". Render ringan. Untuk teks saja dengan pembicara hitam-putih pakai loudword-kinetics-red; untuk hitungan pakai papertrail-receipts-blue; untuk grafik pakai plotline-charts-green; untuk adegan 3D realistis pakai pawnstage-cinema-mono.
---

# Scrapcut Collage Lime

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong atau diubah.

Ide intinya: **pembicara di depan, kata-katanya di belakang kepala, buktinya digunting dan ditempel.** Baca `references/gaya.md` sebelum menyusun adegan.

## Alur

`K` = folder skill ini, `V` = video, `P` = folder kerja. `export NODE_PATH=$(npm root -g)`.

1. `bash K/scripts/setup.sh` (sekali saja).
2. `python3 K/scripts/transcribe.py V P/words.json --lang id`. Bandingkan baris `CTC` dan `TEXT`, tulis transkrip yang benar ke berkas, ulangi dengan `--text berkas.txt`. Kata yang masih ragu disampaikan ke pengguna.
3. Potong pembicara: `python3 K/scripts/matte.py V P/speaker`. Rekaman lanskap di antara latar blur: tambah `--crop lebar:tinggi:x:y`. Kamera diam dan ada mic, lengan mic, atau laptop: lindungi dengan `--poly "x,y x,y ..."` (piksel bidang hasil, boleh berulang). Coba dulu 0,5 detik di atas merah, lihat hasilnya.
4. Rekaman aslinya untuk latar `room`: `python3 K/scripts/wide.py V P/band --band y:h --ranges 0-DURASI`. Bidangnya harus sama dengan `--crop`.
5. Foto: `python3 K/scripts/foto.py search P "old house" "stack of coins" ...` di latar belakang (situsnya memberi jeda, bisa beberapa menit per pencarian). Lihat lembar `P/foto/cari/*.jpg`, lalu `foto.py pick P "old house" 3 rumah [--cut]`. Gambar garis atau ukiran kuno: ganti `--cut` dengan `--outline "x,y x,y ..."`. Foto dari pengguna: `foto.py add P FILE nama [--cut]`. Akses yang diperlukan: `commons.wikimedia.org`, `upload.wikimedia.org`, `thumb.wikimedia.org`, `api.openverse.org`.
6. Tulis `P/project.json` lewat skrip Python kecil, salin `K/assets/tachverse-*.svg` ke `P`. Contoh: `assets/contoh-*.json`.
7. Pratinjau: `node K/scripts/render.mjs P V x --stills 0.5,1.4,... P/st && python3 K/scripts/sheet.py P/st P/st.jpg`. Satu frame di akhir tiap adegan dan satu di tengah tiap perpindahan. LIHAT, perbaiki, ulangi.
8. `node K/scripts/render.mjs P V OUT.mp4`, lalu cek frame dari MP4 jadinya.
9. Bila diminta "before after": `python3 K/scripts/showcase.py V OUT.mp4 P/sc --items "Teks ikut ucapan@1.2;Ganti latar@1.6;..."` lalu `node K/scripts/render.mjs P/sc OUT.mp4 BANDING.mp4 --page showcase.html`. Berlaku untuk hasil skill mana pun. Centang hanya yang memang ada di hasilnya.

## project.json

- `speaker` {`x`,`y`,`w`,`h`}: letak bidang rekaman di kanvas. Kepala sebaiknya mulai di y 850-950 supaya bagian atas kosong untuk teks. Dinding di atasnya diteruskan otomatis. `speakerFrames`, `roomFrames` = jumlah file di `speaker/` dan `band/`.
- `scenes[]`: `at`, `bg`, `in`, `text[]`, `props[]`, `zoom` [awal, akhir], `ease` (detik, untuk zoom keluar cepat), `speaker` true/false.
  - `bg`: `room` (rekaman asli), `stage` (panggung merah; `orb` {`src`,`r`,`y`} = foto bulat di belakang kepala), `void` (merah gelap tanpa pembicara), `paper` (kertas untuk kolase), `foto` (`src`, `dim`, `tint`, `fx`, `fy`).
  - `in`: `smear` (geser kabur), `pole` (tiang menyapu), `dots` (titik cetak), `zoom`, atau kosong.
- `text[]`: `type`, `w` [indeks kata awal, akhir], `t` (tulisan pengganti), `x`, `y` (titik tengah), `size`, `rot`, `at`, `to`, `front`.
  - `hero` kata kunci hijau limau; `thin` kata sambung; `tag` label putih; `tagred` label merah; `box` label hitam. Di `paper`: `serif`, `mark` (stabilo), `poster`.
- `props[]`: `type`, `at`, `to`, `x`, `y`, `rot`, `front`.
  - Foto: `cut` (`src`, `w`, `rim` warna tepi, `flip`, `color`), `card` (`src`, `w`, `h`). Kertas: `poster` (`w`,`h`,`t`,`th`), `sheet` (`title`,`rows`,`big`), `bars` (`v`[]).
  - Coretan: `ring` `circle` `wave` `under` `arrow` (`from`,`to`,`bend`) `star` `bubbles` `box` (empat titik seleksi) `load`.
  - `src: "skill:peta-indonesia.svg"` = peta Indonesia (`tint`).
- `endcard` {`at`,`wordmark`,`credit`}, `logo`, `colors`. `duration` = akhir ucapan + sekitar 2,5 detik.

## Aturan

- Semua foto dicatat di `P/foto/kredit.json`. Foto CC BY **wajib** disebut: isi `endcard.credit`, atau minta pengguna menaruhnya di caption.
- Jangan memakai foto orang yang wajahnya dikenali untuk menggambarkan "miskin", "korban", atau hal buruk lain. Pilih tempat, benda, atau kerumunan dari jauh. Hindari foto berlogo merek.
- Satu `hero` per frasa. Teks tidak menutupi wajah.
- Pembicara tampil di sedikitnya setengah durasi. `paper` 3-4 kali, `void` sekali.
- Diagram batang di `paper` adalah ilustrasi, beri tahu pengguna.
- Merek bawaan Tachverse; merek lain cukup mengganti `logo` dan `wordmark`.

Font Figtree, Archivo, Instrument Serif, Covered By Your Grace: OFL. Peta: Natural Earth, domain publik. Pemotong objek: IS-Net (Apache 2.0). Pemotong pembicara: Robust Video Matting (GPL-3.0), diunduh terpisah.
