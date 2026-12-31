#!/bin/bash
# monta o countdown inteiro.   uso: juntar.sh <pasta de trabalho> <mp4 final>      (minutos ~17 min, 10 s + virada ~12 min, descanso ~5 min, em 4 nucleos)
F=$1; mkdir -p $F
python3 rapido.py video $F & M=$!
python3 render.py final $F; python3 descanso.py $F/z3.tmp.mp4 && mv $F/z3.tmp.mp4 $F/z3_descanso.mp4; wait $M
[ $(ls $F/r??.mp4 | wc -l) = 20 ] || python3 rapido.py video $F
(for n in $(seq -w 0 19); do echo "file '$F/r$n.mp4'"; done; echo "file '$F/z1_dez.mp4'"; echo "file '$F/z2_virada.mp4'"; for i in $(seq 13); do echo "file '$F/z3_descanso.mp4'"; done) > $F/lista.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i $F/lista.txt -c copy -movflags +faststart $2 && echo JUNTOOK
