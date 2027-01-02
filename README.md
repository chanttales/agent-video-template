# agent-video-template

Kumpulan skill Claude Code yang mengubah klip orang bicara menjadi short video vertikal 1080x1920. Ucapan asli tidak diubah.

| Skill | Gaya | Cocok untuk |
|---|---|---|
| `loudword-kinetics-red` | tipografi raksasa, pembicara hitam-putih, krem/hitam/merah | opini, kutipan kuat, podcast |
| `plotline-charts-green` | satu garis grafik bercerita, pembicara berwarna, hijau/merah bata | uang, saham, risiko, penjelasan |
| `papertrail-receipts-blue` | kolase kertas, struk, stiker foto, biru ke kuning | gaji, tabungan, biaya, hitungan |
| `tinyworld-isometric-purple` | dunia miniatur 3D isometrik, pembicara di belakang maket, ungu | perbandingan, keseharian, tempat, perjalanan |
| `pixelrun-arcade-orange` | game 8-bit, pembicara pixel-art, dialog RPG, oranye | perjuangan, karier, peringatan, rekaman kecil atau buram |
| `popwindow-desktop-pink` | desktop penuh jendela pop-up, kursor, papan alur, merah muda | kerja, marketing, bisnis, sistem, langkah kerja |
| `pawnstage-studio-mono` | adegan 3D studio dengan Three.js, bidak catur, koin, pembicara di laptop, hitam putih merah | uang, ekonomi, mindset, metafora, rekaman lanskap |
| `pawnstage-cinema-mono` | gaya yang sama dirender dengan Blender: pantulan dan cahaya lebih realistis, jauh lebih lama | sama, kalau waktu render tidak masalah |
| `scrapcut-collage-lime` | kolase guntingan foto, kata kunci hijau limau di belakang kepala, panggung merah, plus video "mentah vs jadi" | opini, edukasi, sosial, ekonomi, bahan untuk calon klien |
| `matchday-broadcast-navy` | siaran bola di TV: papan skor, kartu pemain, papan taktik, biru tua | bisnis, strategi, persaingan, mental bertahan |
| `brainscan-anatomy-cyan` | layar pemindai medis: ukiran otak dan jantung menyala, garis detak, sian | kesehatan, belajar, pola pikir, sains |
| `heirloom-album-sepia` | album foto keluarga tua: foto bergerak, tulisan tangan, silsilah | cerita pribadi, keluarga, sejarah, nostalgia |
| `frontpage-tabloid-yellow` | koran kuning: judul raksasa, guntingan pembicara, cap merah, sobekan kertas | peringatan, kritik, utang, fakta mengejutkan |
| `slowframe-editorial-ivory` | esai sinematik: gambar suasana dalam bingkai gading, huruf tebal bertemu miring | renungan, waktu, hidup, kutipan, merek premium |

## Pakai

Butuh ffmpeg, Python 3, Node dengan Playwright (Chromium), dan font [Inter Display](https://rsms.me/inter/) (hanya untuk `loudword-kinetics-red`).

```bash
bash .claude/skills/loudword-kinetics-red/scripts/setup.sh
```

Perintah itu mengunduh model sekitar 1 GB. Semua skill berbagi model yang sama di `~/.cache/tachverse-video`. Lalu buka repo ini di Claude Code dan minta, misalnya:

> Edit klip.mp4 pakai skill loudword-kinetics-red. Jangan ubah ucapannya.

## Coba contohnya

Tanpa model dan tanpa rekaman; suaranya hening.

```bash
export NODE_PATH="$(npm root -g)" K=.claude/skills/loudword-kinetics-red
npm i --prefix kerja three
node $K/scripts/broll.mjs kerja/broll kerja/node_modules/three
cp $K/assets/contoh-project.json kerja/project.json
cp $K/assets/contoh-words.json kerja/words.json
cp $K/assets/tachverse-*.svg kerja/
ffmpeg -y -f lavfi -i anoisesrc=a=0.0001:d=7 -f lavfi -i color=black:s=108x192:d=7 kerja/hening.mp4
node $K/scripts/render.mjs kerja kerja/hening.mp4 kerja/hasil.mp4
```

Untuk `plotline-charts-green`, `papertrail-receipts-blue`, `tinyworld-isometric-purple`, `pixelrun-arcade-orange`, `popwindow-desktop-pink`, `matchday-broadcast-navy`, `brainscan-anatomy-cyan`, `heirloom-album-sepia`, `frontpage-tabloid-yellow`, dan `slowframe-editorial-ivory`, tanpa memasang three.js atau B-roll (ganti nama di baris pertama):

```bash
export NODE_PATH="$(npm root -g)" K=.claude/skills/plotline-charts-green
mkdir -p kerja2
cp $K/assets/contoh-project.json kerja2/project.json
cp $K/assets/contoh-words.json kerja2/words.json
cp $K/assets/tachverse-*.svg kerja2/
ffmpeg -y -f lavfi -i anoisesrc=a=0.0001:d=14 -f lavfi -i color=black:s=108x192:d=14 kerja2/hening.mp4
node $K/scripts/render.mjs kerja2 kerja2/hening.mp4 kerja2/hasil.mp4
```

Untuk `pawnstage-studio-mono`, adegan 3D-nya dirender dulu:

```bash
export NODE_PATH="$(npm root -g)" K=.claude/skills/pawnstage-studio-mono
mkdir -p kerja3
cp $K/assets/contoh-project.json kerja3/project.json
cp $K/assets/contoh-words.json kerja3/words.json
cp $K/assets/tachverse-*.svg kerja3/
ffmpeg -y -f lavfi -i anoisesrc=a=0.0001:d=14 -f lavfi -i color=black:s=108x192:d=14 kerja3/hening.mp4
node $K/scripts/scenes.mjs kerja3 --width 540
node $K/scripts/render.mjs kerja3 kerja3/hening.mp4 kerja3/hasil.mp4
```

Untuk `pawnstage-cinema-mono`, ganti nama skill di baris pertama, jalankan `bash $K/scripts/setup.sh` sekali (memasang Blender), dan ganti baris `scenes.mjs` dengan `python3 $K/scripts/scenes.py kerja3 --width 360 --samples 8`.

## Isi

Tiap skill di `.claude/skills/` berisi:

- `SKILL.md`: alur kerja, aturan adegan, format `project.json`
- `references/`: ukuran, durasi, dan alasan gayanya
- `scripts/`: transkrip, pemotong latar, perender, efek suara

Model diunduh terpisah dan punya lisensi sendiri (RobustVideoMatting: GPL-3.0).
