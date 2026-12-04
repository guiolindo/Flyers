"""Áudio da v2 do "O que levar no Camp": a MÚSICA ORIGINAL do TikTok de referência (trap cristão) + erros de gravação.
- 0 a 15,6 s: a faixa como está no vídeo de referência (cortada antes da vinheta do TikTok, que começa em 15,6 s).
- 15,6 a 16,8 s: eco (reverb) do fim da música, enquanto o logo final está na tela.
- 16,8 s em diante: um erro de gravação curto com o som original (risada), sem música.
uso: python3 camp/levar/audio_levar2.py referencia.mp4 saida.wav
"""
import subprocess
import sys
import numpy as np
import soundfile as sf

SR = 48000
REF, OUT = sys.argv[1], sys.argv[2]
VD = 'assets/camp/10_videos_levar/'
T_MUS, T_CAUDA = 15.6, 1.2                                          # a música termina com eco enquanto o logo final está na tela
ERROS = [('v01', 2.15, 3.75), ('v02', 2.4, 3.99)]      # dois erros curtos (mesmos trechos do levar2.py)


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
# cauda: o fim da música ecoando (só o reverb), para o logo final não terminar num corte seco
from pedalboard import Pedalboard, Reverb  # noqa: E402
ult = np.concatenate([mus[-int(.5 * SR):] * np.linspace(0, 1, int(.5 * SR))[:, None] ** .5,
                      np.zeros((int((T_CAUDA + .5) * SR), 2), np.float32)])
eco = Pedalboard([Reverb(room_size=.85, damping=.4, wet_level=1.0, dry_level=0.0, width=1.0)])(ult.T.copy(), SR).T
cauda = eco[int(.5 * SR):int((.5 + T_CAUDA) * SR)] * .9
cauda *= np.linspace(1, 0, len(cauda))[:, None] ** 2
mus = bordas(mus, 4)

partes = [mus, cauda.astype(np.float32)]
for nome, a, b in ERROS:
    # o vídeo do clipe começa alguns ms depois do áudio (start_time); o quadro 0 é esse instante → desloca o áudio junto
    st = float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=start_time', '-of',
                               'csv=p=0', VD + nome + '.mp4'], capture_output=True, text=True).stdout.strip().strip(',') or 0)
    x = ler(VD + nome + '.mp4', a + st, b + st)
    n = int(round((b - a) * SR))
    x = np.concatenate([x, np.zeros((max(0, n - len(x)), 2), np.float32)])[:n]   # áudio do clipe às vezes é mais curto
    pk = np.percentile(np.abs(x), 99.9) + 1e-6
    x = bordas(np.clip(x * (.4 / pk), -.95, .95), 15)
    if nome == ERROS[-1][0]:
        x[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
    partes.append(x)
y = np.concatenate(partes)
sf.write(OUT, y, SR, subtype='PCM_16')
print('áudio', round(len(y) / SR, 2), 's')
