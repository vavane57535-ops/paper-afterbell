#!/bin/bash
# verif_son.sh <video_ou_wav>  -> volume intégré (LUFS) et crête réelle (dBTP). Cible : -14 à -16 LUFS, crête < -1 dBTP (mesurer APRÈS l'encodage AAC)
ffmpeg -hide_banner -nostats -i "$1" -map 0:a:0 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2
