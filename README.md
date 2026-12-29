# agent-video-template

Skill Claude Code yang mengubah klip orang bicara menjadi video vertikal 1080x1920 bergaya tipografi kinetik: pembicara hitam-putih, palet krem/hitam/merah, dan kata kunci raksasa yang muncul saat diucapkan. Ucapan asli tidak diubah.

## Pakai

Butuh ffmpeg, Python 3, Node dengan Playwright (Chromium), dan font [Inter Display](https://rsms.me/inter/).

```bash
bash .claude/skills/loudword-kinetics-red/scripts/setup.sh
```

Perintah itu mengunduh model sekitar 1 GB. Lalu buka repo ini di Claude Code dan minta, misalnya:

> Edit klip.mp4 pakai skill loudword-kinetics-red. Jangan ubah ucapannya.

## Coba contohnya

Tanpa model dan tanpa rekaman; suaranya hening.

```bash
export NODE_PATH="$(npm root -g)" K=.claude/skills/loudword-kinetics-red
npm i --prefix kerja three
node $K/scripts/broll.mjs kerja/broll kerja/node_modules/three
cp $K/assets/contoh-project.json kerja/project.json
cp $K/assets/contoh-words.json kerja/words.json
cp $K/assets/tachverse-logo.svg kerja/
ffmpeg -f lavfi -i anoisesrc=a=0.0001:d=7 -f lavfi -i color=black:s=108x192:d=7 kerja/hening.mp4
node $K/scripts/render.mjs kerja kerja/hening.mp4 kerja/hasil.mp4
```

## Isi

- `SKILL.md`: alur kerja, aturan adegan, format `project.json`
- `references/analisis-gaya.md`: ukuran, durasi, dan alasan gayanya
- `scripts/`: transkrip, pemotong latar, B-roll 3D, perender, efek suara

Model diunduh terpisah dan punya lisensi sendiri (RobustVideoMatting: GPL-3.0).
