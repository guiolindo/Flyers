# Trilha do "Faltam 4 dias": "1000 Graus" (Renascer Praise) a partir de 55,11 s (tempo 1 de compasso),
# refrão (58,25 s) batendo no "4"; efeitos (woosh, impacto, riser) sintetizados e com ducking da música.
# uso: python3 camp/contagem/audio_faltam4.py saida.wav
import json
import subprocess
import sys
import wave
import numpy as np

SR = 48000
B = json.load(open('camp/contagem/beats_1000graus.json'))
BT = B['beats_rel']
DUR = 24.5
B0, B1, ZT = BT[8], BT[16], BT[14] + .1
SECS = [BT[24], BT[32], BT[40]]      # trocas de seção (whip)
G0 = BT[48]
rng = np.random.default_rng(7)


def music():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(B['inicio']), '-t', str(DUR), '-i', B['musica'],
                          '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    m = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = len(m)
    env = np.ones(n)
    fi, fo = int(.08 * SR), int(1.4 * SR)
    env[:fi] = np.linspace(0, 1, fi)
    env[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
    return m * env[:, None]


def sweep_noise(dur, f0, f1, bw=.9):
    """ruído com passa-banda (STFT) varrendo f0→f1, em escala log."""
    n = int(dur * SR)
    x = rng.normal(0, 1, n + 4096)
    seg, hop = 2048, 512
    win = np.hanning(seg)
    out = np.zeros(n + 4096)
    f = np.fft.rfftfreq(seg, 1 / SR)
    for s in range(0, n, hop):
        c = np.exp(np.log(f0) + (np.log(f1) - np.log(f0)) * (s / n))
        g = np.exp(-((np.log(f + 1) - np.log(c)) ** 2) / (2 * bw ** 2))
        out[s:s + seg] += np.fft.irfft(np.fft.rfft(x[s:s + seg] * win) * g, seg) * win
    out = out[:n]
    return out / (np.abs(out).max() + 1e-9)


def woosh(dur, f0=250, f1=6000, peak=.85):
    """sobe até o pico (no momento do evento) e cai rápido; passa da esquerda para a direita."""
    x = sweep_noise(dur, f0, f1)
    t = np.linspace(0, 1, len(x))
    env = np.where(t < peak, (t / peak) ** 2.2, np.exp(-(t - peak) / (1 - peak) * 4))
    x = x * env
    pan = np.clip(t * 1.2, 0, 1)
    return np.stack([x * (1 - .5 * pan), x * (.5 + .5 * pan)], 1)


def impact(dur=1.3, f=50, k=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(f + 70 * np.exp(-t * 30)) / SR) * np.exp(-t * 2.8)
    body = sweep_noise(dur, 900, 120, 1.2) * np.exp(-t * 9) * .5
    click = rng.normal(0, 1, n) * np.exp(-t * 90) * .4
    x = np.tanh((sub + body + click) * 1.8) * k
    return np.stack([x, x], 1)


def riser(dur):
    x = sweep_noise(dur, 300, 9000, 1.1)
    t = np.linspace(0, 1, len(x))
    tone = np.sin(2 * np.pi * np.cumsum(180 + 900 * t ** 2.5) / SR) * .3
    y = (x + tone) * t ** 2.4
    return np.stack([y, y], 1)


def place(buf, s, end_at=None, at=None, peak=None):
    """posiciona o som: 'at' = início; 'end_at' + 'peak' = pico do som cai no instante end_at."""
    i = int(((end_at - peak * len(s) / SR) if end_at is not None else at) * SR)
    j = min(i + len(s), len(buf))
    if j > i >= 0:
        buf[i:j] += s[:j - i]


if __name__ == '__main__':
    out = sys.argv[1]
    mus = music()
    sfx = np.zeros_like(mus)
    duck = np.ones(len(mus))
    events = []
    w = woosh(1.1, 200, 7000, .85); place(sfx, w * 2.6, end_at=B0, peak=.85); events.append(B0)   # woosh do "4"
    place(sfx, impact(1.4, 52, 1.0) * 1.1, at=B0)
    w = woosh(.8, 150, 8000, .9); place(sfx, w * 2.3, end_at=B1, peak=.9); events.append(B1)       # atravessa o 4
    place(sfx, impact(1.3, 46, 1.0) * 1.0, at=B1)
    for s0 in SECS:
        w = woosh(.6, 300, 8000, .7); place(sfx, w * 4.8, end_at=s0, peak=.7); events.append(s0)  # whips
    place(sfx, riser(1.6) * 1.2, at=G0 - 1.6)
    place(sfx, impact(1.6, 44, 1.0) * 1.1, at=G0); events.append(G0)
    # ducking: a música abaixa ~6 dB em volta de cada woosh/impacto
    tt = np.arange(len(mus)) / SR
    for e in events:
        duck = np.minimum(duck, 1 - .5 * np.exp(-((tt - e) / .35) ** 2))
    mix = mus * duck[:, None] * .85 + sfx * .9
    mix = np.tanh(mix * 1.1) / np.tanh(1.1) * .97          # limitador suave (não abaixa a música toda)
    pcm = (mix * 32767).astype(np.int16)
    wv = wave.open(out, 'wb')
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR)
    wv.writeframes(pcm.tobytes()); wv.close()
    print('ok', out)
