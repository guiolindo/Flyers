"""FALTAM 1 — Expansão Camp (3/12). Vertical 1080×1920, 30 fps, ~25,9 s. v4 "VÉSPERA" com empolgação.
Histórico: v2 (mergulho) "muito igual" → v3 (balada 74 BPM, cinema) "teve muita frase" → menos frase → "não deu empolgação
como no 2… e falo de mais efeitos visuais também" (03/12). Trilha aprovada: compor_vespera2.py (132 BPM, 1 batida = 0,4545 s).
Linguagem que fica: cinema (faixas pretas) + só 2 frases em serifada itálica ("falta um dia." / "amanhã."), porta de luz no fim.
Cada efeito nasce de um elemento da música (nada solto):
  0–8   batimento (tum-tum)          → PULSO: soco de zoom + luz + separação de cor em cada batida do coração
  8–16  bumbo em todo tempo           → CHICOTE (whip pan) com borrão de movimento entre as fotos, alternando o lado
  16–24 a caixa entra                 → TRÍPTICO: três tiras de foto descem uma por tempo, com clarão
  24–31 subida (filtro abrindo)       → as faixas pretas ABREM aos poucos; cortes 8 → 16 → 32 avos; zoom em rampa;
                                         separação de cor crescendo; estrobo nos 32 avos
  31–32 vácuo                         → preto, só "amanhã."
  32    impacto                       → clarão + soco radial + tranco + vazamento de luz
  32–48 refrão                        → 2,5D; soco curto em cada caixa; FLARE anamórfico (o flare do cinema) cruzando
                                         em cada prato; "amanhã." piscando em eco (técnica do nacional); giro na virada de 40
  46–48 virada nos tons               → um corte por tom
  48    acorde final                  → a imagem fecha na fresta de luz = a haste do 1 (porta da capa) e vira a cartela
uso: python3 camp/contagem/faltam1/faltam1.py saida.mp4 [audio.wav]   |   PREVIA=0.1,3.5 → PNGs
"""
import importlib.util
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageFilter

OUT = sys.argv[1]
AUD = sys.argv[2] if len(sys.argv) > 2 else None
sys.argv = [sys.argv[0], '/dev/null']
_sp = importlib.util.spec_from_file_location('f2', 'camp/contagem/faltam2/faltam2.py')
f2 = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(f2)
f3 = f2.f3
f3.MK = 'camp/contagem/faltam1/recortes/'
W, H, FPS = f3.W, f3.H, f3.FPS
CRE, LAR, PRE = f3.CRE, f3.LAR, f3.PRE
xx, yy, expo, sstep = f3.xx, f3.yy, f3.expo, f3.sstep
A = 'assets/camp/07_albuns/'


# v7 (Guilherme: "falo do estilo da edição, desde o primeiro vídeo noto algo assim" = cara de IA):
# sai o "filtro cinematográfico" (escuro, dessaturado, sombra azul, luz laranja, vinheta forte, halação).
# Cor NATURAL: só um contraste leve e um pouco de vida; a cor real do retiro (sol, roupas, luz do salão) volta.
def natural(a):
    lo, hi = np.percentile(a[::8, ::8], 1), np.percentile(a[::8, ::8], 99.5)
    a = np.clip((a - lo) / max(hi - lo, .2), 0, 1)                        # nivela (as filmagens à noite estão subexpostas)
    a = a + (a - a * a) * .25 * (a - .5) * 2                              # curva S suave
    L = (a * [.3, .59, .11]).sum(-1, keepdims=True)
    return np.clip(L + (a - L) * 1.08, 0, 1)


f3.look = natural
f3.halacao = lambda img: img
f3.VIG = np.clip(1.12 - np.sqrt(((xx / W - .5) * 1.1) ** 2 + (yy / H - .5) ** 2) * .35, .85, 1)[..., None]
f3.GRAIN = [g * .4 for g in f3.GRAIN]
OV = 'assets/packs/Overlays de luz — usar em TelaScreen/'

P = 60 / 132.0


def bt(k):
    return k * P


DUR = bt(57)
NF = int(DUR * FPS)
BY0, BH = 400, 1000                 # faixa da imagem (letterbox): y 400–1400
SUB_Y = 1500
SERIF = 'InstrumentSerif-Italic.ttf'
BARRA = np.array([.03, .035, .045])
K_FIM = 48.6                        # a fresta vira a porta


def blur(a, r):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255


# ---------------- roteiro ----------------
# Guilherme (03/12, v4): "uma foto só por muito tempo no início" → troca a cada 2 batidas do coração
GANCHO = [(0, 'a072', .5), (2, 'y077', .5), (4, 'a069', .5), (6, 'a071', .5)]
VERSO = [(8, 'a067', .55), (10, 'y216', .5), (12, 'a008', .5), (14, 'y183', .5)]          # chicote a cada 2 tempos
TRIP = [(16, [('a045', .45), ('y034', .5), ('a047', .5)]), (20, [('y219', .55), ('a065', .5), ('y021', .5)])]
RAP = ['a008', 'y041', 'a031', 'y183', 'a019', 'y054', 'a010', 'y196', 'a040', 'y185', 'a009', 'a012',
       'a014', 'a016', 'a017', 'y197', 'y198', 'a028', 'a039', 'y184', 'a013', 'a015', 'a018', 'a043']
SUBIDA = [(24 + i * .5, RAP[i]) for i in range(8)] + [(28 + i * .25, RAP[8 + i]) for i in range(8)] + \
         [(30 + i * .125, RAP[16 + i]) for i in range(8)]
REFRAO = [(32, 'y044', .45), (34, 'a066', .33), (36, 'y042', .5), (38, 'a067', .55), (40, 'y043', .52), (42, 'a074', .45),
          (44, 'y041', .5), (46, 'y044', .45), (46.5, 'a066', .33), (47, 'y042', .5), (47.5, 'a067', .55), (47.75, 'y043', .52)]
CRASH = [32, 36, 40, 44]


def ultimo(lst, k):
    r = None
    for s in lst:
        if s[0] <= k:
            r = s
    return r


CACHE = {}


def foto_faixa(nome, cx, cy=.5):
    key = ('fx', nome, cx, cy)
    if key not in CACHE:
        im = Image.open(A + ('a2025/' if nome[0] == 'a' else 'y2024/') + nome + '.jpg').convert('RGB')
        w, h = im.size
        ch = h; cw = ch * W / BH
        if cw > w:
            cw = w; ch = cw * BH / W
        x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
        c = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((int(W * 1.08), int(BH * 1.08)), Image.LANCZOS)
        CACHE[key] = f3.look(np.asarray(c).astype(np.float32) / 255)
    return CACHE[key]


def zoom(arr, z, w_, h_, dx=0.0):
    h0, w0 = arr.shape[:2]
    cw, ch = w0 / z, h0 / z
    x0, y0 = (w0 - cw) / 2 + dx, (h0 - ch) / 2
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.transform((w_, h_), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)).astype(np.float32) / 255


def cheia(nome, cx, u, z0=1.0):
    arr, box, size, dp = f3.foto(nome, cx, .45)
    return f3.enquadra(arr, z0 * (1.0 + .05 * u))              # v6: sem 2,5D (deformação = cara de IA)


def rgb(img, d):
    d = int(round(d))
    if d < 1:
        return img
    o = img.copy()
    o[..., 0] = np.roll(img[..., 0], d, 1); o[..., 2] = np.roll(img[..., 2], -d, 1)
    return o


def legenda(img, txt, a, y=SUB_Y, s=86, cor=None):
    m = f3.tmask(txt, f3.fnt(SERIF, s))
    al = f3.place(m, (W - m.shape[1]) // 2, int(y + 10 * (1 - a))) * a
    return img * (1 - al[..., None]) + (CRE if cor is None else cor) * al[..., None]


def topo(img, op=1.0):
    m = f3.tmask('EXPANSÃO CAMP', f3.fnt('Inter.ttf', 26, 'SemiBold'), 14)
    al = f3.place(m, (W - m.shape[1]) // 2, BY0 - 90) * op * .55
    return img * (1 - al[..., None]) + CRE * al[..., None]


OVC = {}


def overlay(nome, w_=W, h_=H):
    if (nome, w_, h_) not in OVC:
        OVC[(nome, w_, h_)] = np.asarray(Image.open(OV + nome).convert('RGB').resize((w_, h_), Image.BILINEAR)).astype(np.float32) / 255
    return OVC[(nome, w_, h_)]


def tela(img, luz, k_):
    return 1 - (1 - img) * (1 - luz * k_)


def flare(img, p, y):
    """flare anamórfico cruzando a tela (o flare de lente de cinema), modo tela."""
    if not 0 <= p <= 1:
        return img
    fl = overlay('Resource-Boy-Lens-Flare-Overlays/02.jpg', 2 * W, 700)
    x = int(-W * 1.2 + p * W * 1.6)
    lay = np.zeros((H, W, 3), np.float32)
    y0 = int(y - 350)
    xs0, xs1 = max(0, x), min(W, x + 2 * W)
    if xs1 > xs0:
        lay[max(0, y0):min(H, y0 + 700), xs0:xs1] = fl[max(0, -y0):min(700, H - y0), xs0 - x:xs1 - x]
    return tela(img, lay * 1.3, math.sin(math.pi * p) ** .5)


def pulso_ate(k, lst, tau=.12):
    """intensidade de um evento recente (decai em tau segundos)."""
    p = 0.0
    for c in lst:
        if c <= k:
            p = max(p, math.exp(-bt(k - c) / tau))
    return p


def faixa(img_band, top=BY0, h=BH):
    img = np.zeros((H, W, 3), np.float32) + BARRA
    img[top:top + h] = img_band
    return img


# ---------------- seções ----------------
# ---------------- vídeo de verdade (v6) ----------------
# Guilherme (03/12, v5): "está parecendo cara de i.a., não sei por quê". Diagnóstico: só fotos paradas "animadas" com
# profundidade (o 2,5D deforma de leve — é o que app de IA faz), todo efeito em toda batida igual (máquina), filtro digital
# empilhado. → v6: filmagens REAIS do retiro (drone do sítio, gincana, louvor), cortes secos, efeito só nos pontos fortes.
V8 = 'assets/camp/08_videos_pc/retiro_'
V6 = 'assets/camp/06_videos_2025/'
BW_, BH_ = int(W * 1.04), int(BH * 1.04)
VC = {}


def clip(path, t0, dur, vf, w_, h_):
    key = (path, t0, vf)
    if key not in VC:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(dur + .4), '-i', path, '-vf', vf + f',fps={FPS}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        VC[key] = np.frombuffer(raw, np.uint8).reshape(-1, h_, w_, 3)
    return VC[key]


VERT = f'scale={W}:-2,crop={W}:{BH}:0:(ih-{BH})/2,scale={BW_}:{BH_}'          # vídeo vertical → faixa
GINC = f'crop=882:816:99:552,scale={BW_}:{BH_}'                                # gincana: só a filmagem do meio (sem o fundo borrado)
# faixa: (batida, arquivo, t0, filtro)
FAIXA_V = [(0, V8 + 'D1.mp4', 0.0, VERT), (4, V8 + 'D4.mp4', 0.1, VERT),                       # o sítio (drone): é pra lá amanhã
           (8, V8 + 'G2.mp4', 1.0, GINC), (10, V8 + 'G4.mp4', 1.5, GINC), (12, V8 + 'G5.mp4', 1.0, GINC), (14, V8 + 'G1.mp4', 2.0, GINC),
           (16, V6 + 'v07.mp4', 4.0, VERT), (20, V8 + 'sitio.mp4', 15.5, VERT), (22, V6 + 'v10.mp4', 5.0, VERT)]
DIA_CLARO = ('D1', 'D4', 'v07', 'sitio', 'v10')                 # filmagens de dia: cor mais leve (o look escuro some com o sol)


def faixa_video(k):
    i = max(j for j, s in enumerate(FAIXA_V) if s[0] <= k)
    s = FAIXA_V[i]
    fim = FAIXA_V[i + 1][0] if i + 1 < len(FAIXA_V) else 24
    fr = clip(s[1], s[2], bt(fim - s[0]), s[3], BW_, BH_)
    raw = fr[min(int(bt(k - s[0]) * FPS), len(fr) - 1)].astype(np.float32) / 255
    a = f3.look(raw)
    return a


def gancho(k):
    tum = [b for b in range(1, 8)] + [0]
    p = max(pulso_ate(k, tum, .11), .45 * pulso_ate(k, [b + .3 for b in range(1, 8)], .09))
    band = zoom(faixa_video(k), 1.04 + .02 * p, W, BH)
    band = np.clip(band * (1 + .18 * p) + .03 * p, 0, 1)          # o coração acende a imagem (sem separar cor)
    img = topo(faixa(band))
    a = min(sstep((k - .3) / .5), sstep((7.9 - k) / .4))
    return legenda(img, 'falta um dia.', a)


def verso(k):
    band = zoom(faixa_video(k), 1.04, W, BH)
    return topo(faixa(band))


def subida(k):
    pr = (k - 24) / 7
    s = ultimo(SUBIDA, k)
    o = sstep(pr) ** 1.3
    img = cheia(s[1], .5, 0, 1.0 + .1 * pr + .04 * (k - s[0]) / .5)
    top = int(BY0 * (1 - o)); bot = int(BY0 + BH + (H - BY0 - BH) * o)
    out = np.zeros((H, W, 3), np.float32) + BARRA
    out[top:bot] = img[top:bot]
    out = rgb(out, 4 * pr ** 2)
    if k >= 30:                                                   # estrobo nos 32 avos
        out = np.clip(out + .45 * math.exp(-bt(k - s[0]) / .03), 0, 1)
    else:
        out = np.clip(out * (1 + .25 * math.exp(-bt(k - s[0]) / .06)), 0, 1)
    return out


REFRAO_V = [(32, 'L2', .5), (36, 'L5', 2.0), (40, 'L1', 1.0), (44, 'L6', 1.0),
            (46, 'L3', 1.5), (46.5, 'L2', 6.0), (47, 'L5', 6.5), (47.5, 'L1', 5.0), (47.75, 'L6', 5.5)]


def refrao_base(k):
    i = max(j for j, s in enumerate(REFRAO_V) if s[0] <= k)
    s = REFRAO_V[i]
    fim = REFRAO_V[i + 1][0] if i + 1 < len(REFRAO_V) else 48.6
    fr = f3.video(s[1], s[2], bt(fim - s[0]))
    a = f3.look(fr[min(int(bt(k - s[0]) * FPS), len(fr) - 1)].astype(np.float32) / 255)
    return f3.enquadra(a, 1.08)


def refrao(k):
    img = refrao_base(k)
    if 39.8 <= k < 40.25:                                         # giro só na virada para a 2ª metade
        img = f3.giro(img, 12 * math.sin(math.pi * (k - 39.8) / .45), 5)
    dd = bt(k - 32)                                               # impacto do refrão (o único efeito forte)
    if dd < .45:
        img = f3.soco(img, .2 * (1 - dd / .45), 6)
        img = np.roll(img, int(22 * math.exp(-dd / .08) * math.sin(dd * 70)), 0)
    for c in (36, 44):                                            # prato grande: flash claro de 2 quadros
        if c <= k < c + .5:
            e = .45 * math.exp(-bt(k - c) / .04)
            img = img * (1 - e) + e
    if 32.5 <= k < 36 or 40.5 <= k < 44:                          # "amanhã." piscando em eco
        g = np.clip((620 - yy) / 460, 0, 1)[..., None]
        img = img * (1 - g * .6)
        b0 = 32 if k < 36 else 40
        img = legenda(img, 'amanhã.', sstep((k - b0 - .5) / .3), y=200, s=140)
        if ((k - b0) * 2) % 2 < 1 and k - b0 > 1:
            img = legenda(img, 'amanhã.', .35, y=380, s=140, cor=LAR)
    fl = math.exp(-dd / .16)
    img = img * (1 - fl * .8) + np.array([1, .95, .88]) * fl * .8
    img = f3.halacao(img)
    return f3.marca(img)
# ---------------- a porta de luz (capa e cartela) ----------------
GS = 1150
G1 = f3.tm('1', GS, 0)
GX, GY = (W - G1.shape[1]) // 2 + 30, 330
FACE = f3.place(G1, GX, GY)
BASE = GY + G1.shape[0]
_col = FACE.sum(0)
_h = np.where(_col > _col.max() * .9)[0]
HA, HB = _h.min(), _h.max()
MEIO = (HA + HB) / 2
_prof = np.clip((yy - BASE) / (H - BASE), 0, 1)
CHAO = blur(((yy >= BASE) & (np.abs(xx - MEIO) <= (HB - HA) / 2 * (1 + _prof * 3.2))).astype(np.float32) * (1 - _prof) ** 1.4, 10)
DIA_M = f3.tm('DIA', 200, -.03)
FAL_M = f3.tm('FALTAM', 160, -.02)


def porta(abre, luz):
    """abre: 0 = só a haste acesa (fresta), 1 = o 1 inteiro. luz: intensidade do brilho."""
    img = np.zeros((H, W, 3), np.float32) + np.array([.02, .035, .05])
    img[BASE:] = np.array([.03, .05, .065])
    larg = (HB - HA) / 2 + abre * W
    face = FACE * (np.abs(xx - MEIO) <= larg)
    face = face * np.clip((yy - (GY + (1 - abre) * 120)) / 4, 0, 1) if abre < 1 else face
    img = 1 - (1 - img) * (1 - CHAO[..., None] * np.array([1, .78, .55]) * .55 * luz)
    for r, kk in ((12, .55), (45, .35), (140, .25)):
        img = 1 - (1 - img) * (1 - blur(face, r)[..., None] * np.array([1, .72, .42]) * kk * luz)
    nuc = blur(face, 28) * face
    cor = LAR * (1 - nuc[..., None]) + np.array([1, .96, .88]) * nuc[..., None]
    img = img * (1 - face[..., None]) + np.clip(cor * 1.05, 0, 1) * face[..., None]
    bat = np.clip(blur(face, 3) - face, 0, 1) * 1.6
    return img * (1 - np.clip(bat, 0, 1)[..., None] * .5)


PCACHE = {}


def cartela(td):
    ab = expo(td / .45)
    key = round(ab, 2)
    if key not in PCACHE:
        PCACHE[key] = porta(ab, .7 + .3 * ab)
    img = PCACHE[key].copy()
    q = expo((td - .15) / .4)
    a = f3.place(FAL_M, (W - FAL_M.shape[1]) // 2, GY - FAL_M.shape[0] - 70) * q
    img = img * (1 - a[..., None]) + CRE * a[..., None]
    yd = BASE + 90
    sh = blur(f3.place(DIA_M, (W - DIA_M.shape[1]) // 2, yd + 10), 14) * q
    img = img * (1 - sh[..., None] * .7)
    a = f3.place(DIA_M, (W - DIA_M.shape[1]) // 2, yd) * q
    img = img * (1 - a[..., None]) + CRE * a[..., None]
    r = expo((td - .45) / .35)
    y = yd + DIA_M.shape[0] + 46
    for txt, s, cor, fn in (('amanhã  ·  4 · 5 · 6 de dezembro', 58, LAR, SERIF),
                            ('SÍTIO RETIRO DAS PEDRAS  ·  RAVENA, SABARÁ/MG', 31, CRE * .8, None)):
        m = f3.tmask(txt, f3.fnt(fn, s) if fn else f3.fnt('Inter.ttf', s, 'SemiBold'), 0 if fn else 3)
        a = f3.place(m, (W - m.shape[1]) // 2, int(y + 8 * (1 - r))) * r
        img = img * (1 - a[..., None]) + cor * a[..., None]
        y += m.shape[0] + 26
    rr = expo((td - 1.5) / .3)
    if rr > 0:
        m = f3.tmask('@expansao_nova_contagem', f3.fnt('Inter.ttf', 34, 'Bold'), 1)
        a = f3.place(m, (W - m.shape[1]) // 2, y + 22) * rr
        img = img * (1 - a[..., None]) + CRE * .9 * a[..., None]
    return img


# ---------------- quadro ----------------
# ---------------- quadro ----------------


def frame(fi):
    t = fi / FPS
    k = t / P
    if k < 8:
        img = f3.halacao(gancho(k))
    elif k < 24:
        img = f3.halacao(verso(k))
    elif k < 31:
        img = f3.halacao(subida(k))
    elif k < 32:                                                  # vácuo
        img = np.zeros((H, W, 3), np.float32) + BARRA
        img = legenda(img, 'amanhã.', sstep((k - 31.05) / .4), y=BY0 + BH // 2 - 80, s=150)
    elif k < 48:
        img = refrao(k)
    elif k < K_FIM:                                               # a imagem fecha numa fresta: a haste do 1
        u = sstep((k - 48) / (K_FIM - 48))
        full = refrao_base(47.99)
        meia = W / 2 * (1 - u) + (HB - HA) / 2 * u
        cx = W / 2 * (1 - u) + MEIO * u
        top = GY * u; bot = H * (1 - u) + BASE * u
        m = ((np.abs(xx - cx) <= meia) & (yy >= top) & (yy <= bot)).astype(np.float32)
        calor = np.array([1, .9, .75])
        img = np.zeros((H, W, 3), np.float32) + np.array([.02, .035, .05])
        img = img * (1 - m[..., None]) + (full * (1 - u) + calor * u) * m[..., None]
        img = 1 - (1 - img) * (1 - blur(m, 30)[..., None] * np.array([1, .72, .42]) * .5 * u)
        fl = math.exp(-bt(k - 48) / .12)
        img = img * (1 - fl * .7) + np.array([1, .95, .88]) * fl * .7
    else:
        img = cartela(t - bt(K_FIM))
    if t > DUR - .6:
        img = img * max(0, (DUR - t) / .6)
    img = img * f3.VIG + f3.GRAIN[fi % 8]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


if __name__ == '__main__':
    if os.environ.get('PREVIA'):
        for s_ in os.environ['PREVIA'].split(','):
            Image.fromarray(frame(int(float(s_) * FPS))).save(f'{OUT}_{s_}.png')
        sys.exit()
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if AUD:
        cmd += ['-i', AUD, '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-b:v', '11M', '-maxrate', '14M', '-bufsize', '22M', '-preset', 'slow', '-pix_fmt', 'yuv420p',
            '-g', '30', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(NF):
        p.stdin.write(frame(fi).tobytes())
        if fi % 150 == 0:
            print(f'{fi}/{NF}', flush=True)
    p.stdin.close()
    p.wait()
    print('pronto', OUT, round(DUR, 2))
