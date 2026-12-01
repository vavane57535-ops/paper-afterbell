#!/bin/bash
# burst.sh <video> <start> <dur> <fps> <outprefix> [cols rows tw th]
V="$1"; S="$2"; D="$3"; F="$4"; O="$5"; C="${6:-8}"; R="${7:-6}"; TW="${8:-240}"; TH="${9:-135}"
T=$(mktemp -d)
ffmpeg -v error -y -ss "$S" -t "$D" -i "$V" -map 0:v:0 -vf "fps=$F,scale=$((TW*2)):$((TH*2)):flags=bicubic" -q:v 3 "$T/f_%04d.jpg"
python3 /home/claude/work/clash/tools/sheet.py "$T" f_ "$O" "$F" "$C" "$R" "$TW" "$TH" "$S"
rm -rf "$T"
