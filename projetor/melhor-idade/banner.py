"""Projetor "Culto da Melhor Idade" (sáb 19/12/2026, 9h) — v2, conceito novo (a v1 repetia o Mulheres de Fé).

Ideia: o senhor do flyer, grande à direita, segurando a Bíblia, iluminado por uma luz de janela vinda de cima à direita
(a única fonte de luz da cena; a poeira só aparece dentro do facho). Título alinhado à esquerda, no escuro.
Fundo preto, só cores claras (projetor). Nada de letra encostando em letra (DIRETRIZES §9).

Foto: recortada do próprio flyer do cliente (sem original). O texto do flyer que passava na cabeça/mãos foi
apagado por inpainting (fonte/senhor_limpo.png) e o recorte está em fonte/senhor_recorte.png.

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
FONTE_LUZ = (W * 1.02, H * .05)                                     # janela fora do quadro, à direita, um pouco acima do rosto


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

# ------------------------------------------------------------------ o senhor (tratado uma vez)
p = np.asarray(Image.open(os.path.join(AQUI, 'fonte/senhor_recorte.png')).convert('RGBA')).astype(np.float32) / 255
ph, pw = p.shape[:2]
ESC = 1.02
p = cv2.resize(p, (int(pw * ESC), int(ph * ESC)), interpolation=cv2.INTER_CUBIC)
ph, pw = p.shape[:2]
PX, PY = W - pw - 30, H - ph + 40                                    # mãos saem pela borda de baixo
rgb, al = p[..., :3], np.clip(p[..., 3], 0, 1)
py_, px_ = np.mgrid[0:ph, 0:pw].astype(np.float32)
gx, gy = (px_ + PX), (py_ + PY)
# luz da janela: forte em cima à direita, cai para a esquerda/baixo (o ombro esquerdo some no escuro)
d = np.hypot((gx - FONTE_LUZ[0]) / W, (gy - FONTE_LUZ[1]) / H)
key = np.clip(1.35 - d * 1.05, .12, 1.15)
esq = np.clip((px_ - pw * .02) / (pw * .45), 0, 1) ** 1.3            # lado esquerdo do corpo cai para o preto
lin = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
lin = lin * (key * (.18 + .82 * esq))[..., None]
rgb = np.clip(1.055 * np.clip(lin, 0, 1) ** (1 / 2.4) - .055, 0, 1)
rgb = np.clip((rgb - .5) * 1.10 + .5, 0, 1) * np.array([1.03, .99, .93])
# contraluz: borda do lado da janela pega a luz
bx = cv2.Sobel(al, cv2.CV_32F, 1, 0, ksize=7)
by = cv2.Sobel(al, cv2.CV_32F, 0, 1, ksize=7)
lado = np.clip(-(bx * (FONTE_LUZ[0] - gx) + by * (FONTE_LUZ[1] - gy)) / (np.hypot(FONTE_LUZ[0] - gx, FONTE_LUZ[1] - gy) + 1), 0, None)
lado = blur(lado / (np.percentile(lado[lado > 0], 97) + 1e-6), 2.5)
borda = np.clip(al - cv2.erode(al, np.ones((13, 13), np.uint8)), 0, 1)
rim = np.clip(lado, 0, 1) * blur(borda, 3) * .55
rgb = 1 - (1 - rgb) * (1 - rim[..., None] * LUZ)
al = al * np.clip(px_ / (pw * .34), 0, 1) ** 1.6                  # ombro esquerdo se dissolve no escuro (esconde o limite do recorte)
rgb = rgb * (1 - .70 * np.clip(1 - py_ / 220, 0, 1) ** 1.4)[..., None]   # alto da cabeça na sombra (marca do texto apagado)
SENHOR = np.dstack([rgb, al]).astype(np.float32)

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
f_ti = fonte('CormorantGaramond[wght].ttf', 200, [600])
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
    sw, sh = int(SENHOR.shape[1] * z), int(SENHOR.shape[0] * z)
    s = cv2.resize(SENHOR, (sw, sh), interpolation=cv2.INTER_LINEAR)
    over(img, s, PX - (sw - SENHOR.shape[1]) // 2 - int(SENHOR.shape[1] * .02 * (z - 1) * 10), PY - (sh - SENHOR.shape[0]) // 3, vis)
    # facho de luz da janela por cima de tudo (passa na frente dele, como luz no ar)
    tela(img, FACHO[..., None] * LUZ * np.float32((.10 + .04 * resp) * vis))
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
