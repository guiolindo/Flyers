# Flyer EXPANSÃO CAMP 2026 — v6 (com a foto da Carla + versão WhatsApp 1080x1080). Base: v5 (lettering de verdade: foto dentro dos números, letras com rotação própria, pincel, etiquetas, barra de 3 dias) "a noite no sítio" (direção: docs/direcao-arte/2026-11-29-expansao-camp-v4.md). Base: v3 (direção pelas referências do repositório):
# fundo = fotos do próprio retiro em duotom (louvor/oração, só grupo) + "CAMP" gigante vazado,
# preletores com nome junto da cabeça, data como CARIMBO de borracha (lettering), sem inscrições.
# uso: python3 camp/compor_camp_v2.py story|feed pasta_saida   → camadas 1..5 + final
import json
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FMT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
S = 2
W1, H1 = {'story': (1080, 1920), 'feed': (1080, 1350), 'whats': (1080, 1080)}[FMT]
W, H = W1 * S, H1 * S
F = '/root/.local/share/fonts/'
C = 'assets/camp/'
PK = 'assets/packs/'
R = C + '03_fotos_retiros_anteriores/'
P = C + '04_preletores/novas/'
LAR, FER, CRE, NAV, PRE = (226, 99, 42), (200, 80, 30), (246, 236, 220), (29, 42, 56), (11, 13, 16)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rng = np.random.default_rng(456)
ST = FMT == 'story'
WA = FMT == 'whats'
CARLA = P + 'carla_recorte_final.png'

if ST:
    L = dict(logo_y=125, logo_w=580, glow=(540, 860), base=1280, stamp_y=1190, stamp_s=.9, loc_y=1500, foot_y=1700)
    PEOPLE = [  # chave, arquivo, largura, x_centro, base, rótulo, nome
        ('carla', CARLA, 255, 955, 1230, 'dinâmicas', 'CARLA'),
        ('jose', P + 'pr_jose_fernandes_recorte.png', 390, 170, 1210, 'palestra', 'PR. JOSÉ FERNANDES'),
        ('marcos', P + 'marcos_vinicius_recorte.png', 390, 770, 1230, 'dinâmicas', 'MARCOS VINÍCIUS'),
        ('mardem', P + 'pb_mardem_santana_recorte.png', 590, 480, 1280, 'pregação', 'PB. MARDEM SANTANA'),
    ]
elif WA:
    L = dict(glow=(540, 470))
    PEOPLE = [
        ('carla', CARLA, 175, 945, 720, 'dinâmicas', 'CARLA'),
        ('jose', P + 'pr_jose_fernandes_recorte.png', 245, 150, 720, 'palestra', 'PR. JOSÉ FERNANDES'),
        ('marcos', P + 'marcos_vinicius_recorte.png', 245, 745, 730, 'dinâmicas', 'MARCOS VINÍCIUS'),
        ('mardem', P + 'pb_mardem_santana_recorte.png', 345, 455, 760, 'pregação', 'PB. MARDEM SANTANA'),
    ]
else:
    L = dict(logo_y=55, logo_w=420, glow=(540, 600), base=920, stamp_y=840, stamp_s=.66, loc_y=1080, foot_y=1250)
    PEOPLE = [
        ('carla', CARLA, 190, 960, 875, 'dinâmicas', 'CARLA'),
        ('jose', P + 'pr_jose_fernandes_recorte.png', 290, 165, 850, 'palestra', 'PR. JOSÉ FERNANDES'),
        ('marcos', P + 'marcos_vinicius_recorte.png', 290, 775, 865, 'dinâmicas', 'MARCOS VINÍCIUS'),
        ('mardem', P + 'pb_mardem_santana_recorte.png', 430, 480, 920, 'pregação', 'PB. MARDEM SANTANA'),
    ]


def s(v):
    return int(round(v * S))


def font(n, size, var=None):
    f = ImageFont.truetype(F + n, s(size))
    if var:
        f.set_variation_by_name(var)
    return f


def f32(im):
    return np.asarray(im.convert('RGB')).astype(np.float32) / 255


def cover(path, w, h, ox=.5, oy=.5):
    im = Image.open(path).convert('RGB')
    k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = int((im.width - w) * ox), int((im.height - h) * oy)
    return im.crop((x, y, x + w, y + h))


def radial(cx, cy, rx, ry, p=1.6):
    return np.clip(1 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1) ** p


def screen(a, b, op=1.0):
    return 1 - (1 - a) * (1 - np.clip(b, 0, 1) * op)


def rgba(arr_rgb, alpha):
    return Image.fromarray((np.dstack([np.clip(arr_rgb, 0, 1), np.clip(alpha, 0, 1)]) * 255).astype(np.uint8), 'RGBA')


def save(im, name):
    im.resize((W1, H1), Image.LANCZOS).save(os.path.join(OUT, name + '.png'))
    return im


def pad_shadow(layer, im, x, y, blur, op, dx=0, dy=0):
    p = blur * 3
    al = Image.new('L', (im.width + 2 * p, im.height + 2 * p), 0)
    al.paste(im.split()[3], (p, p))
    sh = Image.new('RGBA', al.size, PRE + (0,))
    sh.putalpha(al.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op)))
    layer.alpha_composite(sh, (x - p + dx, y - p + dy))


def silhouette(w):
    """silhueta feminina vetorial (cabeça, cabelo longo, ombros) para a preletora ainda sem foto."""
    k = 4                                                  # desenha grande e reduz (borda suave)
    W_, H_ = w * k, int(w * 1.25) * k
    m = Image.new('L', (W_, H_), 0)
    d = ImageDraw.Draw(m)
    cx = W_ / 2
    t = np.linspace(0, math.pi, 60)
    # ombros/tronco: curva suave do pescoço até as bordas
    sh = [(cx - W_ * .14, H_ * .58)]
    for u in np.linspace(0, 1, 40):
        sh.append((cx - W_ * .14 - W_ * .34 * math.sin(u * math.pi / 2), H_ * .58 + H_ * .2 * (1 - math.cos(u * math.pi / 2)) ** .7))
    sh += [(cx - W_ * .5, H_), (cx + W_ * .5, H_)]
    for u in np.linspace(1, 0, 40):
        sh.append((cx + W_ * .14 + W_ * .34 * math.sin(u * math.pi / 2), H_ * .58 + H_ * .2 * (1 - math.cos(u * math.pi / 2)) ** .7))
    d.polygon(sh, fill=255)
    d.rectangle([cx - W_ * .085, H_ * .42, cx + W_ * .085, H_ * .62], fill=255)        # pescoço
    # cabelo longo: arco em cima + laterais caindo até os ombros
    hair = [(cx + W_ * .21 * math.cos(a_), H_ * .3 - H_ * .2 * math.sin(a_)) for a_ in t]
    hair += [(cx - W_ * .24, H_ * .45), (cx - W_ * .26, H_ * .64), (cx - W_ * .16, H_ * .68),
             (cx + W_ * .16, H_ * .68), (cx + W_ * .26, H_ * .64), (cx + W_ * .24, H_ * .45)]
    d.polygon(hair, fill=255)
    d.ellipse([cx - W_ * .16, H_ * .16, cx + W_ * .16, H_ * .5], fill=255)            # rosto/cabeça
    m = m.resize((w, H_ // k), Image.LANCZOS)
    a = np.asarray(m).astype(np.float32) / 255
    h = a.shape[0]
    col = np.ones(a.shape + (3,)) * np.array([44, 58, 78]) / 255 * (1 - .45 * np.linspace(0, 1, h)[:, None, None])
    return rgba(col, a)



# ================= 1. FUNDO: retiro em duotom =================
def duo(path, w, h, ox=.5, oy=.5, contrast=1.35):
    a = f32(cover(path, w, h, ox, oy))
    Lm = np.clip(((a * [.3, .59, .11]).sum(-1, keepdims=True) - .5) * contrast + .5, 0, 1)
    return np.array(PRE) / 255 * (1 - Lm) + (np.array(NAV) / 255 * .35 + np.array(FER) / 255 * .65) * Lm


bg = np.ones((H, W, 3), np.float32) * np.array(PRE) / 255
# (1) o lugar: morros do sítio (aéreo Tito), noite azul-marinho, no terço de cima
TOPH = int(H * (.46 if ST else .5))
site = f32(cover(C + '01_sitio_panoramicas/recorte_vertical_D1.jpg', W, TOPH, oy=0))
Ls = np.clip(((site * [.3, .59, .11]).sum(-1, keepdims=True) - .5) * 1.2 + .5, 0, 1)
night = np.array(PRE) / 255 * (1 - Ls) + np.array([70, 92, 120]) / 255 * Ls          # azul-noite
t = np.linspace(0, 1, TOPH)[:, None, None]
bg[:TOPH] = bg[:TOPH] * (1 - (1 - t) ** .8 * .75) + night * (1 - t) ** .8 * .75
# (2) a reunião: louvor dos retiros (Guilherme), na metade de baixo, em duotom quente
BOT0 = int(H * (.5 if ST else .45))
bh = H - BOT0
ph = f32(cover(R + 'y234.jpg', W, bh, .5, .4))
phd = ph
Lc = np.clip(((ph * [.3, .59, .11]).sum(-1, keepdims=True) - .42) * 2.0 + .42, 0, 1) ** 1.2
Lc = Lc * np.clip((np.linspace(0, 1, bh)[:, None, None] - .28) / .35, 0, 1) ** .8   # some a parede: só a contraluz das mãos
crowd = np.array(PRE) / 255 * (1 - Lc) + np.array([255, 150, 80]) / 255 * Lc        # contraluz quente: mãos em silhueta
tt = np.linspace(0, 1, bh)[:, None, None]
m = np.clip(np.sin(np.clip((tt - .02) / .98, 0, 1) * math.pi * .62) * 1.15, 0, 1) * .9
bg[BOT0:] = bg[BOT0:] * (1 - m) + crowd * m
# (3) luz quente vindo de baixo (o culto da noite) — única fonte de luz da cena
warm = np.array([1.0, .45, .14])
bg = screen(bg, radial(W / 2, H * 1.02, W * .95, H * .5, 1.9)[..., None] * warm, .4)
bg = screen(bg, radial(s(L['glow'][0]), s(L['glow'][1]), s(700), s(560), 1.8)[..., None] * warm, .45)   # atrás dos preletores
# retícula + papel + vinheta + grão (acabamento de impresso)
cell = s(7)
dots = (np.hypot((xx % cell) - cell / 2, (yy % cell) - cell / 2) < cell * .3 * np.clip(yy / H * 1.4, 0, 1))[..., None]
bg = np.where(dots, bg * .84, bg)
paper = f32(cover(PK + 'Texturas/Resource Boy - Crumpled Paper Textures/69.jpg', W, H)).mean(-1, keepdims=True)
bg = bg * (.86 + .28 * paper)
bg *= np.clip(1.25 - np.sqrt(((xx / W - .5) * 1.1) ** 2 + (yy / H - .45) ** 2) * 1.2, .35, 1)[..., None]
bg = np.clip(bg + rng.normal(0, .018, (H, W, 1)).astype(np.float32), 0, 1)
fundo = rgba(bg, np.ones((H, W)))
save(fundo, '1_fundo')

# ================= 2. PESSOAS (com nome junto da cabeça) =================
def grade_person(rgb, al):
    """Tratamento de cor por pessoa, para as 4 fotos viverem na mesma cena:
    1) balanço de branco: neutraliza a dominante da foto original (cinza médio dos tons médios);
    2) exposição: normaliza o brilho médio do rosto/corpo para o mesmo valor em todos;
    3) contraste em curva S + ponto de preto comum (pretos não ficam lavados);
    4) cores fora da paleta perdem saturação (terno azul elétrico, rosa da roupa);
    5) split-tone da cena: sombras azul-noite, altas luzes âmbar (mesma luz do fundo)."""
    m = al > .6
    px = rgb[m]
    Lp = px.mean(-1)
    mid = px[(Lp > .25) & (Lp < .75)]
    ref = mid.mean(0) if len(mid) > 100 else px.mean(0)
    rgb = rgb * (ref.mean() / np.maximum(ref, 1e-3))[None, None, :]            # 1
    Lm = (rgb[m] * [.3, .59, .11]).sum(-1)
    rgb = rgb * (.44 / max(np.median(Lm), 1e-3))                                # 2
    lo, hi = np.percentile((rgb[m] * [.3, .59, .11]).sum(-1), [1.5, 99.3])
    rgb = np.clip((rgb - lo) / max(hi - lo, 1e-3), 0, 1)                        # 3
    rgb = rgb * .96 + .015
    rgb = np.clip(rgb + .12 * np.sin(rgb * 2 * math.pi - math.pi) * -.5 * 0 + (rgb - .5) * .08, 0, 1)
    L = (rgb * [.3, .59, .11]).sum(-1, keepdims=True)
    mx, mn = rgb.max(-1, keepdims=True), rgb.min(-1, keepdims=True)
    sat = (mx - mn) / np.maximum(mx, 1e-3)
    blue = np.clip((rgb[..., 2:3] - rgb[..., 0:1]) * 3, 0, 1)
    pink = np.clip((rgb[..., 0:1] - rgb[..., 1:2]) * 3, 0, 1) * np.clip((rgb[..., 2:3] - rgb[..., 1:2]) * 4, 0, 1)
    skin = np.clip((rgb[..., 0:1] - rgb[..., 1:2]) * 6, 0, 1) * np.clip((rgb[..., 1:2] - rgb[..., 2:3]) * 6, 0, 1)
    desat = np.clip(.05 + .5 * blue + .4 * pink, 0, .7) * (1 - skin)            # 4 (pele protegida)
    rgb = L + (rgb - L) * (1 - desat)
    shadows = np.clip(1 - L / .45, 0, 1)
    highs = np.clip((L - .55) / .45, 0, 1)
    tone = 1 - skin * .7                                                         # split-tone quase não toca a pele
    rgb = rgb + shadows * np.array([-.02, .0, .03]) * tone + highs * np.array([.025, .01, -.02]) * tone   # 5
    rgb = np.clip(rgb * np.array([1.01, 1.0, .985]), 0, 1)
    # 6) pele natural: leva a saturação média da pele de cada pessoa ao mesmo valor (evita "amarelo Simpson")
    mx, mn = rgb.max(-1, keepdims=True), rgb.min(-1, keepdims=True)
    satp = ((mx - mn) / np.maximum(mx, 1e-3))[..., 0]
    sk = (skin[..., 0] > .5) & (al > .8)
    if sk.sum() > 200:
        k = np.clip(.36 / max(np.median(satp[sk]), 1e-3), .6, 1.0)
        L2 = (rgb * [.3, .59, .11]).sum(-1, keepdims=True)
        rgb = L2 + (rgb - L2) * (1 - skin * (1 - k))
        # matiz: tira o excesso de amarelo (puxa de volta para o vermelho-terra natural)
        rgb[..., 1:2] -= skin * .012
    return np.clip(rgb, 0, 1)


pes = Image.new('RGBA', (W, H), (0, 0, 0, 0))
tags = []
for key, path, w, xc, base, lab, nome in PEOPLE:
    w, xc, base = s(w), s(xc), s(base)
    im = silhouette(w) if path is None else Image.open(path).convert('RGBA')
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    if path is not None:
        rgb = grade_person(rgb, al)
    A = Image.fromarray((al * 255).astype(np.uint8))
    inner = np.asarray(A.filter(ImageFilter.MinFilter(s(5) | 1)).filter(ImageFilter.GaussianBlur(s(4)))).astype(np.float32) / 255
    ed = np.clip(al - inner, 0, 1)[..., None] * np.clip(1 - np.arange(al.shape[0]) / (al.shape[0] * .8), 0, 1)[:, None, None]
    rgb = np.clip(rgb + ed * np.array(LAR) / 255 * (1.1 if path is None else .5), 0, 1)
    if path is not None:   # luz quente de baixo, como a do culto (multiplicativa: aquece sem lavar)
        up = np.clip(np.arange(al.shape[0]) / al.shape[0], 0, 1)[:, None, None] ** 1.4
        rgb = np.clip(rgb * (1 + up * np.array([.06, .01, -.04])) + up * np.array([.03, .01, 0]), 0, 1)
    x, y = xc - w // 2, base - im.height
    h_, w_ = al.shape
    # (1) profundidade: fileira de trás um pouco mais escura e com névoa azul-noite
    if key != 'mardem':
        rgb = rgb * .9 + np.array([.05, .06, .09]) * .1
    # (2) light wrap: a luz do fundo vaza sobre a borda da pessoa
    y0c, x0c = max(y, 0), max(x, 0)
    bgc = np.zeros((h_, w_, 3), np.float32)
    sub = bg[y0c:y0c + h_ - (y0c - y), x0c:x0c + w_ - (x0c - x)]
    bgc[y0c - y:y0c - y + sub.shape[0], x0c - x:x0c - x + sub.shape[1]] = sub
    bgb = np.asarray(Image.fromarray((bgc * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s(14)))).astype(np.float32) / 255
    wrap = np.clip(1 - np.asarray(A.filter(ImageFilter.MinFilter((s(9) // 2) * 2 + 1)).filter(ImageFilter.GaussianBlur(s(10)))).astype(np.float32) / 255, 0, 1)[..., None] * al[..., None]
    rgb = rgb * (1 - wrap * .3) + (1 - (1 - rgb) * (1 - bgb)) * wrap * .3
    # (4) o mesmo grão do fundo
    rgb = np.clip(rgb + rng.normal(0, .018, (h_, w_, 1)).astype(np.float32), 0, 1)
    ys = y + np.arange(al.shape[0])
    kf = 1.0 if ST else .6
    al = al * np.clip((base - s(60 * kf) - ys) / s(230 * kf), 0, 1)[:, None]
    im = rgba(rgb, al)
    pad_shadow(pes, im, x, y, s(18), .6, s(-10), s(8))
    pes.alpha_composite(im, (x, y))
    top = y + int(np.nonzero(al.max(1) > .5)[0].min())
    tags.append((key, xc, top, lab, nome))
# (3) névoa quente na base dos corpos: as pessoas saem da multidão
fog = f32(cover(PK + 'Fumaça, névoa e poeira/Resource Boy - Fog Textures/104.jpg', W, s(420 if ST else 300), oy=.75))
fl = fog.mean(-1)
bases = [s(b) for _, _, _, _, b, _, _ in PEOPLE]
fy = int(np.mean(bases)) - s(300 if ST else 210)
fa = np.zeros((H, W), np.float32)
hh = min(fl.shape[0], H - fy)
vf = np.sin(np.linspace(0, math.pi, fl.shape[0]))[:hh, None] ** 1.2
fa[fy:fy + hh] = np.clip(fl[:hh] * 1.6, 0, 1) * vf * .55
haze = rgba(np.ones((H, W, 3)) * np.array([1.0, .6, .32]) * .55, fa)
pes.alpha_composite(haze)
save(pes, '2_pessoas')

# ======================================================================
# v3: título em lettering ilustrado + detalhes
# ======================================================================
if ST:
    G = dict(rule_y=135, logo_y=168, logo_w=560, dig_top=1050, dig_s=225,
             loc_gap=20, foot_gap=96, side=(880, 1500))
elif WA:
    G = dict(rule_y=26, logo_y=48, logo_w=330, dig_top=595, dig_s=128,
             loc_gap=6, foot_gap=54, side=(0, 0))
else:
    G = dict(rule_y=46, logo_y=74, logo_w=390, dig_top=755, dig_s=160,
             loc_gap=14, foot_gap=72, side=(640, 1100))
k1 = 1.0 if ST else (.62 if WA else .72)                                   # escala de detalhes


def bez(p0, p1, p2, n=50):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


# ================= 3. TÍTULO: lettering =================
tit = Image.new('RGBA', (W, H), (0, 0, 0, 0))
fd = font('Anton-Regular.ttf', G['dig_s'] * 1.3)
d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
digs, rots, offs = '456', (-4, 3, -2), (10, -14, 6)
gap = s(G['dig_s'] * .3)
wsd = [d0.textlength(c, font=fd) for c in digs]
x = (W - sum(wsd) - 2 * gap) / 2
ty = s(G['dig_top'])
M = np.zeros((H, W), np.float32)                 # máscara de todos os números
M5 = np.zeros((H, W), np.float32)                # o "5" (letra de destaque)
boxes = []
for i, (c, cw) in enumerate(zip(digs, wsd)):
    g = Image.new('L', (W, H), 0)
    ImageDraw.Draw(g).text((x, ty + s(offs[i] * k1)), c, font=fd, fill=255)
    bb = g.getbbox()
    g = g.rotate(rots[i], center=((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2), resample=Image.BICUBIC)
    ga = np.asarray(g).astype(np.float32) / 255
    M = np.maximum(M, ga)
    if c == '5':
        M5 = ga
    boxes.append(g.getbbox())
    x += cw + gap
dtop = min(b[1] for b in boxes)
dbot = max(b[3] for b in boxes)
# sombra suave da peça inteira
shd = Image.fromarray((M * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s(16 * k1)))
sl = Image.new('RGBA', (W, H), PRE + (0,))
sl.putalpha(shd.point(lambda v: int(v * .85)))
tit.alpha_composite(sl, (s(6 * k1), s(14 * k1)))
# (a) foto do louvor DENTRO do "4" e do "6" (máscara de recorte, duotom creme com retícula)
ph = f32(cover(R + 'y43.jpg', W, int(dbot - dtop) + s(20), .5, .3))
Lp = np.clip(((ph * [.3, .59, .11]).sum(-1, keepdims=True) - .45) * 1.6 + .5, 0, 1)
inside = np.array([214, 96, 44]) / 255 * (1 - Lp) * .85 + np.array(CRE) / 255 * (.25 + .75 * Lp) * (.6 + .4 * Lp)
cellp = s(6)
yyp, xxp = np.mgrid[0:inside.shape[0], 0:W].astype(np.float32)
dotp = (np.hypot((xxp % cellp) - cellp / 2, (yyp % cellp) - cellp / 2) < cellp * .5 * (1 - Lp[..., 0]) ** .7)[..., None]
inside = np.where(dotp, inside * .86, inside)
full = np.zeros((H, W, 3), np.float32)
full[dtop - s(10):dtop - s(10) + inside.shape[0]] = inside[:H - (dtop - s(10))]
Mo = np.clip(M - M5, 0, 1)
Mo_i = np.asarray(Image.fromarray((Mo * 255).astype(np.uint8)).filter(ImageFilter.MinFilter((s(6 * k1) // 2) * 2 + 1))).astype(np.float32) / 255
tit.alpha_composite(rgba(np.ones((H, W, 3)) * np.array(CRE) / 255, Mo))
tit.alpha_composite(rgba(full, Mo_i))
# (b) o "5" chapado em laranja (letra de destaque, como o "E" de IDEN)
tex = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/016.jpg', W, H)).mean(-1)
tit.alpha_composite(rgba(np.ones((H, W, 3)) * np.array(LAR) / 255 * (1 - tex[..., None] * .12), M5))
# (c) contorno creme fino deslocado (eco gráfico, como as caixas de Obreiros)
Mi = Image.fromarray((M * 255).astype(np.uint8))
ring = np.clip(np.asarray(Mi.filter(ImageFilter.MaxFilter((s(5 * k1) // 2) * 2 + 1))).astype(np.float32) - np.asarray(Mi).astype(np.float32), 0, 255) / 255
ring = np.roll(np.roll(ring, s(12 * k1), 0), s(-12 * k1), 1) * (1 - M)
tit.alpha_composite(rgba(np.ones((H, W, 3)) * np.array(CRE) / 255, ring * .85))
# (d) pontos laranja entre os números
dt = ImageDraw.Draw(tit)
for i in range(2):
    cx_ = (boxes[i][2] + boxes[i + 1][0]) / 2
    cy_ = (dtop + dbot) / 2
    rr = s(G['dig_s'] * .075)
    dt.ellipse([cx_ - rr, cy_ - rr, cx_ + rr, cy_ + rr], fill=LAR + (255,))
# (e) "DEZEMBRO" em pincel cruzando a base dos números, com risco de pincel embaixo
fb_ = font('Storm Gust.ttf', 112 * k1)
tz = 'DEZEMBRO'
bz = d0.textbbox((0, 0), tz, font=fb_)
zl = Image.new('RGBA', (bz[2] + s(80), bz[3] + s(120)), (0, 0, 0, 0))
dz = ImageDraw.Draw(zl)
dz.text((s(40), s(20)), tz, font=fb_, fill=CRE + (255,))
sw = [(s(60), bz[3] + s(52)), (zl.width * .45, bz[3] + s(70)), (zl.width - s(30), bz[3] + s(38))]
dz.line(bez(*sw), fill=LAR + (255,), width=s(9 * k1), joint='curve')
zl = zl.rotate(6, expand=True, resample=Image.BICUBIC)
zx, zy = int((W - zl.width) / 2 + s(30 * k1)), int(dbot - zl.height * .3)
pad_shadow(tit, zl, zx, zy, s(10), .8, s(4), s(8))
tit.alpha_composite(zl, (zx, zy))
# (f) barra de 3 dias (como a barra de carregamento de "Identidade": o retiro são 3 dias)
fdi = font('Inter.ttf', 20 * k1, 'ExtraBold')
days = ('SEXTA', 'SÁBADO', 'DOMINGO')
segw = s(190 * k1)
bh_ = s(46 * k1)
bx0 = (W - 3 * segw) / 2
by0 = zy + zl.height - s((48 if ST else (80 if WA else 58)) * k1)
dt.rounded_rectangle([bx0 - s(6), by0 - s(6), bx0 + 3 * segw + s(6), by0 + bh_ + s(6)], bh_, outline=LAR + (255,), width=max(2, s(2.5)))
for i, dname in enumerate(days):
    x0_ = bx0 + i * segw
    fill = LAR if i == 0 else None
    r_ = [x0_ + s(3), by0, x0_ + segw - s(3), by0 + bh_]
    dt.rounded_rectangle(r_, bh_ // 2, fill=CRE + (26,))          # os 3 dias com o mesmo peso
    tw_ = dt.textlength(dname, font=fdi)
    dt.text((x0_ + (segw - tw_) / 2, by0 + (bh_ - s(24 * k1)) / 2), dname, font=fdi, fill=CRE + (255,))
TITLE_BOTTOM = (by0 + bh_ + s(8)) // S
save(tit, '3_titulo')

# ================= 4. INFORMAÇÕES =================
inf = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(inf)
# fio no topo
ft = font('Inter.ttf', 19 * k1 if ST else 16, 'Bold')
ry = s(G['rule_y'])
tl, tr = 'R E T I R O   J O V E M', '2 0 2 6'
wl, wr = d.textlength(tl, font=ft), d.textlength(tr, font=ft)
d.text((s(70), ry), tl, font=ft, fill=CRE + (230,))
d.text((W - s(70) - wr, ry), tr, font=ft, fill=CRE + (230,))
d.line([(s(70) + wl + s(22), ry + s(11 * k1)), (W - s(70) - wr - s(22), ry + s(11 * k1))], fill=LAR + (220,), width=max(1, s(1.5)))
d = ImageDraw.Draw(inf)
# rótulos: função num chip (como "Ministração:" de Obreiros) + nome com pesos misturados
fchip = font('Inter.ttf', 16 * k1 if ST else 14, 'ExtraBold')
f1n, f2n = font('Inter.ttf', 27 * k1 if ST else 22, 'ExtraBold'), font('Inter.ttf', 27 * k1 if ST else 22, 'Light')
for key, xc, top, lab, nome in tags:
    parts = nome.split(' ')
    first = ' '.join(parts[:2]) if parts[0].endswith('.') else parts[0]
    rest = nome[len(first):].strip()
    lab_t = lab.upper()
    cw_ = d.textlength(lab_t, font=fchip) + s(22)
    nw = d.textlength(first + ' ', font=f1n) + d.textlength(rest, font=f2n)
    bw = max(nw, cw_)
    ty_ = top - s(86 if ST else 70)
    x = min(max(xc - bw / 2, s(60)), W - s(60) - bw)
    d.rounded_rectangle([x, ty_, x + cw_, ty_ + s(30 * k1 if ST else 26)], s(6), fill=LAR + (255,))
    d.text((x + s(11), ty_ + s(5 * k1 if ST else 4)), lab_t, font=fchip, fill=PRE + (255,))
    ny = ty_ + s(38 * k1 if ST else 32)
    d.text((x, ny), first + ' ', font=f1n, fill=CRE + (255,))
    d.text((x + d.textlength(first + ' ', font=f1n), ny), rest, font=f2n, fill=CRE + (255,))
# local com pino
LY = s(TITLE_BOTTOM + G['loc_gap'])
fb = font('Inter.ttf', 25 * k1 if ST else 21, 'ExtraBold')
fr = font('Inter.ttf', 18 * k1 if ST else 15, 'SemiBold')
t1, t2 = 'SÍTIO RETIRO DAS PEDRAS', 'R A V E N A   ·   S A B A R Á  /  M G'
w1 = d.textlength(t1, font=fb)
pin = s(30 * k1)
x0 = (W - (w1 + pin + s(14))) / 2
cx_, cy_ = x0 + pin / 2, LY + s(14 * k1)
pr = pin * .38
d.ellipse([cx_ - pr, cy_ - pr, cx_ + pr, cy_ + pr], fill=LAR + (255,))
d.polygon([(cx_ - pr * .86, cy_ + pr * .5), (cx_ + pr * .86, cy_ + pr * .5), (cx_, cy_ + pr * 2.3)], fill=LAR + (255,))
d.ellipse([cx_ - pr * .4, cy_ - pr * .4, cx_ + pr * .4, cy_ + pr * .4], fill=PRE + (255,))
d.text((x0 + pin + s(14), LY), t1, font=fb, fill=CRE + (255,))
d.text(((W - d.textlength(t2, font=fr)) / 2, LY + s(40 * k1)), t2, font=fr, fill=LAR + (230,))
FOOT = TITLE_BOTTOM + G['loc_gap'] + G['foot_gap']
save(inf, '4_informacoes')

# ================= 5. LOGO + SELO + RODAPÉ =================
lg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
camp = Image.open(C + '02_logos/expansao_camp_nova_contagem_laranja.png').convert('RGBA')
camp = camp.crop(camp.getbbox())
lwid = s(G['logo_w'])
camp = camp.resize((lwid, round(camp.height * lwid / camp.width)), Image.LANCZOS)
pad_shadow(lg, camp, (W - lwid) // 2, s(G['logo_y']), s(16), .8, 0, s(12))
lg.alpha_composite(camp, ((W - lwid) // 2, s(G['logo_y'])))
LOGO_BOTTOM = (s(G['logo_y']) + camp.height) // S
# rodapé: expansão | IPDA | instagram
d = ImageDraw.Draw(lg)
ex = Image.open('assets/logo-expansao-oficial-branco.png').convert('RGBA')
ex = ex.resize((s(140 * k1 if ST else 120), round(ex.height * s(140 * k1 if ST else 120) / ex.width)), Image.LANCZOS)
ip = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ip = ip.resize((round(ip.width * s(48 * k1 if ST else 42) / ip.height), s(48 * k1 if ST else 42)), Image.LANCZOS)
fh = font('Inter.ttf', 18 * k1 if ST else 16, 'SemiBold')
hand = '@expansao_nova_contagem'
ic = s(22 * k1 if ST else 19)
tw = d.textlength(hand, font=fh)
total = ex.width + s(30) + ip.width + s(30) + ic + s(8) + tw
x = (W - total) / 2
fy = s(FOOT)
lg.alpha_composite(ex, (int(x), fy + (ip.height - ex.height) // 2))
x += ex.width + s(15)
d.line([(x, fy + s(8)), (x, fy + ip.height - s(8))], fill=CRE + (90,), width=s(1))
x += s(15)
lg.alpha_composite(ip, (int(x), fy))
x += ip.width + s(15)
d.line([(x, fy + s(8)), (x, fy + ip.height - s(8))], fill=CRE + (90,), width=s(1))
x += s(15)
iy = fy + (ip.height - ic) / 2                                  # ícone do Instagram desenhado
d.rounded_rectangle([x, iy, x + ic, iy + ic], ic * .3, outline=CRE + (220,), width=max(1, s(1.6)))
d.ellipse([x + ic * .28, iy + ic * .28, x + ic * .72, iy + ic * .72], outline=CRE + (220,), width=max(1, s(1.6)))
d.ellipse([x + ic * .74, iy + ic * .14, x + ic * .86, iy + ic * .26], fill=CRE + (220,))
x += ic + s(8)
d.text((x, fy + (ip.height - s(22)) // 2), hand, font=fh, fill=CRE + (210,))
save(lg, '5_logo')

final = fundo.copy()
for layer in (pes, tit, inf, lg):
    final.alpha_composite(layer)
final.convert('RGB').resize((W1, H1), Image.LANCZOS).save(os.path.join(OUT, f'expansao-camp-2026_{FMT}_{W1}x{H1}.png'))
tops = {k: t // S for k, _, t, _, _ in tags}
json.dump({'formato': FMT, 'tamanho': [W1, H1], 'pos_1x': G, 'logo_ate': LOGO_BOTTOM, 'topo_cabecas': tops,
           'data_topo': dtop // S, 'titulo_ate': TITLE_BOTTOM, 'rodape_y': FOOT,
           'ordem_camadas': ['1_fundo', '2_pessoas', '3_titulo', '4_informacoes', '5_logo']},
          open(os.path.join(OUT, 'layout.json'), 'w'), ensure_ascii=False, indent=1)
print('logo até', LOGO_BOTTOM, '| cabeças', tops, '| data', dtop // S, '-', TITLE_BOTTOM, '| rodapé', FOOT, '-', FOOT + 48, 'de', H1)
