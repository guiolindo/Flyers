#!/bin/bash
# Gera a série inteira da contagem regressiva. Com música: ./gerar_todos.sh musica.mp3 <inicio_em_segundos>
cd "$(dirname "$0")/../.."
for n in 4 3 2 1 0; do
  nome=$([ $n = 0 ] && echo "e-hoje" || echo "faltam$n")
  python3 camp/contagem/contagem.py $n camp/contagem/saida/contagem_${nome}.mp4 "$@"
  ffmpeg -v error -y -i camp/contagem/saida/contagem_${nome}.mp4 -c:v libx264 -crf 26 -preset slow -vf scale=720:1280 -c:a copy -movflags +faststart camp/contagem/saida/contagem_${nome}_whatsapp.mp4
done
