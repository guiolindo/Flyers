# Flyer EXPANSÃO CAMP 2026 — v3 (detalhes + lettering ilustrado; direção em docs/direcao-arte/2026-11-29-expansao-camp-v3.md). Base: v2 (direção pelas referências do repositório):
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
W1, H1 = (1080, 1920) if FMT == 'story' else (1080, 1350)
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

if ST:
    L = dict(logo_y=125, logo_w=580, glow=(540, 860), base=1280, stamp_y=1190, stamp_s=.9, loc_y=1500, foot_y=1700)
    PEOPLE = [  # chave, arquivo, largura, x_centro, base, rótulo, nome
        ('carla', None, 290, 970, 1120, 'dinâmicas', 'CARLA'),
        ('jose', P + 'pr_jose_fernandes_recorte.png', 390, 170, 1210, 'palestra', 'PR. JOSÉ FERNANDES'),
        ('marcos', P + 'marcos_vinicius_recorte.png', 390, 770, 1230, 'dinâmicas', 'MARCOS VINÍCIUS'),
        ('mardem', P + 'pb_mardem_santana_recorte.png', 590, 480, 1280, 'pregação', 'PB. MARDEM SANTANA'),
    ]
else:
    L = dict(logo_y=55, logo_w=420, glow=(540, 600), base=920, stamp_y=840, stamp_s=.66, loc_y=1080, foot_y=1250)
    PEOPLE = [
        ('carla', None, 220, 975, 790, 'dinâmicas', 'CARLA'),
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
for path, y0, h, ox, op, mk in ((R + 'y43.jpg', .30, .55, .5, .75, 'mid'), (R + 'y234.jpg', .62, .45, .5, .8, 'bot'),
                                 (R + 'a44.jpg', 0, .4, .5, .5, 'top')):
    y0, h = int(H * y0), int(H * h)
    h = min(h, H - y0)
    ph = duo(path, W, h, ox)
    t = np.linspace(0, 1, h)[:, None, None]
    m = np.sin(t * math.pi) ** 1.2 if mk == 'mid' else (np.clip(t * 2.5, 0, 1) if mk == 'bot' else np.clip((1 - t) * 1.8, 0, 1) * .8)
    bg[y0:y0 + h] = bg[y0:y0 + h] * (1 - m * op) + ph * m * op
# logo "camp" repetido gigante e apagado (como o "expansão" repetido da referência Lâmpada)
cl = Image.open(C + '02_logos/expansao_camp_nova_contagem_original.png').convert('RGBA')
cl = cl.crop(cl.getbbox())
cw_ = int(W * 1.35)
cl = cl.resize((cw_, round(cl.height * cw_ / cl.width)), Image.LANCZOS)
ca = np.asarray(cl.split()[3]).astype(np.float32) / 255
gm = np.zeros((H, W), np.float32)
for k, yo in enumerate((.17, .47) if ST else (.12, .5)):
    y0, x0 = int(H * yo), -int(W * .17) + (k * 2 - 1) * s(70)
    hh = min(ca.shape[0], H - y0)
    gm[y0:y0 + hh, max(x0, 0):max(x0, 0) + min(W, cw_ + x0)] = np.maximum(gm[y0:y0 + hh, max(x0, 0):max(x0, 0) + min(W, cw_ + x0)], ca[:hh, -x0:-x0 + W] if x0 < 0 else ca[:hh, :W - x0])
bg = screen(bg, gm[..., None] * np.array(LAR) / 255, .08)
# luz quente atrás dos preletores + retícula + papel
gx, gy = s(L['glow'][0]), s(L['glow'][1])
bg = screen(bg, radial(gx, gy, s(760), s(620), 1.6)[..., None] * np.array([1, .48, .18]), .75)
cell = s(7)
dots = (np.hypot((xx % cell) - cell / 2, (yy % cell) - cell / 2) < cell * .32 * (1 - radial(gx, gy, s(900), s(800), 1.)))[..., None]
bg = np.where(dots, bg * .82, bg)
paper = f32(cover(PK + 'Texturas/Resource Boy - Crumpled Paper Textures/69.jpg', W, H)).mean(-1, keepdims=True)
bg = bg * (.86 + .28 * paper)
bg *= np.clip(1.25 - np.sqrt(((xx / W - .5) * 1.1) ** 2 + (yy / H - .45) ** 2) * 1.2, .35, 1)[..., None]
bg = np.clip(bg + rng.normal(0, .018, (H, W, 1)).astype(np.float32), 0, 1)
fundo = rgba(bg, np.ones((H, W)))
save(fundo, '1_fundo')

# ================= 2. PESSOAS (com nome junto da cabeça) =================
pes = Image.new('RGBA', (W, H), (0, 0, 0, 0))
tags = []
for key, path, w, xc, base, lab, nome in PEOPLE:
    w, xc, base = s(w), s(xc), s(base)
    im = silhouette(w) if path is None else Image.open(path).convert('RGBA')
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    if path is not None:
        Lum = rgb.mean(-1, keepdims=True)
        rgb = np.clip((rgb - .5) * 1.06 + .5, 0, 1) * rgb.dtype.type(.97)
        rgb = rgb * .88 + Lum * np.array([1.05, .9, .78]) * .12
    A = Image.fromarray((al * 255).astype(np.uint8))
    inner = np.asarray(A.filter(ImageFilter.MinFilter(s(5) | 1)).filter(ImageFilter.GaussianBlur(s(4)))).astype(np.float32) / 255
    ed = np.clip(al - inner, 0, 1)[..., None] * np.clip(1 - np.arange(al.shape[0]) / (al.shape[0] * .8), 0, 1)[:, None, None]
    rgb = np.clip(rgb + ed * np.array(LAR) / 255 * (1.1 if path is None else .65), 0, 1)
    x, y = xc - w // 2, base - im.height
    ys = y + np.arange(al.shape[0])
    kf = 1.0 if ST else .6
    al = al * np.clip((base - s(60 * kf) - ys) / s(230 * kf), 0, 1)[:, None]
    im = rgba(rgb, al)
    pad_shadow(pes, im, x, y, s(18), .6, s(-10), s(8))
    pes.alpha_composite(im, (x, y))
    top = y + int(np.nonzero(al.max(1) > .5)[0].min())
    tags.append((key, xc, top, lab, nome))
save(pes, '2_pessoas')

# ======================================================================
# v3: título em lettering ilustrado + detalhes
# ======================================================================
if ST:
    G = dict(rule_y=135, logo_y=168, logo_w=560, badge=(905, 455, 74), dig_top=1172, dig_s=225,
             loc_gap=26, foot_gap=104, side=(880, 1500))
else:
    G = dict(rule_y=46, logo_y=74, logo_w=390, badge=(925, 288, 56), dig_top=850, dig_s=160,
             loc_gap=18, foot_gap=80, side=(640, 1100))
k1 = 1.0 if ST else .72                                   # escala de detalhes


def star4(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        a = i * math.pi / 4 - math.pi / 2
        rr = r if i % 2 == 0 else r * .28
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def bez(p0, p1, p2, n=50):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


def tent(d, cx, by, w, col, lw):
    h = w * .72
    d.line([(cx - w / 2, by), (cx, by - h), (cx + w / 2, by)], fill=col, width=lw, joint='curve')
    d.line([(cx - w * .62, by), (cx + w * .62, by)], fill=col, width=lw)
    d.line([(cx, by - h), (cx - w * .14, by)], fill=col, width=max(1, lw // 2))
    d.line([(cx, by - h), (cx + w * .14, by)], fill=col, width=max(1, lw // 2))
    d.line([(cx, by - h), (cx - w * .1, by - h - w * .14)], fill=col, width=max(1, lw // 2))
    d.line([(cx, by - h), (cx + w * .1, by - h - w * .14)], fill=col, width=max(1, lw // 2))


# ================= 3. TÍTULO: data em lettering ilustrado =================
tit = Image.new('RGBA', (W, H), (0, 0, 0, 0))
fd = font('Anton-Regular.ttf', G['dig_s'])
d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
digs = '456'
gap = s(G['dig_s'] * .34)
wsd = [d0.textlength(c, font=fd) for c in digs]
total = sum(wsd) + 2 * gap
x = (W - total) / 2
ty = s(G['dig_top'])
M = Image.new('L', (W, H), 0)
dm = ImageDraw.Draw(M)
boxes = []
for c, cw in zip(digs, wsd):
    dm.text((x, ty), c, font=fd, fill=255)
    boxes.append(dm.textbbox((x, ty), c, font=fd))
    x += cw + gap
dtop = min(b[1] for b in boxes)
dbot = max(b[3] for b in boxes)
# (a) traço de montanhas atrás dos números + estrelas + lua
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
dl = ImageDraw.Draw(lay)
lw = max(2, s(2.6 * k1))
ridge = [(s(70), dtop + s(70 * k1))]
peaks = [(.13, 10), (.22, 50), (.3, -45), (.4, 40), (.52, -30), (.62, 40), (.72, -60), (.82, 45), (.9, 0)]
for px, py in peaks:
    ridge.append((W * px, dtop + s(py * k1)))
ridge.append((W - s(70), dtop + s(60 * k1)))
dl.line(ridge, fill=CRE + (210,), width=lw, joint='curve')
for i, (px, py) in enumerate(peaks):             # neve/sombra nos picos mais altos
    if py < -40:
        cx_, cy_ = W * px, dtop + s(py * k1)
        dl.line([(cx_ - s(26 * k1), cy_ + s(30 * k1)), (cx_ - s(8 * k1), cy_ + s(18 * k1)), (cx_ + s(6 * k1), cy_ + s(32 * k1)), (cx_ + s(22 * k1), cy_ + s(22 * k1))], fill=CRE + (160,), width=max(1, lw // 2))
for sx_, sy_, sr_, c_ in ((.1, -40, 11, CRE), (.17, -70, 7, LAR), (.86, -60, 10, LAR), (.93, -25, 7, CRE)):
    star4(dl, W * sx_, dtop + s(sy_ * k1), s(sr_ * k1), c_ + (230,))
mx, my, mr = W * .9, dtop + s(-275 * k1), s(26 * k1)      # lua crescente
# escurece levemente atrás da data para a leitura
dk = Image.new('L', (W, H), 0)
ImageDraw.Draw(dk).rounded_rectangle([s(40), dtop - s(150 * k1), W - s(40), dbot + s(170 * k1)], s(60), fill=150)
dk = dk.filter(ImageFilter.GaussianBlur(s(70 * k1)))
shade = Image.new('RGBA', (W, H), PRE + (0,))
shade.putalpha(dk)
tit.alpha_composite(shade)
tit.alpha_composite(lay)
# (b) extrusão 3D ferrugem
Ma = np.asarray(M).astype(np.float32) / 255
ext = np.zeros((H, W), np.float32)
E = s(16 * k1)
for kk in range(E, 0, -1):
    sh_ = np.roll(np.roll(Ma, kk, 0), int(kk * .55), 1)
    ext = np.maximum(ext, sh_ * (1 - kk / E * .35))
extr = rgba(np.ones((H, W, 3)) * np.array(FER) / 255 * ext[..., None] ** 0 * np.clip(.55 + .45 * ext[..., None], 0, 1), np.clip(ext - Ma, 0, 1))
tit.alpha_composite(extr)
# (c) face creme com degradê e desgaste
tex = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/016.jpg', W, H)).mean(-1)
grad = np.clip(1.03 - (yy - dtop) / max(dbot - dtop, 1) * .14, .86, 1.03)[..., None]
face = rgba(np.array(CRE) / 255 * grad * (1 - tex[..., None] * .1), Ma * (1 - .12 * tex))
tit.alpha_composite(face)
# (d) linha interna laranja (inline)
e1 = np.asarray(M.filter(ImageFilter.MinFilter((s(9 * k1) // 2) * 2 + 1))).astype(np.float32) / 255
e2 = np.asarray(M.filter(ImageFilter.MinFilter((s(14 * k1) // 2) * 2 + 1))).astype(np.float32) / 255
inl = np.clip(e1 - e2, 0, 1)
tit.alpha_composite(rgba(np.ones((H, W, 3)) * np.array(LAR) / 255, inl * .9))
# (e) estrelas no lugar dos pontos e barraca em cima do "5"
dt = ImageDraw.Draw(tit)
for i in range(2):
    cx_ = (boxes[i][2] + boxes[i + 1][0]) / 2
    cy_ = (dtop + dbot) / 2
    star4(dt, cx_ + s(4), cy_ + s(6), s(34 * k1), FER + (255,))
    star4(dt, cx_, cy_, s(34 * k1), LAR + (255,))
b5 = boxes[1]
tent(dt, (b5[0] + b5[2]) / 2 + s(6 * k1), b5[1] + s(4), s(96 * k1), CRE + (240,), max(2, s(3 * k1)))
# (f) "de dezembro" + floreio + dias
fi = font('InstrumentSerif-Italic.ttf', 70 * k1)
fi2 = font('InstrumentSerif-Italic.ttf', 70 * k1)
yd = dbot + s(22 * k1)
w_de, w_dz = dt.textlength('de ', font=fi), dt.textlength('dezembro', font=fi2)
x0 = (W - w_de - w_dz) / 2
dt.text((x0, yd), 'de ', font=fi, fill=LAR + (255,))
dt.text((x0 + w_de, yd), 'dezembro', font=fi2, fill=CRE + (255,))
sw_y = yd + s(82 * k1)
dt.line(bez((x0 + w_de - s(20), sw_y), (W / 2, sw_y + s(22 * k1)), (x0 + w_de + w_dz + s(40), sw_y - s(14 * k1))), fill=LAR + (230,), width=max(2, s(3 * k1)), joint='curve')
fdias = font('Inter.ttf', 21 * k1, 'Bold')
td = 'S E X T A   ·   S Á B A D O   ·   D O M I N G O'
dy_ = sw_y + s(24 * k1)
dt.text(((W - dt.textlength(td, font=fdias)) / 2, dy_), td, font=fdias, fill=CRE + (220,))
TITLE_BOTTOM = (dy_ + s(28 * k1)) // S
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
# marcas de canto
o, Lm_ = s(26), s(46 * k1)
for cx_, cy_, sx_, sy_ in ((o, o, 1, 1), (W - o, o, -1, 1), (o, H - o, 1, -1), (W - o, H - o, -1, -1)):
    d.line([(cx_, cy_ + sy_ * Lm_), (cx_, cy_), (cx_ + sx_ * Lm_, cy_)], fill=CRE + (150,), width=max(1, s(1.5)))
# textos verticais nas laterais
fv = font('Inter.ttf', 15 * k1, 'SemiBold')
vt = '  ·  '.join(['EXPANSÃO CAMP', 'NOVA CONTAGEM', 'RETIRO JOVEM', '4·5·6 DEZ'])
vt = ' '.join(vt)
tw = d.textlength(vt, font=fv)
strip = Image.new('RGBA', (int(tw) + s(10), s(30 * k1)), (0, 0, 0, 0))
ImageDraw.Draw(strip).text((s(4), 0), vt, font=fv, fill=CRE + (140,))
y_mid = s((G['side'][0] + G['side'][1]) / 2)
for side_x, ang in ((s(44 * k1), 90), (W - s(44 * k1) - strip.height, -90)):
    r_ = strip.rotate(ang, expand=True)
    inf.alpha_composite(r_, (int(side_x), int(y_mid - r_.height / 2)))
d = ImageDraw.Draw(inf)
# rótulos dos preletores + sublinhado à mão
fl_, fn_ = font('InstrumentSerif-Italic.ttf', 31 * k1 if ST else 26), font('Inter.ttf', 24 * k1 if ST else 20, 'ExtraBold')
for key, xc, top, lab, nome in tags:
    ty_ = top - s(80 if ST else 64)
    nw = d.textlength(nome, font=fn_)
    bw = max(nw, d.textlength(lab, font=fl_))
    x = min(max(xc - nw / 2, s(70)), W - s(70) - bw)
    d.text((x, ty_), lab, font=fl_, fill=LAR + (255,))
    ny = ty_ + s(33 if ST else 27)
    d.text((x, ny), nome, font=fn_, fill=CRE + (255,))
    uy = ny + s(32 if ST else 26)
    d.line(bez((x, uy), (x + nw * .5, uy + s(5)), (x + nw * .62, uy - s(2)), 20), fill=LAR + (220,), width=max(1, s(2)))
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
# selo redondo com texto girando (como "2K26 ›" do Flow)
bx, by_, br = s(G['badge'][0]), s(G['badge'][1]), s(G['badge'][2])
bd = Image.new('RGBA', (2 * br + s(20), 2 * br + s(20)), (0, 0, 0, 0))
db = ImageDraw.Draw(bd)
c0 = bd.width / 2
db.ellipse([c0 - br, c0 - br, c0 + br, c0 + br], fill=PRE + (235,), outline=LAR + (255,), width=max(2, s(2.5)))
db.ellipse([c0 - br * .68, c0 - br * .68, c0 + br * .68, c0 + br * .68], outline=CRE + (120,), width=max(1, s(1)))
fbt = font('Inter.ttf', 11.5 * k1 * (1.25 if ST else 1.25), 'Bold')
txt = 'EXPANSÃO CAMP • NOVA CONTAGEM • 2026 • '
n = len(txt)
for i, ch in enumerate(txt):
    a = -math.pi / 2 + i * 2 * math.pi / n
    gl = Image.new('RGBA', (s(30), s(30)), (0, 0, 0, 0))
    ImageDraw.Draw(gl).text((s(15), s(15)), ch, font=fbt, fill=CRE + (230,), anchor='mm')
    gl = gl.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC)
    rr = br * .84
    bd.alpha_composite(gl, (int(c0 + rr * math.cos(a) - gl.width / 2), int(c0 + rr * math.sin(a) - gl.height / 2)))
tent(ImageDraw.Draw(bd), c0, c0 + br * .3, br * .62, LAR + (255,), max(2, s(2.5 * k1)))
bd = bd.rotate(-12, resample=Image.BICUBIC)
pad_shadow(lg, bd, bx - bd.width // 2, by_ - bd.height // 2, s(10), .7, 0, s(6))
lg.alpha_composite(bd, (bx - bd.width // 2, by_ - bd.height // 2))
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
