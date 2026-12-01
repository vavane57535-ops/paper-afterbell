#!/bin/bash
# images_cles_ffprobe.sh <video> <debut_s> <fin_s>  -> liste des images clés (pour choisir où couper sans réencoder)
ffprobe -v error -select_streams v -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 -read_intervals "$2%$3" "$1"
