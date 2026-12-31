while pgrep -f "rapido.py video" >/dev/null; do sleep 3; done
for i in 1 2; do grep -q MINUTOSOK /tmp/claude-0/s/400216165702/scratchpad/rap.log || python3 rapido.py video /tmp/claude-0/s/400216165702/scratchpad/fin >> /tmp/claude-0/s/400216165702/scratchpad/rap.log 2>&1; done
python3 descanso.py /tmp/claude-0/s/400216165702/scratchpad/fin/z3_descanso.mp4
(for n in $(seq -w 0 19); do echo "file '/tmp/claude-0/s/400216165702/scratchpad/fin/r$n.mp4'"; done; echo "file '/tmp/claude-0/s/400216165702/scratchpad/fin/z1_dez.mp4'"; echo "file '/tmp/claude-0/s/400216165702/scratchpad/fin/z2_virada.mp4'"; for i in $(seq 13); do echo "file '/tmp/claude-0/s/400216165702/scratchpad/fin/z3_descanso.mp4'"; done) > /tmp/claude-0/s/400216165702/scratchpad/fin/lista.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i /tmp/claude-0/s/400216165702/scratchpad/fin/lista.txt -c copy -movflags +faststart /tmp/claude-0/s/400216165702/scratchpad/CONTAGEM-2027.mp4 && echo JUNTOOK
