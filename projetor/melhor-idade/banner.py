"""Projetor "Culto da Melhor Idade" (sáb 19/12/2026, 9h) — v2, conceito novo (a v1 repetia o Mulheres de Fé).

Ideia (v3, sem pessoas a pedido do Guilherme): uma Bíblia aberta sobre a mesa, no facho de uma janela em cima à direita
(a única fonte de luz da cena; a poeira só aparece dentro do facho). Título alinhado à esquerda, no escuro.
Fundo preto, só cores claras (projetor). Nada de letra encostando em letra (DIRETRIZES §9).

Bíblia: acervo pessoal (Elementos/pngwing.com (24).png), mesa: Background/brown-wooden-flooring.jpg.

uso: python3 projetor/melhor-idade/banner.py <modo> <saida>
     modo: quadro:<s> (PNG do loop) | intro (5 s) | loop (60 s, sem emenda)
"""
import math
import os
import subprocess
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
FD = os.path.expanduser('~/.local/share/fonts/')
W, H, FPS = 1920, 1080, 30
T_LOOP, T_INTRO = 60.0, 5.0
CREME = np.array([248, 238, 220]) / 255
OURO_A, OURO_B = np.array([255, 228, 168]) / 255, np.array([212, 158, 74]) / 255
LUZ = np.array([1.0, .80, .52])                                      # cor da luz da janela (quente)
FONTE_LUZ = (W * .92, -H * .35)                                     # janela fora do quadro, em cima à direita


def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), max(.5, s))


def fonte(nome, tam, eixos=None):
    f = ImageFont.truetype(FD + nome, tam)
    if eixos:
        f.set_variation_by_axes(eixos)
    return f


def texto(txt, f, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    larg = int(sum(d.textlength(c, font=f) for c in txt) + track * (len(txt) - 1) + f.size)
    im = Image.new('L', (larg, int(f.size * 1.6)))
    dr = ImageDraw.Draw(im)
    x = f.size // 4
    for c in txt:
        dr.text((x, f.size // 6), c, font=f, fill=255)
        x += d.textlength(c, font=f) + track
    im = im.crop(im.getbbox())
    return np.asarray(im).astype(np.float32) / 255


def ouro(a):
    t = np.linspace(0, 1, a.shape[0])[:, None, None]
    return np.dstack([OURO_A * (1 - t) + OURO_B * t * np.ones_like(a)[..., None], a])


def cor(a, c):
    return np.dstack([np.ones(a.shape + (3,), np.float32) * c, a])


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# ------------------------------------------------------------------ a cena: mesa escura + Bíblia aberta (sem pessoas)
AC = os.path.join(RAIZ, 'assets/packs/Acervo pessoal')
CENA = np.zeros((H, W, 4), np.float32)
MESA_Y = 800                                                          # borda de trás da mesa
mad = Image.open(os.path.join(AC, 'Background/brown-wooden-flooring.jpg')).convert('RGB').rotate(90, expand=True)
mad = np.asarray(mad.resize((W, int(mad.height * W / mad.width)))).astype(np.float32)[:900] / 255
th = H - MESA_Y
src = np.float32([[0, 0], [W, 0], [W, 900], [0, 900]])
dst = np.float32([[W * .2, 0], [W * .8, 0], [W * 1.35, th], [-W * .35, th]])
tampo = cv2.warpPerspective(mad, cv2.getPerspectiveTransform(src, dst), (W, th), borderMode=cv2.BORDER_REFLECT)
ty = np.linspace(.25, 1, th)[:, None, None]
tx = np.exp(-((np.arange(W) - W * .70) / (W * .38)) ** 2)[None, :, None]       # a luz cai na mesa onde está a Bíblia
tampo = tampo ** 1.6 * ty * (.10 + .55 * tx) * np.array([1.0, .82, .66])
fade = np.clip(np.arange(th) / 60, 0, 1)[:, None]                              # borda de trás some no escuro
CENA[MESA_Y:, :, :3] = tampo
CENA[MESA_Y:, :, 3] = fade
b = Image.open(os.path.join(AC, 'Elementos/pngwing.com (24).png')).convert('RGBA')
BW = 860
b = np.asarray(b.resize((BW, int(b.height * BW / b.width)), Image.LANCZOS)).astype(np.float32) / 255
bh, bw = b.shape[:2]
BX, BY = W - bw - 60, MESA_Y + 190 - bh
brgb, bal = b[..., :3], b[..., 3]
bal = np.clip(bal * 1.0, 0, 1)
# folhas brancas viram creme envelhecido; luz da janela vindo de cima-direita, lado esquerdo na sombra
gxb = np.linspace(.45, 1.08, bw)[None, :, None]
gyb = np.linspace(1.05, .80, bh)[:, None, None]
poca = np.exp(-(np.hypot((np.arange(bw)[None, :] - bw * .72) / (bw * .45), (np.arange(bh)[:, None] - bh * .30) / (bh * .55))) ** 2)
brgb = np.clip(brgb * gxb * gyb * (.55 + .55 * poca)[..., None], 0, 1)          # poça de luz da janela nas páginas
brgb = brgb * np.array([1.0, .86, .66]) * .92
brgb = cv2.GaussianBlur(brgb, (0, 0), 1.1)                                      # leve profundidade de campo (texto não "salta")
# sombra de contato na mesa
som = np.zeros((H, W), np.float32)
cv2.ellipse(som, (BX + bw // 2 + 40, BY + bh - 30), (int(bw * .50), 46), 0, 0, 360, 1, -1)
som = blur(som, 26) * .85
CENA[..., :3] *= (1 - som)[..., None]
reg = CENA[BY:BY + bh, BX:BX + bw]
reg[..., :3] = reg[..., :3] * (1 - bal[..., None]) + brgb * bal[..., None]
reg[..., 3] = np.maximum(reg[..., 3], bal)
CENTRO = (BX + bw // 2, BY + bh // 2)
# brilho quente que as páginas devolvem (luz rebatida), só perto da Bíblia
REBATE = (np.exp(-(np.hypot((xx - CENTRO[0]) / 700, (yy - (BY + bh * .35)) / 320)) ** 2) * .10)[..., None] * LUZ

# ------------------------------------------------------------------ fundo e luz (fixos)
r = np.hypot((xx - FONTE_LUZ[0]) / W, (yy - FONTE_LUZ[1]) / H)
FUNDO = (np.exp(-(r / .95) ** 2) * .16)[..., None] * LUZ             # parede escura que recebe um pouco da janela
FUNDO = FUNDO + (np.exp(-(np.hypot((xx - W * .74) / W, (yy - H * .30) / H) / .30) ** 2) * .10)[..., None] * LUZ
# facho da janela: faixa diagonal larga e suave, de cima-direita para baixo-esquerda, passando sobre o senhor
ang = math.radians(118)
dx, dy = math.cos(ang), math.sin(ang)
perp = (xx - FONTE_LUZ[0]) * dy - (yy - FONTE_LUZ[1]) * dx
along = (xx - FONTE_LUZ[0]) * dx + (yy - FONTE_LUZ[1]) * dy
FACHO = np.exp(-(perp / (260 + along * .30)) ** 2) * np.clip(1 - along / 2100, 0, 1)
FACHO = blur(FACHO.astype(np.float32), 30)
VIG = np.clip(1.2 - np.hypot((xx / W - .55) * 1.1, (yy / H - .45)) * 1.1, .35, 1)[..., None]

# ------------------------------------------------------------------ título (esquerda)
X0 = 150
f_sc = fonte('Renatta Signature.ttf', 150)
f_ti = fonte('CormorantGaramond[wght].ttf', 180, [600])
f_dt = fonte('Montserrat[wght].ttf', 34, [600])
CULTO = cor(texto('Culto da', f_sc), CREME)
MEL = ouro(texto('MELHOR', f_ti, 10))
IDA = ouro(texto('IDADE', f_ti, 10))
DATA = cor(texto('SÁBADO  ·  19 DE DEZEMBRO', f_dt, 8), CREME)
logo = np.asarray(Image.open(os.path.join(RAIZ, 'assets/logo-ipda-oficial.png')).convert('RGBA')).astype(np.float32) / 255
lh = 104
LOGO = cv2.resize(logo, (int(logo.shape[1] * lh / logo.shape[0]), lh), interpolation=cv2.INTER_AREA)
FIO_W = 380
alt = CULTO.shape[0] + 26 + MEL.shape[0] + 34 + IDA.shape[0] + 52 + 3 + 40 + DATA.shape[0]
Y = (H - alt) // 2 - 40
POS = {}
POS['culto'] = (X0 + 6, Y); Y += CULTO.shape[0] + 26
POS['mel'] = (X0, Y); Y += MEL.shape[0] + 34
POS['ida'] = (X0, Y); Y += IDA.shape[0] + 52
POS['fio'] = (X0 + 4, Y); Y += 3 + 40
POS['data'] = (X0 + 4, Y)
POS['logo'] = (X0, H - lh - 70)
TIT_M = np.zeros((H, W), np.float32)
for k, a in (('mel', MEL), ('ida', IDA)):
    x, y = POS[k]
    TIT_M[y:y + a.shape[0], x:x + a.shape[1]] = np.maximum(TIT_M[y:y + a.shape[0], x:x + a.shape[1]], a[..., 3])
BLOOM = blur(TIT_M, 22)[..., None] * OURO_B * .35

# poeira no facho (trajetórias periódicas de 60 s → loop sem emenda)
rng = np.random.default_rng(19)
N = 140
PO = dict(x0=rng.uniform(W * .35, W, N), y0=rng.uniform(0, H, N), k=rng.choice([1, 2], N), amp=rng.uniform(15, 60, N),
          m=rng.choice([1, 2, 3], N), ph=rng.uniform(0, 2 * math.pi, N), r=rng.choice([1, 2, 3, 4], N, p=[.35, .35, .2, .1]),
          a=rng.uniform(.25, .8, N))
SPR = {}
for rr in (1, 2, 3, 4):
    s = rr * 6 + 1
    g = np.mgrid[0:s, 0:s].astype(np.float32) - s // 2
    SPR[rr] = np.exp(-(g[0] ** 2 + g[1] ** 2) / (2 * (rr * .9) ** 2))
GRAO = [np.random.default_rng(k).normal(0, .018, (H, W, 1)).astype(np.float32) for k in range(4)]


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def bump(t, c, w):
    return math.exp(-((t - c) / w) ** 2)


def over(img, a, x, y, op=1.0):
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0 or op <= 0:
        return
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]
    m = s[..., 3:] * op
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + s[..., :3] * m


def tela(img, c):
    img[:] = 1 - (1 - img) * (1 - np.clip(c, 0, 1))


def quadro(t, intro=None):
    img = np.zeros((H, W, 3), np.float32)
    resp = .5 + .5 * math.sin(2 * math.pi * 2 * t / T_LOOP)            # a luz respira (2 ciclos por loop)
    vis = 1.0 if intro is None else ease((intro - .1) / 1.8)
    img += FUNDO * np.float32(vis * (.9 + .1 * resp))
    # o senhor: aproximação lenta (cosseno → sem emenda) + na intro vem do escuro
    z = 1.0 + .03 * (.5 - .5 * math.cos(2 * math.pi * t / T_LOOP))
    if intro is not None:
        z += .04 * (1 - ease(intro / 4.5))
    sw, sh = int(W * z), int(H * z)
    cz = cv2.resize(CENA, (sw, sh), interpolation=cv2.INTER_LINEAR)
    ox, oy = int(CENTRO[0] * (z - 1)), int(CENTRO[1] * (z - 1))               # aproxima em direção à Bíblia
    over(img, cz[oy:oy + H, ox:ox + W], 0, 0, vis)
    tela(img, REBATE * np.float32(vis))
    # facho de luz da janela por cima de tudo (passa na frente dele, como luz no ar)
    tela(img, FACHO[..., None] * LUZ * np.float32((.15 + .05 * resp) * vis))
    # poeira só dentro do facho
    per = H + 100
    for i in range(N):
        y = (PO['y0'][i] + PO['k'][i] * per * t / T_LOOP) % per - 50              # desce devagar
        x = PO['x0'][i] + PO['amp'][i] * math.sin(2 * math.pi * PO['m'][i] * t / T_LOOP + PO['ph'][i])
        xi, yi = int(x), int(y)
        if not (0 <= xi < W and 0 <= yi < H):
            continue
        k = FACHO[yi, xi] * PO['a'][i] * vis * (.6 + .4 * math.sin(2 * math.pi * 3 * t / T_LOOP + PO['ph'][i]))
        if k < .02:
            continue
        sp = SPR[PO['r'][i]]
        n = sp.shape[0]
        x0, y0 = xi - n // 2, yi - n // 2
        x1, y1 = min(x0 + n, W), min(y0 + n, H)
        xa, ya = max(x0, 0), max(y0, 0)
        img[ya:y1, xa:x1] = 1 - (1 - img[ya:y1, xa:x1]) * (1 - sp[ya - y0:y1 - y0, xa - x0:x1 - x0, None] * k * LUZ)
    img *= VIG

    def env(a, b):
        return 1.0 if intro is None else ease((intro - a) / (b - a))

    # título
    tela(img, BLOOM * np.float32(env(1.8, 3.4) * (.8 + .2 * resp)))
    x, y = POS['culto']
    if intro is None:
        over(img, CULTO, x, y)
    else:                                                               # escrita da esquerda para a direita
        pr = ease((intro - 1.0) / 1.4)
        if pr > 0:
            w = CULTO.shape[1]
            c = CULTO.copy()
            c[..., 3:] *= np.clip((pr * (w + 80) - 40 - np.arange(w)) / 40, 0, 1)[None, :, None]
            over(img, c, x, y)
    for k, a, a0 in (('mel', MEL, 1.7), ('ida', IDA, 2.0)):
        e = env(a0, a0 + .9)
        x, y = POS[k]
        over(img, a, x, y + int(24 * (1 - e)), e)
    e = env(2.8, 3.6)
    if e > 0:
        x, y = POS['fio']
        fio = np.zeros((3, int(FIO_W * e), 4), np.float32)
        fio[..., :3] = OURO_B
        fio[..., 3] = .9
        over(img, fio, x, y)
    for k, a, a0 in (('data', DATA, 3.2), ('logo', LOGO, 3.5)):
        e = env(a0, a0 + .8)
        x, y = POS[k]
        over(img, a, x, y + int(10 * (1 - e)), e)
    # luz passando no título (intro no fim; loop aos 15 s e 45 s)
    for c0 in ((4.0,) if intro is not None else (15.0, 45.0)):
        tt = intro if intro is not None else t
        pr = (tt - c0) / 1.4
        if 0 < pr < 1:
            cx = -200 + pr * 1500
            band = np.clip(1 - np.abs((xx - cx) + (yy - 500) * .4) / 120, 0, 1) ** 2
            tela(img, (band * TIT_M)[..., None] * np.array([1, .96, .88]) * .8)
    img += GRAO[int(t * FPS) % 4]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


if __name__ == '__main__':
    modo, saida = sys.argv[1], sys.argv[2]
    if modo.startswith('quadro:'):
        Image.fromarray(quadro(float(modo.split(':')[1]))).save(saida)
        sys.exit()
    if modo.startswith('introquadro:'):
        Image.fromarray(quadro(T_LOOP - T_INTRO + float(modo.split(':')[1]), float(modo.split(':')[1]))).save(saida)
        sys.exit()
    n = int((T_INTRO if modo == 'intro' else T_LOOP) * FPS)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium',
                            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', saida], stdin=subprocess.PIPE)
    for f in range(n):
        tt = f / FPS
        fr = quadro(tt - T_INTRO + T_LOOP, tt) if modo == 'intro' else quadro(tt)
        enc.stdin.write(fr.tobytes())
        if f % (FPS * 5) == 0:
            print(f'{modo}: {f * 100 // n}%', flush=True)
    enc.stdin.close()
    enc.wait()
    print('pronto', saida)
