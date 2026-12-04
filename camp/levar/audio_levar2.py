"""Áudio da v2 do "O que levar no Camp": a MÚSICA ORIGINAL do TikTok de referência (trap cristão) + erros de gravação.
- 0 a 15,6 s: a faixa como está no vídeo de referência (cortada antes da vinheta do TikTok, que começa em 15,6 s).
- 15,6 a 16,0 s: som de "rebobinar" (o próprio trecho final da música ao contrário, acelerado).
- 16,0 s em diante: o som original dos vídeos do grupo (risadas) nos erros de gravação, sem música.
uso: python3 camp/levar/audio_levar2.py referencia.mp4 saida.wav
"""
import subprocess
import sys
import numpy as np
import soundfile as sf

SR = 48000
REF, OUT = sys.argv[1], sys.argv[2]
VD = 'assets/camp/10_videos_levar/'
T_MUS, T_REW = 15.6, 0.4
ERROS = [('v01', 2.15, 3.75), ('v03', 1.0, 2.39), ('v02', 2.4, 3.99)]   # mesmos trechos do levar2.py
FIM = 1.0                                                            # segura o último quadro com o @


def ler(arq, a=None, b=None):
    cmd = ['ffmpeg', '-v', 'error']
    if a is not None:
        cmd += ['-ss', str(a), '-t', str(b - a)]
    cmd += ['-i', arq, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()


def bordas(x, ms=12):
    n = int(SR * ms / 1000)
    r = np.linspace(0, 1, n)[:, None]
    x[:n] *= r
    x[-n:] *= r[::-1]
    return x


mus = ler(REF)[:int(T_MUS * SR)]
mus = bordas(mus, 6)
# rebobinar: os últimos 3 s da música ao contrário, comprimidos em 0,4 s (agudo, rápido)
tr = mus[-int(3.0 * SR):][::-1]
idx = np.linspace(0, len(tr) - 1, int(T_REW * SR))
rew = np.stack([np.interp(idx, np.arange(len(tr)), tr[:, c]) for c in (0, 1)], 1)
rew *= np.linspace(.55, .1, len(rew))[:, None]
rew = bordas(rew, 8)

partes = [mus, rew]
for nome, a, b in ERROS:
    x = ler(VD + nome + '.mp4', a, b)
    n = int(round((b - a) * SR))
    x = np.concatenate([x, np.zeros((max(0, n - len(x)), 2), np.float32)])[:n]   # áudio do clipe às vezes é mais curto
    pk = np.percentile(np.abs(x), 99.9) + 1e-6
    x = bordas(np.clip(x * (.55 / pk), -.95, .95), 15)
    partes.append(x)
partes.append(np.zeros((int(FIM * SR), 2), np.float32))
y = np.concatenate(partes)
sf.write(OUT, y, SR, subtype='PCM_16')
print('áudio', round(len(y) / SR, 2), 's')
