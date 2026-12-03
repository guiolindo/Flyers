"""Trilha ORIGINAL do Faltam 1 — "Véspera" v2 (com empolgação).
Guilherme (03/12), sobre a v1 (74 BPM, balada): "não deu empolgação o vídeo como no 2".
Mesmo TEMA da Véspera (melodia em Sol maior, Em–C–G–D, batimento de coração), agora com pulso de banda de louvor:
132 BPM, bumbo em todos os tempos, piano e violão em colcheias, subida com caixa acelerando e um vácuo antes do refrão.
Estrutura (1 batida = 0,4545 s):
  0–8    gancho: pancada + acorde (cordas/coral) no quadro 0; tema ao piano; batimento (tum-tum) por batida
  8–24   verso: bumbo 4/4, chimbal em colcheias, baixo e violão em colcheias; caixa entra em 16
  24–31  subida: caixa 8 → 16 → 32 avos, tímpano, ruído subindo, a melodia sobe a escala; 31–32 silêncio
  32–48  refrão: C | D | Em | D — banda cheia, coral com a melodia, cordas, prato a cada compasso
  48–57  acorde final de Sol, prato, cauda de reverb (sem corte seco)
uso: python3 camp/contagem/musica/compor_vespera2.py <saida.wav>
"""
import os
import subprocess
import sys
import tempfile
import numpy as np
import mido
from pedalboard import Pedalboard, Reverb, LowpassFilter, HighpassFilter, Compressor, Limiter, Gain

OUT = sys.argv[1]
SR = 48000
BPM = 132.0
P = 60 / BPM
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
TOTAL_B = 57
N = int(TOTAL_B * P * SR)
rng = np.random.default_rng(21)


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


def poe(buf, sig, b, ganho=1.0):
    i = s(b)
    if i >= N: return
    n = min(len(sig), N - i)
    buf[i:i + n] += (sig[:n] * ganho)[:, None]


def env(b0, b1, fade=.1):
    e = np.zeros(N, np.float32)
    i0, i1, f = s(b0), min(N, s(b1)), max(1, s(fade))
    e[i0:i1] = 1
    e[i0:i0 + f] = np.linspace(0, 1, f)[:max(0, min(f, i1 - i0))]
    return e


# ---------------- harmonia e melodia ----------------
HARM = [(0, 4, 'Em'), (4, 4, 'C'),
        (8, 4, 'Em'), (12, 4, 'C'), (16, 4, 'G'), (20, 4, 'D'),
        (24, 4, 'G'), (28, 3, 'D'),
        (32, 4, 'C'), (36, 4, 'D'), (40, 4, 'Em'), (44, 4, 'D'),
        (48, 9, 'G')]
VOZ = {'Em': [52, 55, 59], 'C': [48, 52, 55], 'G': [50, 55, 59], 'D': [50, 54, 57]}
RAIZ = {'Em': 40, 'C': 36, 'G': 43, 'D': 38}
TEMA = [(0, 1, 71), (1, .5, 74), (1.5, 1.5, 76), (3, 1, 74), (4, 1, 76), (5, .5, 74), (5.5, .5, 72), (6, 2, 67)]
MEL = list(TEMA) + [(b + 8, d, n) for b, d, n in TEMA] + \
      [(16, 1, 71), (17, .5, 74), (17.5, 1.5, 79), (19, 1, 78), (20, 1, 76), (21, 1, 74), (22, 2, 69)]
esc = [67, 69, 71, 72, 74, 76, 78, 79, 81, 83, 84, 86, 88, 90]
MEL += [(24 + i * .5, .5, esc[i]) for i in range(14)]                         # a melodia sobe a escala na subida
MEL += [(32, 2, 79), (34, 1, 76), (35, 1, 74), (36, 1, 78), (37, 1, 81), (38, 1, 78), (39, 1, 74),
        (40, 1.5, 79), (41.5, .5, 83), (42, 1, 81), (43, 1, 79), (44, 2, 78), (46, 2, 81), (48, 8, 79)]


def colcheias(b0, d, notas, vel, passo=.5):
    out, t = [], b0
    while t < b0 + d - 1e-6:
        if not (31 <= t < 32):
            out.append((t, passo * .9, notas, vel))
        t += passo
    return out


def piano():
    n = []
    for b, d, m in MEL:
        v = 92 if b < 32 else 110
        n.append((b, d, m, v))
        if b >= 32: n.append((b, d, m - 12, 96))
    for b0, d, c in HARM:
        vz = VOZ[c]
        if b0 >= 48:
            for m in vz + [RAIZ[c] + 12]: n.append((b0, 8, m, 100))
            continue
        for t, _, _, v in colcheias(b0, d, None, 0):
            acento = 1.0 if (t - b0) % 1 == 0 else .75
            vel = int((62 if b0 < 8 else 78 if b0 < 32 else 92) * acento)
            for m in vz: n.append((t, .4, m, vel))
    n.append((0, 3, 28, 110)); n.append((0, 3, 40, 100))
    return render(n, 0, 112)


def violao():
    n = []
    for b0, d, c in HARM:
        if b0 < 8 or b0 >= 48: continue
        vz = [RAIZ[c] + 12] + [m + 12 for m in VOZ[c]]
        for i, (t, _, _, _) in enumerate(colcheias(b0, d, None, 0)):
            for j, m in enumerate(vz if i % 2 == 0 else vz[::-1]):            # batida pra baixo / pra cima
                n.append((t + j * .02, .4, m, 70 if b0 < 32 else 84))
    return render(n, 25, 100)


def baixo():
    n = []
    for b0, d, c in HARM:
        r = RAIZ[c]
        if b0 < 8:
            n.append((b0, d, r, 90)); continue
        if b0 >= 48:
            n.append((b0, 8, r, 110)); continue
        for t, _, _, _ in colcheias(b0, d, None, 0):
            n.append((t, .45, r if (t * 2) % 2 == 0 else r + 12 * ((t * 2) % 4 == 3), 95 if b0 >= 32 else 85))
    return render(n, 33, 110)


def cordas():
    n = []
    for b0, d, c in HARM:
        if b0 >= 8 and b0 < 16: continue
        v = 80 if b0 < 8 else 70 if b0 < 24 else 95 if b0 < 32 else 110
        dd = min(d, 31 - b0) if b0 < 31 else d
        for m in VOZ[c]: n.append((b0, dd, m + 12, v))
        if b0 >= 24: n.append((b0, dd, VOZ[c][2] + 24, v - 10))
    return render(n, 48, 110)


def coral():
    n = [(0, 3, m + 12, 96) for m in VOZ['Em']]                              # o acorde do quadro 0
    for b0, d, c in HARM:
        if b0 < 32: continue
        for m in VOZ[c]: n.append((b0, d if b0 < 48 else 8, m + 12, 88))
    for b, d, m in MEL:
        if b >= 32: n.append((b, d, m, 78))
    return render(n, 52, 105)


def bateria():
    n = []
    for k in range(8, 31):
        n.append((k, .2, 36, 112 if k >= 24 else 100))                       # bumbo em todo tempo (o coração da banda)
        n.append((k, .2, 42, 60)); n.append((k + .5, .2, 42, 48))
        if k >= 16 and k < 24 and k % 2 == 1: n.append((k, .2, 38, 96))
    # subida: caixa acelerando
    for k in np.arange(24, 28, .5): n.append((k, .1, 38, int(70 + (k - 24) * 6)))
    for k in np.arange(28, 30, .25): n.append((k, .1, 38, int(90 + (k - 28) * 8)))
    for k in np.arange(30, 31, .125): n.append((k, .08, 38, int(105 + (k - 30) * 20)))
    for k in range(32, 48):
        n.append((k, .2, 36, 118))
        if k % 2 == 1: n.append((k, .2, 38, 112))
        n.append((k, .2, 46 if k % 2 else 42, 70)); n.append((k + .5, .2, 42, 60))
        if k % 4 == 0: n.append((k, 2, 49, 112))
    for t, nt in [(46, 50), (46.5, 48), (47, 45), (47.5, 41), (47.75, 41)]:
        n.append((t, .25, nt, 110))
    n += [(48, 6, 49, 125), (48, 6, 57, 110), (48, .3, 36, 127)]
    return render(n, 0, 115, 9)


def timpano():
    n = []
    t = 24.0
    while t < 31:
        n.append((t, .15, 43, int(40 + 70 * (t - 24) / 7))); t += .25
    n += [(32, 2, 40, 127), (40, 2, 40, 120), (48, 4, 43, 127), (0, 2, 40, 110)]
    return render(n, 47, 115)


def tum(f0=58, dur=.25, a=1.0):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1 + 1.2 * np.exp(-t * 40))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 16) * a).astype(np.float32)


def batimento():
    o = np.zeros((N, 2), np.float32)
    for b in range(1, 8):                                                   # gancho: tum-tum por batida
        poe(o, tum(a=.9), b); poe(o, tum(52, .2, .55), b + .3)
    return o


def impacto():
    t = np.arange(int(2.5 * SR)) / SR
    f = 42 * (1 + 2.0 * np.exp(-t * 18))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) + rng.standard_normal(len(t)) * np.exp(-t * 30) * .15
    return x.astype(np.float32)


def riser(b0, b1):
    n = s(b1) - s(b0)
    x = rng.standard_normal(n).astype(np.float32)
    x = fx(np.stack([x, x], 1), Pedalboard([HighpassFilter(2500), Reverb(room_size=.8, wet_level=.5, dry_level=.5)]))[:, 0]
    o = np.zeros((N, 2), np.float32)
    poe(o, x * np.linspace(0, 1, n) ** 2.5 * .4, b0)
    return o


if __name__ == '__main__':
    rev = Pedalboard([Reverb(room_size=.7, damping=.5, wet_level=.25, dry_level=.85, width=1.0)])
    rev_l = Pedalboard([Reverb(room_size=.9, damping=.35, wet_level=.4, dry_level=.75, width=1.0)])
    pno, vio, bx, cor, crl = piano(), violao(), baixo(), cordas(), coral()
    bat, tim, hb = bateria(), timpano(), batimento()
    mus = (fx(pno, rev) * .8 + fx(vio, Pedalboard([HighpassFilter(180), Reverb(room_size=.5, wet_level=.2, dry_level=.9)])) * .55
           + fx(bx, Pedalboard([LowpassFilter(1200)])) * .6 + fx(cor, rev_l) * .55 + fx(crl, rev_l) * .5)
    # filtro abrindo na subida (24–31): a banda "sobe" junto
    sub = env(24, 31, .05)
    abaf = fx(mus, Pedalboard([LowpassFilter(900)]))
    pr = np.clip((np.arange(N) / SR / P - 24) / 7, 0, 1)
    mus = mus * (1 - sub * (1 - pr) * .7)[:, None] + abaf * (sub * (1 - pr) * .7)[:, None]
    mix = mus + fx(bat, Pedalboard([Reverb(room_size=.5, wet_level=.18, dry_level=.9)])) * .85 + fx(tim, rev) * .7 \
        + fx(hb, Pedalboard([LowpassFilter(400)])) * .9
    imp = np.zeros((N, 2), np.float32)
    for b, g in ((0, .7), (32, .9), (48, .7)): poe(imp, impacto(), b, g)
    mix += imp + riser(26, 31)
    mix *= (1 - .93 * env(31, 32, .03) + .15 * env(32, 48, .02) - env(24, 31, .05) * (.4 - .25 * pr))[:, None]   # vácuo, e o refrão um pouco acima
    f = int(2.2 * SR)
    mix[-f:] *= (np.linspace(1, 0, f) ** 1.5)[:, None]
    mix = fx(mix, Pedalboard([Compressor(threshold_db=-16, ratio=2.5, attack_ms=12, release_ms=120), Gain(3.5), Limiter(-1.5)]))
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    pk = maximum_filter1d(np.abs(mix).max(1), int(.004 * SR))
    g = np.minimum(1, .88 / np.maximum(pk, 1e-9))
    g = uniform_filter1d(1 - maximum_filter1d(1 - g, int(.006 * SR)), int(.004 * SR))
    mix = (mix * g[:, None]).astype(np.float32)
    import soundfile as sf
    sf.write(OUT, mix, SR, subtype='PCM_16')
    from scipy.signal import butter, sosfilt
    h = sosfilt(butter(2, 300, 'hp', fs=SR, output='sos'), mix.mean(1))
    for nome, a, b in [('gancho', 0, 8), ('verso', 8, 24), ('subida', 24, 31), ('vacuo', 31.05, 31.95),
                       ('refrao', 32, 48), ('final', 48, 52)]:
        print(f'{nome:7s} {20 * np.log10(np.sqrt((h[s(a):s(b)] ** 2).mean()) + 1e-9):6.1f} dB(>300Hz)')
    print('dur', N / SR, 'pico', np.abs(mix).max())
