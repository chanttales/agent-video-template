---
name: loudword-kinetics-red
description: Ubah klip talking-head atau podcast menjadi video vertikal 9:16 bergaya tipografi kinetik editorial - pembicara hitam-putih yang dipotong dari latarnya, palet krem/hitam/merah, kata kunci raksasa yang muncul tepat saat diucapkan, B-roll hitam-putih, transisi whip dan iris. Pakai saat pengguna minta mengedit klip, podcast, reels, TikTok atau shorts dengan teks kinetik, "pakai loudword-kinetics-red", caption per kata, atau gaya before/after seperti ini.
---

# Loudword Kinetics Red

Input: satu video orang bicara. Output: MP4 1080x1920. Ucapan asli tidak pernah dipotong, diubah, atau diganti.

Baca `references/analisis-gaya.md` sebelum menyusun adegan: di sana ada ukuran, durasi dan alasan gayanya.

## Alur

`K` = folder skill ini, `P` = folder kerja baru, `V` = video. Set `NODE_PATH=$(npm root -g)` bila Playwright terpasang global.

1. **Siapkan** (sekali): `bash K/scripts/setup.sh`
2. **Transkrip + matte**, jalankan bersamaan:
   - `python3 K/scripts/transcribe.py V P/words.json --lang id`
   - `python3 K/scripts/matte.py V P/speaker` (kira-kira 0,1-0,2 detik per frame dengan 4 inti)
3. **Periksa transkrip.** Kata bertanda `check` cocoknya lemah. Baca seluruh kalimat dan perbaiki salah dengar yang jelas lewat `fix` di project.json (indeks kata -> teks), misalnya "hair" -> "hire". Jangan memperhalus ucapan. Kalau maknanya meragukan, laporkan ke pengguna.
4. **Periksa matte** di atas merah dan krem. Kalau mic atau lengan boom bolong, ulangi dengan `--keep x,y,w,h` (pecahan 0-1).
5. **Susun `P/project.json`** (di bawah). Contoh kecil yang bisa langsung dirender (tanpa pembicara): `assets/contoh-project.json` dan `assets/contoh-words.json`.
6. **B-roll**: foto berlisensi dari pengguna, atau `node K/scripts/broll.mjs P/broll ~/.cache/loudword-kinetics-red/node_modules/three robot chip ...`. Bawaan: `robot briefcase stopwatch chip room archive sheet0-2`. Objek baru = satu fungsi di `broll.html`. Foto harus hitam-putih; objek harus PNG/WebP transparan.
7. **Pratinjau**: `node K/scripts/render.mjs P V x --stills 0.9,1.7,... P/st && python3 K/scripts/sheet.py P/st P/st.jpg`. Ambil satu frame saat tiap kata kunci tampil dan satu di tengah tiap transisi. LIHAT gambarnya, perbaiki, ulangi.
8. **Render**: `node K/scripts/render.mjs P V hasil.mp4`, lalu periksa frame dari MP4 jadinya dan durasinya.

## Menyusun adegan

- Pecah ucapan per gagasan, 1,5-3 detik per adegan. Tiap adegan 1-2 frasa.
- Tiap frasa punya SATU kata kunci: kata yang kalau dibaca sendirian masih bercerita. Biasanya di ujung frasa. Jangan jadikan makian atau kata sambung sebagai kata kunci.
- Adegan bersebelahan harus beda latar ATAU beda jenis visual. Wajah kembali tiap 2-3 adegan, dan selalu pada kalimat yang paling emosional.
- B-roll menerjemahkan kata kuncinya secara harfiah atau lewat satu metafora yang langsung terbaca.
- Merah penuh hanya untuk titik balik: 1-2 kali per 15 detik.
- Taruh transisi di jeda bicara, 0,1-0,3 detik sebelum kata pertama adegan berikutnya.

## project.json

```json
{"fps":30,"duration":29.6,"speakerFrames":835,
 "header":["kiri","kanan"], "logo":"tachverse-logo.svg", "credit":"Sumber: ...", "colors":{"red":"#be0035"},
 "fix":{"6":"hire"},
 "scenes":[{"at":0,"in":"whip","bg":"paper","ghost":"HIRE","textY":268,
   "visual":{"type":"speaker"},
   "phrases":[{"words":[0,5],"key":[4,5],"break":[5]}]}],
 "endcard":{"at":27.85,"logo":"tachverse-logo.svg","wordmark":"tachverse-wordmark.svg"}}
```

- `words`/`key` = rentang indeks (inklusif) di words.json. Sebelum key = teks tipis, sesudahnya = ekor kecil. `break` = indeks yang memulai baris baru. Tanpa `key`, frasa hanya teks tipis.
- `bg`: `paper` `black` `red`. `in`: `whip` `whipY` `iris` `zoom` `cut`.
- `visual.type`: `speaker` | `portrait` (lingkaran + cincin) | `frame` (`src`, `h`) | `full` (`src`, `dim`, `scan`) | `object` (`src`, `w`, `y`; `hand`,`turn` untuk jarum stopwatch) | `orbit` (`src[]`, `n`, `into` = detik saat terisap ke lingkaran).
- Merek bawaan **Tachverse**: salin `K/assets/tachverse-logo.svg` dan `tachverse-wordmark.svg` ke `P`. `logo` di tingkat atas = pojok kanan atas (otomatis hitam di krem, putih di hitam/merah); `endcard.logo` = dalam lingkaran penutup. Untuk merek lain, ganti keduanya dengan logo putih transparan, atau pakai `endcard.mark` (teks) + `size`. `endcard.wordmark` = tulisan merek di bawah lingkaran (SVG putih, `wordmarkWidth` bawaan 500). Tanpa itu dipakai teks `label`, yang tampil sesuai huruf besar-kecil yang ditulis.
- `days`: deret kotak yang terisi satu per satu (`labels`, `y`, `in`, `time`).
- `speakerFrames` = jumlah file di `P/speaker`. `duration` = akhir ucapan + sekitar 1,8 detik untuk kartu penutup.

## Jangan

- Memakai logo, nama atau akun kreator lain. `logo` dan `credit` hanya dari pengguna; kalau tidak ada, kosongkan dan beri tahu.
- Menaruh kata kunci dua baris di atas `speaker`: ekornya tertutup rambut. Satu baris, atau pindah ke visual lain.
- Melewatkan langkah melihat pratinjau.

Lisensi: RobustVideoMatting GPL-3.0; cek juga lisensi model ASR sebelum mendistribusikan ulang.
