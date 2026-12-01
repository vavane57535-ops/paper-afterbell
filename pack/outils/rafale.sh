#!/bin/bash
# rafale.sh <video> <debut_s> <nb_images> <sortie.jpg> [colonnes]  -> images CONSÉCUTIVES (pour vérifier un coup image par image)
V=$1; T=$2; N=$3; OUT=$4; C=${5:-6}
ffmpeg -v error -y -ss "$T" -i "$V" -frames:v "$N" -vf "scale=320:-2,drawtext=text='%{n}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=${C}x$(( (N + C - 1) / C )):padding=2" -frames:v 1 "$OUT" && echo "$OUT"
