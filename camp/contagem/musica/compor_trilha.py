"""Trilha ORIGINAL da contagem do Expansão Camp (tema próprio, sem música de terceiros).
v2 (Guilherme: "ficou um estilo bem fora da igreja"): estilo LOUVOR congregacional com orquestra — bateria acústica,
tímpanos, contrabaixo, cordas, coral e trompas; sem 808, palmas ou chimbal de trap.
153 BPM (meio tempo), Ré maior, ciclo Bm–G–D–A (1 compasso cada). Estrutura amarrada à edição (batidas do vídeo):
  0–8   REBOBINAR: o tema ao piano tocado AO CONTRÁRIO, abafado, com chiado de fita e oscilação
  8–24  verso: piano em arpejo + pad; grave só na cabeça do compasso; chimbal entra em 16
  24–32 subida: cordas, bumbo crescendo, caixa acelerando (8 → 16 → 32 avos), ruído subindo, filtro abrindo; 31–32 vácuo
  32–48 DROP: coral + cordas + piano forte + 808 + bateria em meio tempo, com sidechain
  48–   FIM: acorde final (Ré) com impacto, se desfazendo no reverb (sem corte seco); +3 s um Ré agudo no piano + grave
Timbres: FluidR3 GM (fluidsynth) para piano/cordas/coral/pad/baixo; bateria, 808, riser e impactos sintetizados aqui.
uso: python3 camp/contagem/musica/compor_trilha.py <saida.wav> [variacao]   (variacao muda o motivo por dia: 4,3,2,1,0)
"""
import os
import subprocess
import sys
import tempfile
import numpy as np
import mido
from pedalboard import Pedalboard, Reverb, LowpassFilter, HighpassFilter, Compressor, Limiter, Chorus, Gain
from scipy.signal import lfilter

OUT = sys.argv[1]
VAR = int(sys.argv[2]) if len(sys.argv) > 2 else 3
INTRO = sys.argv[3] if len(sys.argv) > 3 else 'rebobina'     # 'rebobina' (Faltam 3) | 'limpa' (Faltam 2 em diante)
SR = 48000
BPM = 153.0
P = 60 / BPM
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
TOTAL_B = 66                                   # batidas totais (~25,9 s)
N = int(TOTAL_B * P * SR)
rng = np.random.default_rng(7 + VAR)

# acordes (1 compasso = 4 batidas): Bm G D A
ACORDES = [('Bm', [47, 50, 54]), ('G', [43, 47, 50]), ('D', [50, 54, 57]), ('A', [45, 49, 52])]
RAIZ = {'Bm': 35, 'G': 31, 'D': 38, 'A': 33}
# motivo do piano (8 colcheias por compasso), varia levemente por dia
MOTIVOS = {
    3: [0, 1, 2, 1, 3, 2, 1, 2], 2: [0, 2, 1, 2, 3, 1, 2, 1], 1: [2, 1, 0, 1, 3, 1, 0, 1],
    4: [0, 1, 2, 3, 2, 1, 2, 1], 0: [0, 1, 2, 1, 3, 2, 3, 2]}
MOT = MOTIVOS.get(VAR, MOTIVOS[3])


def acorde_em(b):
    return ACORDES[int(b // 4) % 4]


# ---------------- MIDI → fluidsynth, um instrumento por vez ----------------
def render(notas, programa, vol=100, canal=0):
    """notas: [(batida_inicio, duração_em_batidas, nota, velocidade)] → estéreo float32 (N, 2)."""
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


def env_secao(b0, b1, fade=0.0):
    e = np.zeros(N, np.float32)
    i0, i1 = int(b0 * P * SR), min(N, int(b1 * P * SR))
    e[i0:i1] = 1
    if fade:
        f = int(fade * SR); e[max(i1 - f, i0):i1] *= np.linspace(1, 0, min(f, i1 - i0))
    return e[:, None]


# ---------------- partes ----------------
def piano_partes():
    notas_verso, notas_drop = [], []
    for c in range(16):                                   # compassos 0..15 (batidas 0..64)
        nome, ac = ACORDES[c % 4]
        tons = [ac[0] + 12, ac[1] + 12, ac[2] + 12, ac[0] + 24]
        for i, idx in enumerate(MOT):
            b = c * 4 + i * .5
            n = tons[idx]
            if 8 <= b < 32:
                notas_verso.append((b, .9, n, 62 + (8 if i == 0 else 0)))
            if 32 <= b < 48:
                notas_drop.append((b, .9, n + 12, 92 if i == 0 else 78))
                if i == 0:
                    notas_drop.append((b, 3.8, ac[0], 80))       # mão esquerda
    # intro: o mesmo tema de 0 a 8, para tocar AO CONTRÁRIO
    intro = []
    for c in range(2):
        nome, ac = ACORDES[c % 4]
        tons = [ac[0] + 12, ac[1] + 12, ac[2] + 12, ac[0] + 24]
        for i, idx in enumerate(MOT):
            intro.append((c * 4 + i * .5, 1.2, tons[idx], 75))
    final = [(48, 14, 62 + 12, 90), (48, 14, 66 + 12, 80), (48, 14, 69 + 12, 80), (48, 14, 50, 85), (48, 14, 38, 80),
             (55.6, 8, 86, 70)]                             # +3 s: Ré agudo
    return intro, notas_verso, notas_drop, final


def pad_notas(b0, b1, oit=0, vel=70):
    out = []
    for c in range(int(b0 // 4), int(b1 // 4)):
        nome, ac = ACORDES[c % 4]
        for n in ac:
            out.append((c * 4, 4, n + 12 * oit, vel))
    return out


def baixo_notas(b0, b1):
    return [(c * 4, 3.9, RAIZ[ACORDES[c % 4][0]] + 12, 90) for c in range(int(b0 // 4), int(b1 // 4))]


# ---------------- bateria e efeitos sintetizados ----------------
def bumbo(k=1.0):
    n = int(.5 * SR); t = np.arange(n) / SR
    f = 46 + 110 * np.exp(-t * 28)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
    x += rng.normal(0, 1, n) * np.exp(-t * 300) * .25
    return np.tanh(x * 2.2) * .9 * k


def palmas(k=1.0):
    n = int(.35 * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for d in (0, .011, .022):
        i = int(d * SR); x[i:] += rng.normal(0, 1, n - i) * np.exp(-(t[:n - i]) * 38)
    x = lfilter([1, -1], [1, -.95], x)                    # tira grave
    return x / (np.abs(x).max() + 1e-9) * .55 * k


def chimbal(k=1.0, aberto=False):
    n = int((.25 if aberto else .05) * SR); t = np.arange(n) / SR
    x = rng.normal(0, 1, n)
    x = lfilter([1, -1], [1, -.6], x)
    x = lfilter([1, -1], [1, -.6], x)
    return x * np.exp(-t * (12 if aberto else 80)) * .22 * k


def prato(dur=2.5, rev=False):
    n = int(dur * SR); t = np.arange(n) / SR
    x = lfilter([1, -1], [1, -.3], rng.normal(0, 1, n)) * np.exp(-t * 1.6) * .35
    x = lfilter([1, -1], [1, -.85], x)                    # prato mais brilhante e curto, menos chiado no meio
    return x[::-1] if rev else x


def sub808(nota, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 440 * 2 ** ((nota - 69) / 12)
    x = np.sin(2 * np.pi * f * t) * np.minimum(1, t / .005) * np.exp(-t * 1.3)
    return np.tanh(x * 1.8) * .55


def riser(dur):
    n = int(dur * SR); t = np.linspace(0, 1, n)
    x = rng.normal(0, 1, n)
    out = np.zeros(n); y = 0.0
    a = .02 + .9 * t ** 2                                  # filtro abrindo
    for i in range(0, n, 256):
        seg = x[i:i + 256]; ai = a[i]
        o = lfilter([ai], [1, -(1 - ai)], seg); out[i:i + 256] = o
    tom = np.sin(2 * np.pi * np.cumsum(300 + 1500 * t ** 2.2) / SR) * .15
    return (out * 1.2 + tom) * t ** 2.2 * .6


def impacto(k=1.0):
    n = int(2.4 * SR); t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t * 20)) / SR) * np.exp(-t * 1.6)
    corpo = lfilter([1], [1, -.97], rng.normal(0, 1, n)) * np.exp(-t * 5) * .04
    return np.tanh((sub + corpo) * 1.6) * .9 * k


def poe(buf, sig, b, ganho=1.0, pan=0.0):
    i = int(b * P * SR)
    if i >= N:
        return
    s = sig[:N - i] * ganho
    buf[i:i + len(s), 0] += s * (1 - pan) ** .5 if pan > 0 else s
    buf[i:i + len(s), 1] += s * (1 + pan) ** .5 if pan < 0 else s


def bateria():
    d = np.zeros((N, 2), np.float32)
    kick_env = np.zeros(N, np.float32)
    # verso: bumbo leve na cabeça do compasso
    for b in range(8, 24, 4):
        poe(d, bumbo(.55), b); kick_env[int(b * P * SR):int((b + .5) * P * SR)] = 1
    for b in np.arange(16, 24, 1):
        poe(d, chimbal(.6), b + .5, pan=.3)
    # subida: bumbo 4 por compasso → caixa acelerando
    for b in range(24, 31):
        poe(d, bumbo(.8), b)
    passos = list(np.arange(24, 28, 1)) + list(np.arange(28, 30, .5)) + list(np.arange(30, 31, .25)) + list(np.arange(31, 31.5, .125))
    for j, b in enumerate(passos):
        poe(d, palmas(.35 + .6 * j / len(passos)), b)
    poe(d, riser(6 * P) * .7, 25)
    poe(d, prato(1.6 * P * 2, rev=True), 32 - 1.6 * P * 2 / P)
    # drop: meio tempo (bumbo 0 e 2.5, palma no 2), chimbal em colcheia com giros
    for c in range(32, 48, 4):
        for bb in (0, 1.5, 2.5):
            if c + bb < 48:
                poe(d, bumbo(1.0 if bb == 0 else .8), c + bb); kick_env[int((c + bb) * P * SR):int((c + bb + .45) * P * SR)] = 1
        poe(d, palmas(1.0), c + 2)
        for h in np.arange(0, 4, .5):
            poe(d, chimbal(.55 if h % 1 == 0 else .38), c + h, pan=.25)
        if c % 8 == 4:
            for h in np.arange(3, 4, .125):
                poe(d, chimbal(.5), c + h, pan=-.2)
    poe(d, prato(2.2), 32, .38)
    poe(d, prato(1.8), 40, .22)
    poe(d, impacto(1.0), 32, .9)
    # fim: impacto + prato no acorde final; grave volta em +3 s
    poe(d, impacto(1.1), 48, 1.0)
    poe(d, prato(3.0), 48, .28)
    poe(d, impacto(.6), 55.6, .7)
    return d, kick_env


def bateria_igreja():
    """bateria acústica de louvor (kit GM, canal 10): bumbo 1 e 3, caixa 2 e 4, condução no prato; viradas nos tons;
    tímpanos em rufo na subida (programa 47). Nada de 808/palmas/chimbal picotado."""
    KICK, SNR, HH, RIDE, CRASH, T1, T2, T3 = 36, 38, 42, 51, 49, 50, 47, 43
    n = []
    for b in range(16, 24):                                   # verso 2: só bumbo leve e prato de condução
        if b % 2 == 0:
            n.append((b, .5, KICK, 60))
        n.append((b, .5, RIDE, 45))
    for b in range(24, 30):                                   # subida: bumbo em todas, caixa crescendo
        n.append((b, .5, KICK, 70 + (b - 24) * 6))
    for j, b in enumerate(np.arange(28, 31, .5)):
        n.append((b, .25, SNR, 50 + j * 7))
    for j, b in enumerate(np.arange(30, 31, .25)):
        n.append((b, .2, (T1, T2, T3, T3)[j % 4], 95))
    for c in range(32, 48, 4):                                # drop: louvor 4/4
        for bb in range(4):
            b = c + bb
            n.append((b, .5, KICK if bb % 2 == 0 else SNR, 110 if bb % 2 == 0 else 100))
            n.append((b, .5, HH, 70)); n.append((b + .5, .5, HH, 55))
        if c % 8 == 4:                                        # virada de tons no fim de cada 2 compassos
            for j, bb in enumerate(np.arange(3, 4, .25)):
                n.append((c + bb, .2, (T1, T1, T2, T3)[j], 100))
    n += [(32, 2, CRASH, 120), (40, 2, CRASH, 105), (48, 4, CRASH, 115), (48, 1, KICK, 120)]
    kit = render(n, 0, 110, canal=9)
    tim = render([(24 + j * .125, .12, 41, int(30 + 55 * j / 48)) for j in range(48)] + [(32, 1, 41, 120), (48, 2, 41, 127)],
                 47, 110)                                     # tímpanos (Fá grave, rufo crescendo)
    return kit, tim


def prato_swell():
    """prato abrindo (rufo de baqueta de feltro) antes do drop: subida suave, sem ruído eletrônico."""
    n = int(2.6 * P * SR); t = np.linspace(0, 1, n)
    x = lfilter([1, -1], [1, -.2], rng.normal(0, 1, n)) * t ** 3 * .035
    o = np.zeros((N, 2), np.float32); i = int(29.4 * P * SR); o[i:i + n, 0] = x[:N - i]; o[i:i + n, 1] = x[:N - i]
    return o


def sub_bass():
    s = np.zeros((N, 2), np.float32)
    for c in range(2, 6):                                      # verso: grave longo só na cabeça do compasso
        poe(s, sub808(RAIZ[ACORDES[c % 4][0]], 4 * P), c * 4, .45)
    for c in range(8, 12):
        for bb in (0, 1.5, 2.5):
            poe(s, sub808(RAIZ[ACORDES[c % 4][0]], (1.4 if bb != 2.5 else 1.4) * P), c * 4 + bb, .9)
    return s


def fita_ruido():
    n = int(8 * P * SR); t = np.arange(n) / SR
    x = lfilter([1, -1], [1, -.5], rng.normal(0, 1, n)) * .018
    x *= (.6 + .4 * np.sin(t * 23))
    o = np.zeros((N, 2), np.float32); o[:n, 0] = x; o[:n, 1] = x
    return o


def intro_limpa(intro):
    """abertura sem oscilação de fita (Guilherme: 'o áudio no início ficou meio ruim'): grave no quadro 0 + acorde de piano
    sustentado; tema ao piano para a frente, suave, com cordas; EFEITO DE REVERB INVERTIDO (o acorde do verso 'puxa' o som)
    terminando exatamente na batida 8; sopro de ar (whoosh) 6,5→8 para a câmera atravessar o número."""
    o = np.zeros((N, 2), np.float32)
    ac0 = render([(0, 7.5, n, 70) for n in (35, 47, 50, 54)], 0, 100)             # Si menor grave, sustentado
    tema = render([(b, d, n + 12, 52) for b, d, n, v in intro], 0, 90)            # tema uma oitava acima, leve
    cordas = render([(0, 4, n, 55) for n in (47, 50, 54)] + [(4, 4, n, 62) for n in (43, 47, 50)], 49, 80)
    o += fx(ac0, Pedalboard([Reverb(room_size=.9, damping=.5, wet_level=.4, dry_level=.7)])) * .8
    o += fx(tema, Pedalboard([HighpassFilter(300), Reverb(room_size=.85, wet_level=.45, dry_level=.6)])) * .55
    o += fx(cordas, Pedalboard([Reverb(room_size=.9, wet_level=.4, dry_level=.6)])) * .5
    # reverb invertido do acorde do verso (Ré): só a cauda molhada, invertida, termina na batida 8
    ac8 = render([(0, 2, n, 95) for n in (50, 54, 57, 62)], 0, 110)[:int(4 * SR)]
    cauda = fx(np.vstack([ac8, np.zeros((int(2 * SR), 2), np.float32)]), Pedalboard([Reverb(room_size=.97, damping=.2, wet_level=1.0, dry_level=0.0, width=1.0)]))
    cauda = cauda[::-1][-int(2.4 * P * SR) * 1:]                                  # ~1 s de subida
    fim = int(8 * P * SR); ini = fim - len(cauda)
    cauda = cauda * np.linspace(0, 1, len(cauda))[:, None] ** 1.5
    o[ini:fim] += cauda / (np.abs(cauda).max() + 1e-9) * .5
    # whoosh: ruído filtrado abrindo, termina na batida 8
    n = int(1.5 * P * SR); t = np.linspace(0, 1, n)
    w = np.zeros(n); x = rng.normal(0, 1, n)
    for i in range(0, n, 256):
        a = .01 + .25 * t[i] ** 2
        w[i:i + 256] = lfilter([a], [1, -(1 - a)], x[i:i + 256])
    w = w / (np.abs(w).max() + 1e-9) * t ** 2 * .22
    o[fim - n:fim, 0] += w; o[fim - n:fim, 1] += np.roll(w, 200)
    im = impacto(.5); o[:len(im)] += im[:, None] * .3                         # grave no quadro 0 (o "2" aparece)
    return o


# ---------------- montagem ----------------
if __name__ == '__main__':
    intro, verso, drop, final = piano_partes()
    print('sintetizando timbres…', flush=True)
    pno_intro = render(intro, 0, 100)
    # AO CONTRÁRIO, com oscilação de fita e abafado
    seg = pno_intro[:int(8 * P * SR) + int(1.5 * SR)][::-1].copy()
    wob = np.interp(np.arange(len(seg)) + 120 * np.sin(np.arange(len(seg)) / SR * 6), np.arange(len(seg)), seg[:, 0])
    seg[:, 0] = wob; seg[:, 1] = np.roll(wob, 30)
    seg = seg[-int(8 * P * SR):]
    pno_rev = np.zeros((N, 2), np.float32); pno_rev[:len(seg)] = seg
    pno_rev = fx(pno_rev, Pedalboard([LowpassFilter(1800), Reverb(room_size=.6, wet_level=.35, dry_level=.8)]))
    if INTRO == 'limpa':
        pno_rev = intro_limpa(intro)
    pno = render(verso + drop, 0, 105)
    pno_final = render(final, 0, 110)
    pad = render(pad_notas(8, 48, 0, 58) + [(48, 14, n, 70) for n in (50, 54, 57)], 49, 85)        # Cordas lentas (Slow Strings)
    cordas = render(pad_notas(24, 48, 0, 78) + [(48, 14, n, 85) for n in (50, 54, 57, 62)], 48, 100)
    coral = render(pad_notas(32, 48, 1, 88) + [(48, 14, n, 90) for n in (62, 66, 69)], 52, 105)     # Choir Aahs
    baixo = render(baixo_notas(8, 32) + [(c * 4 + bb * .5, .45, RAIZ[ACORDES[c % 4][0]] + 12, 92) for c in range(8, 12) for bb in range(8)],
                   33, 95)                                    # contrabaixo de dedo (verso: notas longas; drop: colcheias)
    trompas = render(pad_notas(32, 48, 0, 85) + [(48, 14, n, 95) for n in (50, 54, 57)], 60, 100)   # trompas
    tom = [(c * 4, 3.8, n, 86) for c, n in zip(range(8, 12), (78, 76, 74, 76))]           # linha do tema no drop (coral)
    lead = render(tom, 52, 95)
    kit, tim = bateria_igreja()
    kick_env = np.zeros(N, np.float32)
    bat = kit * (1 + .35 * env_secao(32, 48)) + tim * .65 + prato_swell()
    for b_ in (32, 48):
        poe(bat, impacto(.5), b_, .45)                        # só um grave sutil sob o tímpano no drop e no fim
    print('mixando…', flush=True)
    rev_l = Pedalboard([Reverb(room_size=.85, damping=.4, wet_level=.38, dry_level=.75, width=1.0)])
    rev_xl = Pedalboard([Reverb(room_size=.95, damping=.3, wet_level=.55, dry_level=.6, width=1.0)])
    # sidechain (abaixa pads quando o bumbo bate no drop)
    from scipy.signal import fftconvolve
    sc = fftconvolve(kick_env, np.exp(-np.arange(int(.25 * SR)) / (.08 * SR)))[:N]
    sc = 1 - .45 * np.clip(sc / (sc.max() + 1e-9), 0, 1)
    # filtro da subida (abre de 400 Hz até tudo) aplicado em blocos
    def filtro_subida(x):
        out = x.copy()
        for j in range(16):
            b0 = 24 + j * .5
            i0, i1 = int(b0 * P * SR), int((b0 + .5) * P * SR)
            cut = 400 * (2 ** (j * .45))
            out[i0:i1] = fx(x[i0:i1], Pedalboard([LowpassFilter(min(cut, 18000))]))
        return out
    mus = (fx(pno, rev_l) * .9 + fx(pad, rev_l) * .55 * sc[:, None] + fx(cordas, rev_l) * .6 * sc[:, None]
           + fx(coral, rev_xl) * .55 * sc[:, None] + fx(baixo, Pedalboard([LowpassFilter(900)])) * .5
           + fx(lead, rev_xl) * .45 * sc[:, None])
    mus = mus * (1 - env_secao(31, 32)) + mus * env_secao(31, 32) * .08         # vácuo antes do drop
    mus = filtro_subida(mus)
    mus = mus + pno_rev * (.6 if INTRO != 'limpa' else .8)
    fim = fx(pno_final * 1.0 + cordas * env_secao(48, 66) * .5 + coral * env_secao(48, 66) * .45, rev_xl)
    mus = mus * (1 - env_secao(48, 66)) + fim * env_secao(48, 66)
    mus = mus * (1 + .4 * env_secao(32, 48)) + fx(trompas, rev_l) * .55 * env_secao(32, 66)   # refrão é o ponto mais forte
    mix = mus + fx(bat, Pedalboard([Reverb(room_size=.6, wet_level=.22, dry_level=.9)]))
    mix = mix * (1 - .35 * env_secao(24, 31) - .6 * env_secao(31, 32))     # subida cresce, mas o refrão é o maior; vácuo de verdade
    # saída suave no fim (sem corte): o reverb se desfaz
    f = int(2.0 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    mix = fx(mix, Pedalboard([Compressor(threshold_db=-16, ratio=2.5, attack_ms=15, release_ms=120), Gain(4), Limiter(-1.0)]))
    import wave
    tmp = OUT + '.tmp.wav'
    w = wave.open(tmp, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=14', '-ar', str(SR), OUT])
    os.remove(tmp)
    print('ok', OUT, round(N / SR, 2), 's')
