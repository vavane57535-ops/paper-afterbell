#!/bin/bash
# bilan.sh [parties par héros] [difficulté] : PV perdus et morts par rencontre, tous héros confondus
cd "$(dirname "$0")/.."; printf '%s\n' simon lun usayuko ashura silva lysia miles daniel | xargs -P 4 -I{} timeout 100 node test/bilan.mjs {} ${1:-12} ${2:-0} | awk -F'\t' '{n[$2]+=$3;s[$2]+=$4;m[$2]+=$5;H[$1]+=0} END{for(k in n) printf "%6.1f  %3d%%  n=%-4d %s\n",s[k]/n[k],100*m[k]/n[k],n[k],k}' | sort -rn | awk '$3!="n=1"' | head -${3:-45}
