# Trilha do "É HOJE" v2: refrão final de "1000 Graus" começando 0,4 s antes do drop.
# Som com motivo: sucção reversa até o drop → IGNIÇÃO (impacto + rugido de fogo + estalos) quando as letras acendem;
# woosh vertical no tilt das brasas para o louvor; fogo curto nas trocas por queima; impactos nas paradas da banda.
# uso: python3 camp/hoje/audio_hoje_v2.py saida.wav
import json
import os
import subprocess
import sys
import wave
import numpy as np
sys.path.insert(0, 'camp/contagem')
sys.path.insert(0, 'camp/hoje')
import audio_faltam4 as A
from audio_hoje import fire

SR = A.SR
B = json.load(open('camp/hoje/beats_hoje.json'))
BT = B['beats_rel']
T0 = BT[64] - 0.40
DUR = BT[142] + 2.9 - T0


def tb(i):
    return BT[i] - T0


def music():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(B['inicio'] + T0), '-t', str(DUR), '-i', B['musica'],
                          '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    m = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = len(m)
    env = np.ones(n)
    fi, fo = int(.03 * SR), int(1.0 * SR)
    env[:fi] = np.linspace(0, 1, fi)
    env[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
    return m * env[:, None]


if __name__ == '__main__':
    out = sys.argv[1]
    mus = music()
    sfx = np.zeros_like(mus)
    tt = np.arange(len(mus)) / SR
    duck = np.ones(len(mus))
    # 0–0,4 s: a música da subida bem baixa + sucção (woosh invertido) até o drop
    duck = np.minimum(duck, np.where(tt < tb(64), .35, 1.0))
    suck = A.riser(.4) * 1.3
    A.place(sfx, suck, at=tb(64) - .4)
    A.place(sfx, A.impact(1.8, 42, 1.0) * 1.4, at=tb(64))
    A.place(sfx, fire(2.8) * 1.2, at=tb(64) + .01)
    ev = [tb(64)]
    A.place(sfx, A.woosh(.55, 300, 8000, .75) * 3.4, end_at=tb(80), peak=.75); ev.append(tb(80))   # tilt
    for tq in (tb(96), tb(116)):                                                                    # queimas
        A.place(sfx, fire(1.0) * .9, at=tq - .2)
        A.place(sfx, A.woosh(.5, 250, 6000, .7) * 2.6, end_at=tq, peak=.7); ev.append(tq)
    A.place(sfx, A.woosh(.9, 150, 6000, .85) * 2.4, end_at=tb(124), peak=.85)
    A.place(sfx, A.impact(1.4, 46, 1.0) * 1.0, at=tb(124)); ev.append(tb(124))
    A.place(sfx, A.impact(1.0, 55, .7) * .7, at=tb(134))
    A.place(sfx, A.impact(1.0, 58, .6) * .6, at=tb(129))
    A.place(sfx, A.impact(2.2, 40, 1.0) * 1.3, at=tb(142)); ev.append(tb(142))
    A.place(sfx, fire(2.4) * .7, at=tb(142) + .01)
    for e in ev:
        duck = np.minimum(duck, 1 - .45 * np.exp(-((tt - e) / .35) ** 2))
    mix = mus * duck[:, None] * .85 + sfx * .85
    mix = np.tanh(mix * 1.1) / np.tanh(1.1) * .97
    tmp = out + '.tmp.wav'
    wv = wave.open(tmp, 'wb')
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR)
    wv.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); wv.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), out])
    os.remove(tmp)
    print('ok', out, round(DUR, 2))
