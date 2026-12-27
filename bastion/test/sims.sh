#!/bin/bash
# sims.sh [parties par héros] [difficulté] [héros…] : lance les robots en parallèle (4 à la fois)
cd "$(dirname "$0")/.."; N=${1:-40}; D=${2:-0}; shift 2; L=${@:-simon lun usayuko ashura silva lysia miles daniel}
printf '%s\n' $L | xargs -P 4 -I{} timeout 170 node test/bot.mjs {} $N $D
