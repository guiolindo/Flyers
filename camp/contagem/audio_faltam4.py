# Trilha do "Faltam 4 dias": trecho de "1000 Graus" (Renascer Praise) a partir de 55,97 s, refrão batendo no "4",
# + efeitos sonoros sintetizados (woosh, impacto, riser) nos pontos-chave do vídeo.
# uso: python3 camp/contagem/audio_faltam4.py saida.wav
import json
import subprocess
import sys
import numpy as np
import importlib.util

SR = 48000
spec = importlib.util.spec_from_file_location('v', 'camp/contagem/faltam4_pro.py')
# só os tempos (sem carregar vídeos): lê as constantes diretamente do json + mesma regra do script
B = json.load(open('camp/contagem/beats_1000graus.json'))
BT = [b for b in B['beats_rel'] if b >= 1.5 - 1e-3]
DUR = 14.5
B0, B1 = BT[0], BT[5]
ZT = B1 - .5
SEC_STARTS = [BT[5 + 6], BT[5 + 11], BT[5 + 16]]   # início das seções 2–4 (whip)
G0 = BT[26]
rng = np.random.default_rng(7)


def music():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(B['inicio']), '-t', str(DUR), '-i', B['musica'],
                          '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    m = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = len(m)
    env = np.ones(n)
    fi, fo = int(.25 * SR), int(.9 * SR)
    env[:fi] = np.linspace(0, 1, fi)
    env[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo)) ** 2          # fade musical (cosseno)
    return m * env[:, None]


def bandnoise(dur, f0, f1, q=3.0):
    """ruído com filtro passa-banda varrendo de f0 a f1 (woosh)."""
    n = int(dur * SR)
    x = rng.normal(0, 1, n)
    X = np.fft.rfft(x)
    out = np.zeros(n)
    seg = 2048
    win = np.hanning(seg)
    for s in range(0, n - seg, seg // 2):
        c = f0 + (f1 - f0) * (s / max(n - seg, 1))
        Xs = np.fft.rfft(x[s:s + seg] * win)
        f = np.fft.rfftfreq(seg, 1 / SR)
        g = np.exp(-((np.log(f + 1) - np.log(c)) ** 2) * q)
        out[s:s + seg] += np.fft.irfft(Xs * g, seg)
    return out / (np.abs(out).max() + 1e-9)


def woosh(dur, peak_at, f0=300, f1=4000, rev=False):
    x = bandnoise(dur, f0, f1)
    n = len(x)
    t = np.linspace(0, 1, n)
    env = (np.sin(np.pi * np.clip(t / peak_at, 0, 1) / 2) ** 2) * np.where(t < peak_at, 1, np.exp(-(t - peak_at) * 9))
    if rev:
        env = env[::-1]
    x = x * env
    st = np.stack([x * (1 - .3 * t), x * (.7 + .3 * t)], 1)          # passa da esquerda pra direita
    return st


def impact(dur=1.2, f=52):
    n = int(dur * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (f + 40 * np.exp(-t * 25)) * t) * np.exp(-t * 3.2)
    click = rng.normal(0, 1, n) * np.exp(-t * 60) * .35
    x = np.tanh((sub + click) * 1.6)
    return np.stack([x, x], 1)


def riser(dur):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    x = bandnoise(dur, 400, 7000, 2.5) * t ** 2.2
    tone = np.sin(2 * np.pi * np.cumsum(200 + 600 * t ** 2) / SR) * t ** 3 * .25
    y = x + tone
    return np.stack([y, y], 1)


def place(buf, s, at):
    i = int(at * SR)
    j = min(i + len(s), len(buf))
    if j > i >= 0:
        buf[i:j] += s[:j - i]


if __name__ == '__main__':
    out = sys.argv[1]
    mus = music()
    sfx = np.zeros_like(mus)
    place(sfx, woosh(.75, .8) * .55, B0 - .6)            # woosh chegando no "4"
    place(sfx, impact(1.0, 58) * .55, B0)                 # o "4" assenta
    place(sfx, woosh(.55, .9, 200, 6000) * .5, ZT)        # atravessa o número
    place(sfx, impact(1.2, 48) * .6, B1)                  # cai dentro do sítio
    for s0 in SEC_STARTS:                                 # whip-pans entre seções
        place(sfx, woosh(.35, .55, 500, 5000) * .4, s0 - .17)
    place(sfx, riser(1.1) * .35, G0 - 1.1)                # sobe para a cartela
    place(sfx, impact(1.4, 45) * .6, G0)                  # cartela
    mix = mus * .9 + sfx
    mix /= max(1.0, np.abs(mix).max() / .98)
    pcm = (mix * 32767).astype(np.int16)
    import wave
    w = wave.open(out, 'wb')
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes()); w.close()
    print('ok', out, len(mix) / SR, 's')
