"""Trilha ORIGINAL do vídeo "O que levar no Camp" (04/12). Pedido: "alguma música parecida com a do vídeo" (referência TikTok,
beat de grave forte ~110 BPM) e, perguntado, o Guilherme escolheu "parecida mesmo" (808 e chimbal rápido).
110 BPM, Lá menor, Am–F–C–G. Bateria e 808 sintetizados aqui; piano elétrico e sino (FluidR3 GM).
Estrutura (1 batida = 0,545 s), amarrada à edição (um item a cada 4 batidas):
  0–4    intro: acordes abafados + chimbal leve; subida curta → DROP em 4 (a mochila cai na mesa)
  4–28   loop: 808 com deslize, bumbo, palma no 2 e 4, chimbal em colcheias com rajadas de 16/32 avos, sino com o tema;
         pratinho em cada troca de item (8, 12, 16, 20, 24)
  27,5–28 pausa de meia batida → 28 "TE ESPERAMOS NO CAMP": prato + 808 cheio + pad
  36–42  saída: bateria sai, acorde e 808 se desfazendo (sem corte seco)
uso: python3 camp/levar/compor_levar.py <saida.wav>
"""
import os
import subprocess
import sys
import tempfile
import numpy as np
import mido
from pedalboard import Pedalboard, Reverb, LowpassFilter, HighpassFilter, Compressor, Limiter, Gain, Distortion

OUT = sys.argv[1]
SR = 48000
BPM = 110.0
P = 60 / BPM
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
TOTAL_B = 42
N = int(TOTAL_B * P * SR)
rng = np.random.default_rng(5)


def s(b):
    return int(b * P * SR)


def render(notas, programa, vol=100, canal=0):
    mid = mido.MidiFile(ticks_per_beat=480)
    tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM)))
    tr.append(mido.Message('program_change', program=programa, channel=canal, time=0))
    tr.append(mido.Message('control_change', control=7, value=vol, channel=canal, time=0))
    ev = []
    for b0, dur, n, v in notas:
        ev.append((int(b0 * 480), 1, n, v)); ev.append((int((b0 + dur) * 480), 0, n, 0))
    ev.sort(key=lambda e: (e[0], e[1]))
    tnow = 0
    for t, on, n, v in ev:
        tr.append(mido.Message('note_on' if on else 'note_off', note=n, velocity=max(1, min(127, v)), channel=canal, time=t - tnow)); tnow = t
    tr.append(mido.MetaMessage('end_of_track', time=480 * 8))
    with tempfile.TemporaryDirectory() as td:
        mp, wp = os.path.join(td, 'a.mid'), os.path.join(td, 'a.raw')
        mid.save(mp)
        subprocess.run(['fluidsynth', '-ni', '-g', '0.7', '-R', '0', '-C', '0', '-r', str(SR), '-T', 'raw', '-O', 's16', '-F', wp, SF2, mp],
                       capture_output=True)
        a = np.fromfile(wp, np.int16).reshape(-1, 2).astype(np.float32) / 32768
    out = np.zeros((N, 2), np.float32)
    out[:min(N, len(a))] = a[:N]
    return out


def fx(x, board):
    return board(x.T.copy(), SR).T


def poe(buf, sig, b, g=1.0, pan=0.0):
    i = s(b)
    if i >= N or i < 0: return
    n = min(len(sig), N - i)
    l, r = np.sqrt(.5 - pan / 2) * 1.414, np.sqrt(.5 + pan / 2) * 1.414
    buf[i:i + n, 0] += sig[:n] * g * l
    buf[i:i + n, 1] += sig[:n] * g * r


def env(b0, b1, fade=.05):
    e = np.zeros(N, np.float32)
    i0, i1, f = s(b0), min(N, s(b1)), max(1, s(fade))
    e[i0:i1] = 1
    e[i0:i0 + f] = np.linspace(0, 1, f)[:max(0, min(f, i1 - i0))]
    return e


# ---------------- sons sintetizados ----------------
def k808(f0, dur_b, glide_to=None):
    n = int(dur_b * P * SR)
    t = np.arange(n) / SR
    f = np.full(n, f0, np.float64)
    if glide_to:
        g0 = int(n * .55)
        f[g0:] = f0 + (glide_to - f0) * np.clip((t[g0:] - t[g0]) / .09, 0, 1)
    f = f * (1 + 1.8 * np.exp(-t * 60))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    x = np.tanh(x * 1.8) * np.minimum(1, np.exp(-(t - dur_b * P * .8) * 12)) * np.minimum(1, t * 400)
    return x.astype(np.float32)


def bumbo():
    t = np.arange(int(.3 * SR)) / SR
    f = 55 * (1 + 3 * np.exp(-t * 45))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) + rng.standard_normal(len(t)) * np.exp(-t * 200) * .3).astype(np.float32)


def palma():
    t = np.arange(int(.35 * SR)) / SR
    x = rng.standard_normal(len(t))
    e = np.zeros(len(t))
    for d in (0, .008, .016, .026):
        e += np.exp(-np.clip(t - d, 0, None) * 60) * (t >= d)
    x = x * e * .5 + x * np.exp(-t * 12) * .25
    return fx(np.stack([x, x], 1).astype(np.float32), Pedalboard([HighpassFilter(800), LowpassFilter(9000)]))[:, 0][:len(t)] if False else x.astype(np.float32)


def chimbal(aberto=False):
    t = np.arange(int((.25 if aberto else .05) * SR)) / SR
    x = rng.standard_normal(len(t)) * np.exp(-t * (14 if aberto else 90))
    x = np.diff(np.concatenate([[0], x]))                      # puxa para o agudo
    return (x * .6).astype(np.float32)


def prato():
    t = np.arange(int(2.0 * SR)) / SR
    x = rng.standard_normal(len(t)) * np.exp(-t * 2.2)
    return np.diff(np.concatenate([[0], x])).astype(np.float32) * .5


def subida(b0, b1):
    n = s(b1) - s(b0)
    x = rng.standard_normal(n).astype(np.float32)
    x = fx(np.stack([x, x], 1), Pedalboard([HighpassFilter(3000)]))[:, 0]
    o = np.zeros((N, 2), np.float32)
    poe(o, x * np.linspace(0, 1, n) ** 3 * .35, b0)
    return o


# ---------------- harmonia ----------------
ACO = [('Am', 45, [57, 60, 64]), ('F', 41, [57, 60, 65]), ('C', 48, [55, 60, 64]), ('G', 43, [55, 59, 62])]


def acorde(b):
    return ACO[int(b // 4) % 4]


def ep():
    n = []
    for bar in range(0, 40, 4):
        nome, r, vz = acorde(bar)
        if bar >= 36:
            for m in vz: n.append((bar, 6, m, 70))
            continue
        for off, d in ((0, 1.5), (1.5, 1), (2.5, 1.5)):          # sincopado
            if 27.5 <= bar + off < 28: continue
            for m in vz: n.append((bar + off, d * .9, m, 60 if bar < 4 else 70))
    return render(n, 4, 105)


TEMA = [(0, .5, 76), (.5, .5, 72), (1, .5, 69), (1.75, .75, 72), (2.5, .5, 71), (3, 1, 69)]


def sino():
    n = []
    for bar in range(4, 36, 4):
        if 27.5 <= bar < 28: continue
        sh = {'Am': 0, 'F': -4, 'C': 3, 'G': -2}[acorde(bar)[0]]
        for b, d, m in TEMA:
            n.append((bar + b, d, m + sh, 78))
    return render(n, 9, 95)


def pad():
    n = []
    for bar in range(28, 40, 4):
        for m in acorde(bar)[2]: n.append((bar, 4 if bar < 36 else 6, m + 12, 60))
    return render(n, 89, 90)


if __name__ == '__main__':
    bat = np.zeros((N, 2), np.float32)
    b808 = np.zeros((N, 2), np.float32)
    BD, CL = bumbo(), palma()
    for bar in range(4, 36, 4):
        nome, r, _ = acorde(bar)
        f0 = 440 * 2 ** ((r - 12 - 69) / 12)                       # 808 uma oitava abaixo da raiz
        for b, d, gl in ((0, 1.0, None), (1.5, .7, None), (2.5, 1.1, f0 * 1.335 if bar % 8 == 4 else None)):
            if 27.5 <= bar + b < 28: continue
            poe(b808, k808(f0, d, gl), bar + b, .42)
        for b in (0, 1.5, 2.5):
            if not 27.5 <= bar + b < 28: poe(bat, BD, bar + b, .7)
        for b in (1, 3):
            if not 27.5 <= bar + b < 28: poe(bat, CL, bar + b, .55)
        for i in range(8):                                          # chimbal em colcheias + rajadas no fim do compasso
            t = bar + i * .5
            if 27.5 <= t < 28: continue
            if i == 7 and (bar // 4) % 2 == 1:
                for j in range(6): poe(bat, chimbal(), t + j / 12, .32 + j * .02, .3)
            elif i == 6 and (bar // 4) % 2 == 0:
                for j in range(4): poe(bat, chimbal(), t + j * .125, .25, .3)
            else:
                poe(bat, chimbal(i % 2 == 1 and i == 3), t, .42 if i % 2 == 0 else .32, .3)
    for b in (0, 1, 2, 3, 3.5): poe(bat, chimbal(), b, .15, .3)      # intro
    for c in (4, 8, 12, 16, 20, 24, 28):                             # prato em cada troca de item
        poe(bat, prato(), c, .35 if c in (4, 28) else .18, -.3)
    f0 = 440 * 2 ** ((33 - 69) / 12)
    poe(b808, k808(f0, 3), 36, .35)                                   # saída
    poe(bat, BD, 36, .6); poe(bat, prato(), 36, .3)
    mus = fx(ep(), Pedalboard([Reverb(room_size=.5, wet_level=.2, dry_level=.9)])) * .55 \
        + fx(sino(), Pedalboard([Reverb(room_size=.7, wet_level=.35, dry_level=.8)])) * .45 \
        + fx(pad(), Pedalboard([Reverb(room_size=.8, wet_level=.4, dry_level=.7)])) * .3
    intro = env(0, 4, .02)                                           # intro abafada (filtro) → abre no drop
    mus = mus * (1 - intro * .6)[:, None] + fx(mus, Pedalboard([LowpassFilter(700)])) * (intro * .6)[:, None]
    b808 = fx(b808, Pedalboard([Distortion(drive_db=6), LowpassFilter(900)]))
    # sidechain do bumbo no resto
    sc = np.ones(N, np.float32)
    for bar in range(4, 36, 4):
        for b in (0, 1.5, 2.5):
            i = s(bar + b); n = min(int(.18 * SR), N - i)
            if n > 0: sc[i:i + n] = np.minimum(sc[i:i + n], .55 + .45 * np.linspace(0, 1, n))
    mix = mus * sc[:, None] + b808 + fx(bat, Pedalboard([HighpassFilter(30)])) + subida(2, 4) + subida(26, 27.5)
    mix *= (1 - .9 * env(27.5, 28, .02))[:, None]
    f = int(1.6 * SR)
    mix[-f:] *= (np.linspace(1, 0, f) ** 1.5)[:, None]
    mix = fx(mix, Pedalboard([Compressor(threshold_db=-14, ratio=3, attack_ms=8, release_ms=100), Gain(4), Limiter(-1.5)]))
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    pk = maximum_filter1d(np.abs(mix).max(1), int(.004 * SR))
    g = np.minimum(1, .88 / np.maximum(pk, 1e-9))
    g = uniform_filter1d(1 - maximum_filter1d(1 - g, int(.006 * SR)), int(.004 * SR))
    mix = (mix * g[:, None]).astype(np.float32)
    import soundfile as sf
    sf.write(OUT, mix, SR, subtype='PCM_16')
    for nome, a, b in [('intro', 0, 4), ('loop', 4, 27.5), ('pausa', 27.55, 27.95), ('fim', 28, 36), ('saida', 36, 40)]:
        seg = mix[s(a):s(b)]
        print(f'{nome:6s} {20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9):6.1f} dB')
    print('dur', N / SR, 'pico', np.abs(mix).max())
