#!/bin/sh
# monta o arquivo de 15 min (abertura 9 s + parte calma 24 s x37 + saida 3 s) a partir de ../saida.  uso: sh montar.sh   (precisa de ffmpeg)
cd "$(dirname "$0")/../saida"; ffmpeg -y -loglevel error -i vigilia_2-calma_24s.mp4 -t 3 -vf "fade=t=out:st=1.0:d=1.9" -c:v libx264 -preset slow -crf 21 -g 240 -video_track_timescale 15360 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 /tmp/fim3.mp4
(echo "file '$PWD/vigilia_1-abertura_9s.mp4'"; for i in $(seq 37); do echo "file '$PWD/vigilia_2-calma_24s.mp4'"; done; echo "file '/tmp/fim3.mp4'") > /tmp/lista.txt; ffmpeg -y -loglevel error -f concat -safe 0 -i /tmp/lista.txt -c copy -movflags +faststart vigilia-15min_deixar-repetindo.mp4
