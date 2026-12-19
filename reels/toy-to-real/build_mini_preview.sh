#!/usr/bin/env bash
# Черновик тренда «игрушка → настоящая» из одного исходника (вариант Б):
# начало — эффект миниатюры (кроп 12%: убирает пятно и чёрный край у объектива),
# (tilt-shift + насыщенность + 12 к/с),
# переход спрятан в брызгах, закрывающих объектив (12,48 с исходника),
# дальше — реальная скорость и полный звук.
# Использование: build_mini_preview.sh ИСХОДНИК.mp4 ВЫХОД.mp4
set -euo pipefail
SRC="$1"; OUT="$2"
DIR="$(cd "$(dirname "$0")" && pwd)"
MASK="$(mktemp --suffix=.png)"
python3 - "$MASK" <<'PY'
import sys
import numpy as np
from PIL import Image
H, W = 1280, 720
y = np.arange(H) / H
sharp = 1 - np.clip((np.abs(y - 0.61) - 0.06) / 0.12, 0, 1)   # 1 = резкая полоса
Image.fromarray((np.tile(sharp[:, None], (1, W)) * 255).astype("uint8")).save(sys.argv[1])
PY
SC="scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p,fps=25,settb=AVTB"
ffmpeg -v error -y -i "$SRC" -loop 1 -t 6 -i "$MASK" -filter_complex "
[0:v]trim=2.4:8.2,setpts=PTS-STARTPTS,crop=iw*0.88:ih*0.88:iw*0.06:ih*0.02,scale=720:1280,eq=saturation=1.7:contrast=1.18:brightness=0.02,split[a][b];
[b]boxblur=16:2[bl];
[1:v]format=gray,setpts=PTS-STARTPTS[m];
[a][m]alphamerge[sh];
[bl][sh]overlay=shortest=1:format=auto,setpts=0.5*PTS,fps=12,$SC[v1];
[0:v]trim=12.48:16.0,setpts=PTS-STARTPTS,eq=contrast=1.05:saturation=1.1,$SC[v2];
[0:v]trim=23.1:28.6,setpts=PTS-STARTPTS,eq=contrast=1.05:saturation=1.1,$SC[v3];
[v1][v2]xfade=transition=fade:duration=0.12:offset=2.78,settb=AVTB[v12];
[v12][v3]concat=n=2:v=1:a=0[vout];
[0:a]atrim=2.4:8.2,asetpts=PTS-STARTPTS,atempo=2.0,lowpass=f=700,volume=0.35[a1];
[0:a]atrim=12.48:16.0,asetpts=PTS-STARTPTS,afade=t=out:st=3.47:d=0.05[a2];
[0:a]atrim=23.1:28.6,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=5.0:d=0.5[a3];
[a1][a2]acrossfade=d=0.12[a12];
[a12][a3]concat=n=2:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[aout]
" -map "[vout]" -map "[aout]" -c:v libx264 -preset slow -crf 18 -profile:v high -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
rm -f "$MASK"
echo "Готово: $OUT"
