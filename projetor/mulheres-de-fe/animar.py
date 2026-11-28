# Anima o banner de projetor "Mulheres de Fé — Valores Inegociáveis" (estilo After Effects, sem exagero).
# Roda no PC do Guilherme pela Ponte GPU (Python + numpy + Pillow; vídeo com NVENC) ou localmente (libx264).
#   python animar.py <pasta_camadas> <saida.mp4> <modo> [fps]
#   modo: intro (5 s, revelação) | loop (60 s, contínuo e sem emenda) | quadro:<seg> (PNG de um instante do loop)
# Linha do tempo do loop (60 s): brilho respirando, partículas subindo, reflexo de luz no título aos 15 s e 45 s,
# "onda" nas letras de INEGOCIÁVEIS aos 30 s, luz passando em "Valores" aos 52 s.
import json
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageFilter

D, OUT, MODO = sys.argv[1], sys.argv[2], sys.argv[3]
FPS = int(sys.argv[4]) if len(sys.argv) > 4 else 30
L = json.load(open(os.path.join(D, 'layout.json')))
W, H = L['W'], L['H']
T_LOOP, T_INTRO = 60.0, 5.0


def load(name):
    return np.asarray(Image.open(os.path.join(D, name + '.png')).convert('RGBA')).astype(np.float32) / 255


CAM = {n: (load(n), v) for n, v in L['camadas'].items()}
LET = [(load(v['arquivo']), v) for v in L['letras']]
LET_GLOW = [np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255
            for a, _ in LET]

# brilho (bloom) do título completo, pré-calculado
title = np.zeros((H, W, 4), np.float32)
for a, v in LET + [CAM['valores']]:
    x, y = v['x'], v['y']
    h, w = a.shape[:2]
    reg = title[y:y + h, x:x + w]
    reg[..., :3] = reg[..., :3] * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]
    reg[..., 3:] = np.maximum(reg[..., 3:], a[..., 3:])
BLOOM = np.asarray(Image.fromarray((title[..., :3] * title[..., 3:] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26))).astype(np.float32) / 255
TITLE_A = title[..., 3]
_a, _v = CAM['valores']
MV = np.zeros((H, W), np.float32)
MV[_v['y']:_v['y'] + _a.shape[0], _v['x']:_v['x'] + _a.shape[1]] = _a[..., 3]

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
BG_GLOW = np.clip(1 - np.sqrt(((xx - W / 2) / 1100) ** 2 + ((yy - 560) / 620) ** 2), 0, 1) ** 2
GOLD_GLOW = (np.clip(1 - np.sqrt(((xx - W / 2) / 1000) ** 2 + ((yy - 500) / 330) ** 2), 0, 1) ** 1.8)[..., None] * np.array([.94, .71, .27])
VIG = np.clip(1.25 - np.sqrt(((xx / W - .5) * 1.2) ** 2 + (yy / H - .45) ** 2) * 1.25, .3, 1)[..., None]
img_ = lambda n: np.asarray(Image.open(os.path.join(D, n)).convert('RGB')).astype(np.float32) / 255
FUNDO = img_('fundo.png')
FEIXES = (np.asarray(Image.open(os.path.join(D, 'feixes.png'))).astype(np.float32) / 255)[..., None] * np.array([1, .9, .74])
NEV = img_('nevoa.jpg') * np.array([.85, .9, 1.0])            # névoa levemente azulada
NEV = np.concatenate([NEV, NEV[:, :W]], 1)                     # para fatiar com volta
NEV_M = np.clip(np.arange(NEV.shape[0])[:, None, None] / NEV.shape[0], 0, 1)
FLARE = img_('flare.jpg')
FY = L['flare_y']
FLARE_M = np.clip(1 - np.abs(np.arange(W) - W / 2) / 1150, 0, 1)[None, :, None] ** .8
GRAO = [np.random.default_rng(k).normal(0, .02, (H, W, 1)).astype(np.float32) for k in range(4)]
FLARE = np.roll(FLARE, 270, axis=1)                             # estrela do flare no centro
FLARE[:, :270] = FLARE[:, 270:540][:, ::-1]                    # sem emenda na volta
# fundo fixo pré-composto (o que só "respira" vira um ganho por quadro)
BASE = FUNDO + BG_GLOW[..., None] * np.array([.07, .10, .19])
BASE = 1 - (1 - BASE) * (1 - FEIXES * .16)
BASE = 1 - (1 - BASE) * (1 - GOLD_GLOW * .22)
BASE = (BASE * VIG).astype(np.float32)
NEV = (NEV * .32).astype(np.float32)
NEV_M = (NEV_M * VIG[H - NEV.shape[0]:]).astype(np.float32)
FLARE = (FLARE * FLARE_M).astype(np.float32)
BLOOM = BLOOM.astype(np.float32)

# partículas (poeira dourada) — trajetórias periódicas em 60 s, então o loop não tem emenda
rng = np.random.default_rng(28)
N = 70
P = dict(x0=rng.uniform(0, W, N), y0=rng.uniform(0, H + 200, N), k=rng.choice([1, 2], N),
         amp=rng.uniform(10, 40, N), m=rng.choice([1, 2, 3], N), ph=rng.uniform(0, 2 * math.pi, N),
         r=rng.choice([2, 3, 4, 5, 7], N, p=[.3, .3, .2, .12, .08]), a=rng.uniform(.15, .55, N),
         tw=rng.choice([2, 3, 4, 5], N), cor=rng.choice([0, 1], N, p=[.7, .3]))
SPR = {}
for r in (2, 3, 4, 5, 7):
    s = r * 4 + 1
    g = np.mgrid[0:s, 0:s].astype(np.float32) - s // 2
    SPR[r] = np.exp(-(g[0] ** 2 + g[1] ** 2) / (2 * (r * .8) ** 2))
COR = [np.array([1.0, .86, .6]), np.array([.95, .95, 1.0])]


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def bump(t, c, w):
    """sino suave centrado em c com largura w."""
    return math.exp(-((t - c) / w) ** 2)


def over(img, a, x, y, op=1.0, extra_glow=None, glow_op=0.0):
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0 or op <= 0:
        return
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]
    if extra_glow is not None and glow_op > 0:
        g = extra_glow[y0 - y:y1 - y, x0 - x:x1 - x]
        img[y0:y1, x0:x1] = 1 - (1 - img[y0:y1, x0:x1]) * (1 - g[..., :3] * g[..., 3:] * glow_op)
    m = s[..., 3:] * op
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + s[..., :3] * m


def particulas(img, t, fade=1.0):
    period = H + 200
    for i in range(N):
        y = (P['y0'][i] - P['k'][i] * period * t / T_LOOP) % period - 100
        x = P['x0'][i] + P['amp'][i] * math.sin(2 * math.pi * P['m'][i] * t / T_LOOP + P['ph'][i])
        al = P['a'][i] * (.55 + .45 * math.sin(2 * math.pi * P['tw'][i] * t / T_LOOP + P['ph'][i])) * fade
        sp = SPR[P['r'][i]]
        s = sp.shape[0]
        xi, yi = int(x) - s // 2, int(y) - s // 2
        x0, y0, x1, y1 = max(xi, 0), max(yi, 0), min(xi + s, W), min(yi + s, H)
        if x1 <= x0 or y1 <= y0:
            continue
        k = sp[y0 - yi:y1 - yi, x0 - xi:x1 - xi, None] * al
        img[y0:y1, x0:x1] = 1 - (1 - img[y0:y1, x0:x1]) * (1 - k * COR[P['cor'][i]])


def brilho_passando(img, mask_a, prog, larg=160, forca=.85):
    """faixa de luz diagonal atravessando o que está em mask_a (prog 0..1)."""
    if prog <= 0 or prog >= 1:
        return
    cx = -300 + prog * (W + 600)
    band = np.clip(1 - np.abs((xx - cx) + (yy - 560) * .35) / larg, 0, 1) ** 2
    k = (band * mask_a)[..., None] * forca
    img[:] = 1 - (1 - img) * (1 - k * np.array([1, .97, .9]))


def quadro(t_loop, intro=None):
    """t_loop: tempo no loop (s). intro: tempo da intro (s) ou None."""
    img = np.zeros((H, W, 3), np.float32)
    breath = .5 + .5 * math.sin(2 * math.pi * 2 * t_loop / T_LOOP)
    vis = 1.0 if intro is None else ease((intro - .1) / 1.5)
    img += BASE * (np.float32(vis) * np.float32(.92 + .08 * breath))
    off = int((t_loop / T_LOOP) % 1 * 2 * W)
    nh = NEV.shape[0]
    img[H - nh:] = 1 - (1 - img[H - nh:]) * (1 - NEV[:, off:off + W] * NEV_M * np.float32(vis))
    particulas(img, t_loop, fade=1.0 if intro is None else ease((intro - 1.0) / 2.0))

    def env(a, b):          # opacidade de um elemento na intro
        return 1.0 if intro is None else ease((intro - a) / (b - a))

    # bloom do título
    bl = (.32 + .06 * breath) * (1.0 if intro is None else ease((intro - 1.2) / 2.2))
    img[:] = 1 - (1 - img) * (1 - BLOOM * np.float32(bl))

    for n in ('coroa', 'topo'):
        a, v = CAM[n]
        e = env(2.2, 3.0)
        over(img, a, v['x'], v['y'] + int(12 * (1 - e)), e)

    # ornamento: desenha do centro para fora
    a, v = CAM['ornamento']
    e = env(.2, 1.4)
    if e > 0:
        w = a.shape[1]
        keep = int(w * e / 2)
        cut = a.copy()
        cut[:, :max(w // 2 - keep, 0), 3] = 0
        cut[:, w // 2 + keep:, 3] = 0
        over(img, cut, v['x'], v['y'])

    # "Valores": revelado como escrita (esquerda → direita)
    a, v = CAM['valores']
    if intro is None:
        over(img, a, v['x'], v['y'])
    else:
        p = ease((intro - 1.4) / 1.3)
        if p > 0:
            w = a.shape[1]
            edge = p * (w + 120) - 60
            m = np.clip((edge - np.arange(w)) / 60, 0, 1)[None, :, None]
            cut = a.copy()
            cut[..., 3:] *= m
            over(img, cut, v['x'], v['y'])

    # INEGOCIÁVEIS letra a letra
    for i, ((a, v), g) in enumerate(zip(LET, LET_GLOW)):
        dy, op, glow, blur = 0.0, 1.0, 0.0, 0.0
        if intro is not None:
            p = ease((intro - (.5 + i * .09)) / .7)
            op, dy, blur = p, 40 * (1 - p), 16 * (1 - p)
            glow = .9 * bump(intro, .5 + i * .09 + .55, .35)
        else:
            w_ = bump(t_loop, 30 + i * .09, .28)           # a onda
            dy, glow = -16 * w_, .8 * w_
        src = a
        if blur > .5:
            src = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255
        over(img, src, v['x'], v['y'] + int(dy), op, g, glow)

    for n, (a0, b0) in (('versiculo', (2.5, 3.2)), ('logo_ipda', (2.9, 3.8))):
        a, v = CAM[n]
        e = env(a0, b0)
        over(img, a, v['x'], v['y'] + int(10 * (1 - e)), e)

    # luz atravessando o título
    if intro is not None:
        brilho_passando(img, TITLE_A, (intro - 3.4) / 1.2)
    else:
        for c in (15.0, 45.0):
            brilho_passando(img, TITLE_A, (t_loop - c) / 1.6)
        brilho_passando(img, MV, (t_loop - 52.0) / 1.8, larg=200, forca=.6)
    # flare dourado na linha do ornamento: respira e acende quando a luz passa no título
    fi = .45 + .1 * breath
    if intro is not None:
        fi = .45 * ease((intro - .6) / 1.2) + .9 * bump(intro, 3.9, .5)
    else:
        fi += .6 * (bump(t_loop, 15.8, .6) + bump(t_loop, 45.8, .6))
    sx = int(80 * math.sin(2 * math.pi * t_loop / T_LOOP))
    fl = np.roll(FLARE, sx, axis=1)
    y0 = FY - FLARE.shape[0] // 2
    img[y0:y0 + FLARE.shape[0]] = 1 - (1 - img[y0:y0 + FLARE.shape[0]]) * (1 - np.clip(fl * np.float32(fi), 0, 1))
    img += GRAO[int(t_loop * FPS) % 4]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def encoder():
    ff = os.environ.get('FFMPEG', 'ffmpeg')
    nv = os.environ.get('FFMPEG') is not None
    vc = ['-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '18', '-b:v', '0'] if nv else ['-c:v', 'libx264', '-crf', '18', '-preset', 'medium']
    return subprocess.Popen([ff, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                             '-i', '-', *vc, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)


if MODO.startswith('quadro:'):
    Image.fromarray(quadro(float(MODO.split(':')[1]))).save(OUT)
    sys.exit()
if MODO.startswith('introquadro:'):
    Image.fromarray(quadro(0.0, float(MODO.split(':')[1]))).save(OUT)
    sys.exit()

n = int((T_INTRO if MODO == 'intro' else T_LOOP) * FPS)
p = encoder()
for f in range(n):
    t = f / FPS
    fr = quadro(t - T_INTRO + T_LOOP if MODO == 'intro' else t, t if MODO == 'intro' else None)
    p.stdin.write(fr.tobytes())
    if f % FPS == 0:
        print(f'{MODO}: {f * 100 // n}%', flush=True)
p.stdin.close()
p.wait()
print('pronto', OUT, flush=True)
