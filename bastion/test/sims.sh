#!/bin/sh
# Lance les simulations en parallèle, un groupe par processus. Usage : sh test/sims.sh [parties]
cd "$(dirname "$0")/.." || exit 1
for g in ${GROUPS_LIST:-simon lun usayuko ashura silva lysia miles daniel simon+lun ashura+miles usayuko+lysia+daniel ashura+silva+miles+daniel}; do node test/bot.mjs "${1:-20}" "$g" & done; wait
