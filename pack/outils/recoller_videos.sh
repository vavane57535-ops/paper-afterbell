#!/usr/bin/env bash
# Recolle les vidéos coupées en morceaux (fichiers « nom.morceauXsurN.mp4 ») en « nom.mp4 », sans réencodage.
# Les morceaux sont supprimés seulement si le recollage a réussi. À lancer depuis n'importe où.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
if ! command -v ffmpeg >/dev/null; then
  echo "ffmpeg manquant : installe-le (par ex. « apt-get install -y ffmpeg ») puis relance."; exit 1
fi
trouve=0
while IFS= read -r groupe; do
  trouve=1
  base="${groupe%.morceau*}"
  n="${groupe##*sur}"
  liste="$(mktemp)"; complet=1
  for i in $(seq 1 "$n"); do
    f="$base.morceau${i}sur${n}.mp4"
    if [ -f "$f" ]; then printf "file '%s'\n" "$(realpath "$f")" >> "$liste"
    else echo "MANQUE : $f (voir MANIFESTE_DES_PARTIES.txt pour le numéro de la partie)"; complet=0; fi
  done
  if [ "$complet" = 1 ]; then
    if ffmpeg -nostdin -v error -y -f concat -safe 0 -i "$liste" -map 0 -c copy -movflags +faststart "$base.recollage.mp4"; then
      mv "$base.recollage.mp4" "$base.mp4"
      for i in $(seq 1 "$n"); do rm -f "$base.morceau${i}sur${n}.mp4"; done
      echo "OK : $base.mp4"
    else
      rm -f "$base.recollage.mp4"; echo "ÉCHEC du recollage : $base.mp4 (les morceaux sont gardés)"
    fi
  else
    echo "Pas recollé (morceaux manquants) : $base.mp4 — les morceaux présents se regardent quand même un par un."
  fi
  rm -f "$liste"
done < <(find . -name '*.morceau*sur*.mp4' | sed -E 's/\.morceau[0-9]+sur([0-9]+)\.mp4$/.morceau_sur\1/' | sort -u)
[ "$trouve" = 1 ] || echo "Aucun morceau à recoller (déjà fait, ou parties pas encore dézippées)."
