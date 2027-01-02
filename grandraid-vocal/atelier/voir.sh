#!/bin/bash
# voir.sh PERSO ECH X0 Y0 L H SORTIE.png scene:i:yeux:bouche…   (planche des images demandées, rendues par le moteur de l'appli)
p=$1; e=$2; x=$3; y=$4; l=$5; h=$6; s=$7; shift 7; cd "$(dirname "$0")/.."
target/release/examples/apercu assets/persos/$p.grv scene $e $x $y $l $h "$@" | python3 -c "
import sys,numpy as np,cv2
l,h=$l,$h;d=np.frombuffer(sys.stdin.buffer.read(),np.uint8).reshape(-1,h,l,4).astype(np.float32);d=(d[...,:3]+np.float32([150,140,120])*(1-d[...,3:]/255)).clip(0,255).astype(np.uint8);k=max(1,min(len(d),2500//l))
V=list(d)+[np.zeros_like(d[0])]*(-len(d)%k);cv2.imwrite('$s',np.vstack([np.hstack(V[i:i+k]) for i in range(0,len(V),k)]))"
