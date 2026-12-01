#!/bin/bash
# decoupe_livraison.sh <film.mp4> <taille_max_Mio> <t1> <t2> ...  -> coupe le film SANS réencoder aux temps donnés (choisir des débuts de scène
# qui tombent sur une image clé) : film_partie1.mp4, film_partie2.mp4...  L'appli Claude refuse les fichiers de plus de ~400 Mio.
F=$1; MAX=$2; shift 2; PREV=0; K=1
for T in "$@" END; do
  if [ "$T" = END ]; then ffmpeg -v error -y -ss $PREV -i "$F" -map 0 -c copy -movflags +faststart "${F%.mp4}_partie$K.mp4"
  else ffmpeg -v error -y -ss $PREV -to $T -i "$F" -map 0 -c copy -movflags +faststart "${F%.mp4}_partie$K.mp4"; PREV=$T; fi
  S=$(( $(stat -c %s "${F%.mp4}_partie$K.mp4") / 1048576 )); echo "partie $K : $S Mio"; [ $S -gt $MAX ] && echo "  TROP GROS (> $MAX Mio) : ajoute un point de coupe"
  K=$((K + 1))
done
