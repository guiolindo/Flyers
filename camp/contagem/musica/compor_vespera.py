"""Trilha ORIGINAL do Faltam 1 — "Véspera" (tema próprio, diferente da trilha da série).
Pedido do Guilherme (03/12): "mesmas frases, transições quase iguais? Vai fazer música própria?"
Por isso aqui tudo muda: andamento, tom, instrumentos e a ideia.
  - 74 BPM (balada de louvor), Sol maior, ciclo Em–C–G–D. A série é 153 BPM em Ré/Si menor, com tímpanos e coral desde cedo.
  - Ideia: VÉSPERA = o coração acelerando. Um batimento grave (tum-tum) em 74 BPM, a frequência de um coração calmo,
    que acelera na subida (colcheias → semicolcheias) até parar num respiro de meia batida, e o refrão abre.
  - Piano sozinho com a melodia no início (gancho: pancada grave no quadro 0), violão dedilhado, cello, pad;
    refrão com bateria de banda de igreja, cordas e coral; final no acorde de Sol segurado, se desfazendo no reverb.
Estrutura (1 batida = 0,811 s):
  0–8    piano + melodia; grave no quadro 0; violão entra em 4
  8–16   verso: batimento por batida, pad, cello
  16–19,5 subida: batimento acelera, tímpano em rolo, prato invertido; 19,5–20 silêncio
  20–28  refrão: C | Em D | (G) — bateria, cordas, coral, piano em oitavas
  28–33  acorde final de Sol, prato, cauda de reverb (sem corte seco)
uso: python3 camp/contagem/musica/compor_vespera.py <saida.wav>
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
BPM = 74.0
P = 60 / BPM
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
TOTAL_B = 33
N = int(TOTAL_B * P * SR)
rng = np.random.default_rng(11)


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
        tr.append(mido.Message('note_on' if on else 'note_off', note=n, velocity=v, channel=canal, time=t - tnow)); tnow = t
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


def poe(buf, sig, b, ganho=1.0, pan=0.0):
    i = s(b)
    if i >= N: return
    n = min(len(sig), N - i)
    l, r = np.sqrt(.5 - pan / 2), np.sqrt(.5 + pan / 2)
    buf[i:i + n, 0] += sig[:n] * ganho * l * 1.414
    buf[i:i + n, 1] += sig[:n] * ganho * r * 1.414


# ---------------- harmonia ----------------
# cada item: (batida inicial, duração, nome)
HARM = [(0, 4, 'Em'), (4, 4, 'C'), (8, 4, 'G'), (12, 4, 'D'), (16, 4, 'Em'),
        (20, 4, 'C'), (24, 2, 'Em'), (26, 2, 'D'), (28, 5, 'G')]
VOZ = {'Em': [52, 55, 59], 'C': [48, 52, 55], 'G': [50, 55, 59], 'D': [50, 54, 57]}
RAIZ = {'Em': 40, 'C': 36, 'G': 43, 'D': 38}

# melodia (batida, duração, nota)
MEL = [(0, 1, 71), (1, .5, 74), (1.5, 1.5, 76), (3, 1, 74),
       (4, 1, 76), (5, .5, 74), (5.5, .5, 72), (6, 2, 67),
       (8, 1, 71), (9, .5, 74), (9.5, 1.5, 79), (11, 1, 78),
       (12, 1, 76), (13, 1, 74), (14, 2, 69),
       (16, .5, 71), (16.5, .5, 74), (17, .5, 76), (17.5, .5, 79), (18, 1.5, 81),
       (20, 2, 79), (22, 1, 76), (23, 1, 74),
       (24, 1, 76), (25, 1, 79), (26, 1, 78), (27, 1, 81),
       (28, 5, 79)]


def piano():
    n = []
    for b, d, m in MEL:
        v = 74 if b < 20 else 100
        n.append((b, d, m, v))
        if b >= 20: n.append((b, d, m - 12, 88))           # refrão em oitavas
    for b0, d, c in HARM:
        vz = VOZ[c]
        if b0 < 20:                                          # colcheias suaves na mão esquerda
            pat = [vz[0], vz[1], vz[2], vz[1]]
            k = 0
            t = b0
            while t < b0 + d - 1e-6:
                if not (19.5 <= t < 20):
                    n.append((t, .5, pat[k % 4], 46 + (8 if t >= 16 else 0)))
                t += .5; k += 1
        else:
            for m in vz: n.append((b0, d, m, 78))
            n.append((b0, d, RAIZ[c] + 12, 80))
    n.append((0, 4, 28, 100))                               # Mi grave no quadro 0
    return render(n, 0, 110)


def violao():
    n = []
    for b0, d, c in HARM:
        if b0 < 4 or 19.5 <= b0 < 20: continue
        vz = [RAIZ[c] + 12] + [m + 12 for m in VOZ[c]]
        pat = [0, 2, 1, 3, 2, 1]
        t, k = b0, 0
        while t < b0 + d - 1e-6:
            if t >= 28 and k > 0: break
            if not (19.5 <= t < 20):
                n.append((t, 1.2, vz[pat[k % 6]], 62 if t < 20 else 72))
            t += 1 / 3 if t < 20 else .5; k += 1                # tercinas no verso (balada), colcheias no refrão
    return render(n, 25, 95)


def cello():
    n = [(b0, d - .05, RAIZ[c], 70 if b0 < 20 else 95) for b0, d, c in HARM if b0 >= 8 and b0 != 16]
    n.append((16, 3.5, 40, 80))
    return render(n, 42, 100)


def pad():
    n = []
    for b0, d, c in HARM:
        if b0 < 8: continue
        dd = min(d, 19.5 - b0) if b0 < 19.5 else d
        for m in VOZ[c]: n.append((b0, dd, m + 12, 50 if b0 < 20 else 64))
    return render(n, 89, 90)


def cordas():
    n = []
    for b0, d, c in HARM:
        if b0 < 12: continue
        dd = min(d, 19.5 - b0) if b0 < 19.5 else d
        v = 55 if b0 < 16 else (66 if b0 < 20 else 104)
        for m in VOZ[c]: n.append((b0, dd, m + 12, v))
        if b0 >= 20: n.append((b0, d, VOZ[c][2] + 24, 85))
    return render(n, 48, 105)


def coral():
    n = []
    for b0, d, c in HARM:
        if b0 < 20: continue
        for m in VOZ[c]: n.append((b0, d, m + 12, 82))
    for b, d, m in MEL:
        if b >= 20: n.append((b, d, m, 70))
    return render(n, 52, 100)


def bateria():
    n = []
    for k in range(20, 28):                      # banda: bumbo 1 e 3, caixa (aro) 2 e 4, ride em colcheias
        if k % 2 == 0: n.append((k, .3, 36, 100))
        else: n.append((k, .3, 38, 82))
        n.append((k, .3, 51, 55)); n.append((k + .5, .3, 51, 42))
        if k % 4 == 3: n.append((k + .5, .3, 36, 70))
    for t, nt in [(27, 45), (27.25, 45), (27.5, 43), (27.75, 41)]:   # virada nos tons até o acorde final
        n.append((t, .25, nt, 92))
    n += [(20, 2, 49, 110), (28, 4, 49, 115), (28, .5, 36, 120)]
    return render(n, 0, 110, 9)


def timpano():
    n = []
    t = 16.0
    while t < 19.5:                              # rolo crescendo
        v = int(30 + 55 * (t - 16) / 3.5)
        n.append((t, .2, 40, v)); t += .125
    n += [(20, 3, 40, 120), (28, 4, 43, 120)]
    return render(n, 47, 110)


def batimento():
    """tum-tum de coração: senoide grave com queda de afinação. Batida por batida no verso; acelera na subida."""
    def tum(f0=58, dur=.28, a=1.0):
        t = np.arange(int(dur * SR)) / SR
        f = f0 * (1 + 1.2 * np.exp(-t * 40))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * a
        return x.astype(np.float32)
    o = np.zeros((N, 2), np.float32)
    tempos = [(b, 1.0) for b in np.arange(8, 16, 1.0)]
    tempos += [(b, 1.0) for b in np.arange(16, 18, .5)] + [(b, 1.0) for b in np.arange(18, 19.5, .25)]
    for b, a in tempos:
        g = .55 + .45 * min(1, (b - 8) / 11.5)
        poe(o, tum(a=g), b)
        if b < 18: poe(o, tum(52, .22, g * .6), b + (.32 if b < 16 else .22))   # "dub" (some nas semicolcheias)
    return o


def impacto_grave():
    t = np.arange(int(2.5 * SR)) / SR
    f = 42 * (1 + 2.0 * np.exp(-t * 18))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    x += rng.standard_normal(len(t)) * np.exp(-t * 30) * .15
    return x.astype(np.float32)


def prato_invertido(b_fim, dur_b):
    n = int(dur_b * P * SR)
    x = rng.standard_normal(n).astype(np.float32)
    x = fx(np.stack([x, x], 1), Pedalboard([HighpassFilter(4000), Reverb(room_size=.9, wet_level=.6, dry_level=.4)]))[:, 0]
    env = np.linspace(0, 1, n) ** 3
    o = np.zeros((N, 2), np.float32)
    poe(o, x * env * .35, b_fim - dur_b, pan=0)
    return o


def env_secao(b0, b1, fade=.1):
    e = np.zeros(N, np.float32)
    i0, i1, f = s(b0), min(N, s(b1)), max(1, s(fade))
    e[i0:i1] = 1
    e[i0:i0 + f] = np.linspace(0, 1, f)[:max(0, min(f, i1 - i0))]
    return e


if __name__ == '__main__':
    rev_m = Pedalboard([Reverb(room_size=.75, damping=.5, wet_level=.3, dry_level=.8, width=1.0)])
    rev_l = Pedalboard([Reverb(room_size=.92, damping=.35, wet_level=.45, dry_level=.7, width=1.0)])
    pno, vio, cel, pd, cor, crl = piano(), violao(), cello(), pad(), cordas(), coral()
    bat, tim, hb = bateria(), timpano(), batimento()
    mix = (fx(pno, rev_m) * .9 + fx(vio, Pedalboard([HighpassFilter(150), Reverb(room_size=.6, wet_level=.25, dry_level=.85)])) * .7
           + fx(cel, rev_m) * .6 + fx(pd, rev_l) * .35 + fx(cor, rev_l) * .6 + fx(crl, rev_l) * .45
           + fx(bat, Pedalboard([Reverb(room_size=.55, wet_level=.2, dry_level=.9)])) * .8 + fx(tim, rev_m) * .7
           + fx(hb, Pedalboard([LowpassFilter(400)])) * .9)
    imp = np.zeros((N, 2), np.float32)
    poe(imp, impacto_grave(), 0, .6); poe(imp, impacto_grave(), 20, .8); poe(imp, impacto_grave(), 28, .6)
    mix += imp + prato_invertido(19.5, 3.0)
    # respiro: 19,5–20 silêncio de verdade (corta só as caudas, deixando um fio de reverb)
    gap = 1 - .92 * env_secao(19.5, 20, .04) - .4 * env_secao(16, 19.5, 1.5) + .15 * env_secao(20, 28, .02)
    mix *= gap[:, None]
    # fim: fade dos últimos 2 s
    f = s(2 / P)
    mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    mix = fx(mix, Pedalboard([Compressor(threshold_db=-16, ratio=2.5, attack_ms=15, release_ms=120), Gain(3.5), Limiter(-1.5)]))
    # teto com antecipação (o Limiter deixa passar o ataque do impacto): ganho = mín. numa janela de 4 ms, suavizado
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    pk = maximum_filter1d(np.abs(mix).max(1), int(.004 * SR))
    g = np.minimum(1, .88 / np.maximum(pk, 1e-9))
    g = uniform_filter1d(1 - maximum_filter1d(1 - g, int(.006 * SR)), int(.004 * SR))
    mix = (mix * g[:, None]).astype(np.float32)
    import soundfile as sf
    sf.write(OUT, mix, SR, subtype='PCM_16')
    for nome, a, b in [('intro', 0, 8), ('verso', 8, 16), ('subida', 16, 19.5), ('respiro', 19.55, 19.95),
                       ('refrao', 20, 28), ('final', 28, 31), ('cauda', 31.5, 33)]:
        seg = mix[s(a):s(b)]
        print(f'{nome:8s} {20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9):6.1f} dB')
    print('dur', N / SR)
