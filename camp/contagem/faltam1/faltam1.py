"""FALTAM 1 — Expansão Camp (3/12). Vertical 1080×1920, 30 fps, ~26,8 s. v3 "VÉSPERA".
Pedido (03/12): "está muito igual, mesmas frases, transições quase iguais? Vai fazer música própria?" → fórmula nova inteira:
  - trilha própria "Véspera" (compor_vespera.py): 74 BPM, batimento de coração; NADA da trilha/grade de 153 BPM da série.
  - linguagem de CINEMA: faixas pretas (letterbox) com a foto no meio e LEGENDA em serifada itálica minúscula embaixo,
    uma frase por vez (sai o "1 DIA PRA ___" empilhado em grotesca). A legenda mora na faixa preta: nunca cobre rosto.
  - 3 transições, todas com motivo:
      1. corte no batimento (8–19,5): cada tum-tum é um corte, com um pulso de luz; acelera junto com o coração
      2. o silêncio (19,5–20): a foto apaga, só "amanhã." — e no impacto do refrão as faixas ABREM e a tela fica inteira
      3. o fim (28): a imagem se fecha numa fresta vertical de luz, que é a haste do "1" da porta — a mesma da capa
  - sem contador 4·3·2·1, sem linha que vira ponto, sem recuo até o número, sem silhueta/tranco.
Fotos: só grupos, ou gente no microfone/instrumento (regra do cliente).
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

P = 60 / 74.0                       # grade da trilha "Véspera"


def bt(k):
    return k * P


DUR = bt(33)
NF = int(DUR * FPS)
BY0, BH = 400, 1000                 # faixa da imagem (letterbox): y 400–1400
SUB_Y = 1500                        # linha da legenda
SERIF = 'InstrumentSerif-Italic.ttf'
BARRA = np.array([.03, .035, .045])


def blur(a, r):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255


# ---------------- roteiro ----------------
# faixa (letterbox): (batida_ini, batida_fim, foto, cx, cy)
FAIXA = [(0, 4, 'a072', .5, .5), (4, 8, 'a074', .45, .5),
         (8, 9, 'a045', .5, .5), (9, 10, 'a047', .5, .45),          # cada oração
         (10, 11, 'y034', .5, .45), (11, 12, 'a067', .55, .5),      # cada canção
         (12, 13, 'y219', .55, .5), (13, 14, 'y216', .5, .4),       # cada abraço
         (14, 15, 'a065', .5, .45), (15, 16, 'y021', .5, .5)]       # instrumento: o coração da banda
RAP = ['a008', 'y041', 'a031', 'y183', 'a019', 'y054', 'a010', 'y196', 'a040', 'y185']
for i in range(4):
    FAIXA.append((16 + i * .5, 16.5 + i * .5, RAP[i], .5, .5))
for i in range(6):
    FAIXA.append((18 + i * .25, 18.25 + i * .25, RAP[4 + i], .5, .5))
# tela inteira (refrão): (ini, fim, foto, cx, cy)
CHEIA = [(20, 22, 'y044', .45, .45), (22, 24, 'a066', .33, .45), (24, 26, 'y042', .5, .4), (26, 28.6, 'y043', .52, .45)]
# legendas: (ini, fim, texto)
# Guilherme (03/12): "teve muita frase" — como no nacional (5 frases no vídeo todo, em mantra): aqui só DUAS,
# "falta um dia." e "amanhã.", e o verso fica sem legenda (as fotos e o batimento falam).
LEG = [(.35, 7.85, 'falta um dia.')]
CORTES = sorted({s[0] for s in FAIXA if 8 <= s[0] < 19.5})


def achar(lst, k):
    for s in lst:
        if s[0] <= k < s[1]:
            return s
    return None


CACHE = {}


def foto_faixa(nome, cx, cy):
    """foto recortada para a faixa (1080×1000) a 1,08× (sobra para o push-in), já com a cor da série."""
    key = ('fx', nome, cx, cy)
    if key not in CACHE:
        im = Image.open(A + ('a2025/' if nome[0] == 'a' else 'y2024/') + nome + '.jpg').convert('RGB')
        w, h = im.size
        ch = h
        cw = ch * W / BH
        if cw > w:
            cw = w; ch = cw * BH / W
        x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
        c = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((int(W * 1.08), int(BH * 1.08)), Image.LANCZOS)
        CACHE[key] = f3.look(np.asarray(c).astype(np.float32) / 255)
    return CACHE[key]


def zoom(arr, z, w_, h_):
    h0, w0 = arr.shape[:2]
    cw, ch = w0 / z, h0 / z
    x0, y0 = (w0 - cw) / 2, (h0 - ch) / 2
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.transform((w_, h_), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)).astype(np.float32) / 255


def pulso(k):
    """luz do batimento: forte no 'tum' (corte), fraca no 'dub'."""
    p = 0.0
    for c in CORTES:
        if c <= k:
            dt = bt(k - c)
            p = max(p, math.exp(-dt / .11))
            if c < 16:
                d2 = bt(k - c - .32)
                if d2 >= 0:
                    p = max(p, .4 * math.exp(-d2 / .09))
    return p


def legenda(img, txt, a, y=SUB_Y, s=86, cor=None):
    m = f3.tmask(txt, f3.fnt(SERIF, s))
    al = f3.place(m, (W - m.shape[1]) // 2, int(y + 10 * (1 - a))) * a
    return img * (1 - al[..., None]) + (CRE if cor is None else cor) * al[..., None]


def topo(img, op=1.0):
    m = f3.tmask('EXPANSÃO CAMP', f3.fnt('Inter.ttf', 26, 'SemiBold'), 14)
    al = f3.place(m, (W - m.shape[1]) // 2, BY0 - 90) * op * .55
    return img * (1 - al[..., None]) + CRE * al[..., None]


def faixa_frame(k):
    s = achar(FAIXA, k)
    u = (k - s[0]) / (s[1] - s[0])
    arr = foto_faixa(s[2], s[3], s[4])
    pl = pulso(k) if k >= 8 else 0.0
    z = 1.0 + .06 * (u if s[1] - s[0] >= 2 else .3 * u) + .012 * pl
    im = zoom(arr, z, W, BH)
    im = np.clip(im * (1 + .22 * pl) + .05 * pl, 0, 1)
    return im


def tela_cheia(k):
    s = achar(CHEIA, k)
    u = (k - s[0]) / (s[1] - s[0])
    arr, box, size, dp = f3.foto(s[2], s[3], s[4])
    if dp is not None:
        return f3.warp25(arr, dp, u, 1.0)
    return f3.enquadra(arr, 1.0 + .05 * u)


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
K_FIM = 28.5        # a fresta vira a porta


def frame(fi):
    t = fi / FPS
    k = t / P
    if k < 19.5:                                                   # ---- cinema: faixa + legenda ----
        img = np.zeros((H, W, 3), np.float32) + BARRA
        img[BY0:BY0 + BH] = faixa_frame(k)
        img = topo(img)
        s = achar(LEG, k)
        if s:
            a = min(sstep((k - s[0]) / .35), sstep((s[1] - k) / .25))
            img = legenda(img, s[2], a)
        img = f3.halacao(img)
    elif k < 20:                                                   # ---- silêncio: só "amanhã." ----
        img = np.zeros((H, W, 3), np.float32) + BARRA
        img = topo(img, 1 - sstep((k - 19.5) / .3))
        a = sstep((k - 19.52) / .25)
        img = legenda(img, 'amanhã.', a, y=BY0 + BH // 2 - 80, s=150)
    elif k < 28:                                                   # ---- refrão: as faixas abrem ----
        full = tela_cheia(k)
        o = expo((k - 20) / .45)                                   # abertura das faixas
        y0 = int(BY0 * (1 - o)); y1 = int(BY0 + BH + (H - BY0 - BH) * o)
        img = np.zeros((H, W, 3), np.float32) + BARRA
        img[y0:y1] = full[y0:y1]
        fl = math.exp(-bt(k - 20) / .18)                           # clarão do impacto
        img = img * (1 - fl * .85) + np.array([1, .95, .88]) * fl * .85
        for c in (22, 24, 26):                                     # cortes secos nos tempos fortes, com respiro de luz
            if c <= k < c + .3:
                img = np.clip(img * (1 + .12 * (1 - (k - c) / .3)), 0, 1)
        if k >= 24:
            g = np.clip((560 - yy) / 420, 0, 1)[..., None]                 # no alto (parede/teto): longe dos rostos
            img = img * (1 - g * .75)
            a = min(sstep((k - 24.1) / .35), 1.0)
            img = legenda(img, 'amanhã.', a, y=230, s=130)
        img = f3.halacao(img)
        img = f3.marca(img)
    elif k < K_FIM:                                                # ---- a imagem fecha numa fresta: a haste do 1 ----
        u = sstep((k - 28) / (K_FIM - 28))
        full = tela_cheia(min(k, 28.59))
        meia = W / 2 * (1 - u) + (HB - HA) / 2 * u
        cx = W / 2 * (1 - u) + MEIO * u
        top = GY * u; bot = H * (1 - u) + BASE * u
        m = ((np.abs(xx - cx) <= meia) & (yy >= top) & (yy <= bot)).astype(np.float32)
        calor = np.array([1, .9, .75]) * u + full * (1 - u)
        img = np.zeros((H, W, 3), np.float32) + np.array([.02, .035, .05])
        img = img * (1 - m[..., None]) + (full * (1 - u) + calor * u) * m[..., None]
        img = 1 - (1 - img) * (1 - blur(m, 30)[..., None] * np.array([1, .72, .42]) * .5 * u)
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
