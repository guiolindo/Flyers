# Flyer EXPANSÃO CAMP 2026 — v2 (direção pelas referências do repositório):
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
# "CAMP" gigante vazado, atrás de tudo
gm = Image.new('L', (W, H), 0)
dg = ImageDraw.Draw(gm)
fg = font('Anton-Regular.ttf', 640 if ST else 470)
for k, yo in enumerate((.22, .5) if ST else (.2, .52)):
    t = 'CAMP'
    dg.text(((W - dg.textlength(t, font=fg)) / 2 + (k * 2 - 1) * s(60), H * yo), t, font=fg, fill=255)
edge = np.asarray(gm.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))).astype(np.float32)[..., None] / 255
bg = screen(bg, edge * np.array(LAR) / 255, .22)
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
    al = al * np.clip((base - ys) / s(190), 0, 1)[:, None]
    im = rgba(rgb, al)
    pad_shadow(pes, im, x, y, s(18), .6, s(-10), s(8))
    pes.alpha_composite(im, (x, y))
    top = y + int(np.nonzero(al.max(1) > .5)[0].min())
    tags.append((key, xc, top, lab, nome))
save(pes, '2_pessoas')

# ================= 3. TÍTULO: carimbo de data =================
def stamp(scale):
    fd = font('Anton-Regular.ttf', 220 * scale)
    fz = font('Anton-Regular.ttf', 74 * scale)
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    t = '4·5·6'
    tw = d0.textlength(t, font=fd)
    bb = d0.textbbox((0, 0), t, font=fd)
    pad, gap = s(46 * scale), s(30 * scale)
    zw = max(d0.textlength(c, font=fz) for c in 'DEZ')
    sw = int(pad + tw + gap + s(4 * scale) + gap * .9 + zw + pad)
    sh = int((bb[3] - bb[1]) + 2 * s(44 * scale))
    o = s(20)
    m = Image.new('L', (sw + 2 * o, sh + 2 * o), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([o, o, o + sw, o + sh], s(18 * scale), outline=255, width=s(9 * scale))
    d.rounded_rectangle([o + s(16 * scale), o + s(16 * scale), o + sw - s(16 * scale), o + sh - s(16 * scale)], s(10 * scale), outline=255, width=s(3 * scale))
    d.text((o + pad, o + (sh - (bb[3] - bb[1])) / 2 - bb[1]), t, font=fd, fill=255)
    xs = o + pad + tw + gap
    d.line([(xs, o + s(40 * scale)), (xs, o + sh - s(40 * scale))], fill=255, width=s(4 * scale))
    zb = d0.textbbox((0, 0), 'D', font=fz)
    zh = zb[3] - zb[1]
    step = (sh - 2 * s(40 * scale) - zh) / 2
    for i, ch in enumerate('DEZ'):
        d.text((xs + gap * .9, o + s(40 * scale) + i * step - zb[1]), ch, font=fz, fill=255)
    gr = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/007.jpg', m.width, m.height)).mean(-1)
    a = np.asarray(m).astype(np.float32) / 255 * np.clip(1 - (gr - .35) * 1.6, 0, 1)
    return a


sa = stamp(L['stamp_s'])
hs, ws_ = sa.shape
col = np.ones((hs, ws_, 3)) * np.array(LAR) / 255
st = rgba(col, sa).rotate(-4, expand=True, resample=Image.BICUBIC)
tit = Image.new('RGBA', (W, H), (0, 0, 0, 0))
# fundo escuro levemente translúcido atrás do carimbo (leitura sobre o terno)
bgm = Image.new('L', st.size, 0)
ImageDraw.Draw(bgm).rounded_rectangle([s(30), s(30), st.width - s(30), st.height - s(30)], s(20), fill=200)
bgm = bgm.filter(ImageFilter.GaussianBlur(s(18)))
dark = Image.new('RGBA', st.size, PRE + (0,))
dark.putalpha(bgm)
SX, SY = (W - st.width) // 2, s(L['stamp_y'])
tit.alpha_composite(dark, (SX, SY))
tit.alpha_composite(st, (SX, SY))
STAMP_BOTTOM = (SY + st.height) // S
save(tit, '3_titulo')

# ================= 4. INFORMAÇÕES =================
inf = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(inf)
fl_, fn_ = font('InstrumentSerif-Italic.ttf', 30 if ST else 25), font('Inter.ttf', 24 if ST else 20, 'ExtraBold')
for key, xc, top, lab, nome in tags:
    ty = top - s(78 if ST else 64)
    nw = d.textlength(nome, font=fn_)
    x = min(max(xc - nw / 2, s(24)), W - s(24) - nw)
    d.text((x, ty), lab, font=fl_, fill=LAR + (255,))
    d.text((x, ty + s(32 if ST else 27)), nome, font=fn_, fill=CRE + (255,))
fsx = font('InstrumentSerif-Italic.ttf', 46 if ST else 36)
t = 'sexta a domingo'
LY = (STAMP_BOTTOM + (14 if ST else 8)) * S
d.text(((W - d.textlength(t, font=fsx)) / 2, LY), t, font=fsx, fill=CRE + (220,))
fb = font('Inter.ttf', 26 if ST else 22, 'ExtraBold')
fr = font('Inter.ttf', 19 if ST else 16, 'SemiBold')
t1, t2 = 'SÍTIO RETIRO DAS PEDRAS', 'R A V E N A   ·   S A B A R Á / M G'
d.text(((W - d.textlength(t1, font=fb)) / 2, LY + s(64 if ST else 52)), t1, font=fb, fill=CRE + (255,))
d.text(((W - d.textlength(t2, font=fr)) / 2, LY + s(100 if ST else 84)), t2, font=fr, fill=LAR + (230,))
FOOT = LY // S + (160 if ST else 132)
fcr = font('Inter.ttf', 14 if ST else 12, 'Medium')
t = 'Imagens: Tito Filmes'
d.text((W - s(24) - d.textlength(t, font=fcr), H - s(30)), t, font=fcr, fill=CRE + (110,))
save(inf, '4_informacoes')

# ================= 5. LOGO(S) =================
lg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
camp = Image.open(C + '02_logos/expansao_camp_nova_contagem_laranja.png').convert('RGBA')
camp = camp.crop(camp.getbbox())
lw = s(L['logo_w'])
camp = camp.resize((lw, round(camp.height * lw / camp.width)), Image.LANCZOS)
pad_shadow(lg, camp, (W - lw) // 2, s(L['logo_y']), s(16), .8, 0, s(12))
lg.alpha_composite(camp, ((W - lw) // 2, s(L['logo_y'])))
LOGO_BOTTOM = (s(L['logo_y']) + camp.height) // S
d = ImageDraw.Draw(lg)
ex = Image.open('assets/logo-expansao-oficial-branco.png').convert('RGBA')
ex = ex.resize((s(140), round(ex.height * s(140) / ex.width)), Image.LANCZOS)
ip = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ip = ip.resize((round(ip.width * s(48) / ip.height), s(48)), Image.LANCZOS)
fh = font('Inter.ttf', 18 if ST else 16, 'SemiBold')
hand = '@expansao_nova_contagem'
tw = d.textlength(hand, font=fh)
total = ex.width + s(30) + ip.width + s(30) + tw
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
d.text((x, fy + (ip.height - s(22)) // 2), hand, font=fh, fill=CRE + (200,))
save(lg, '5_logo')

final = fundo.copy()
for layer in (pes, tit, inf, lg):
    final.alpha_composite(layer)
final.convert('RGB').resize((W1, H1), Image.LANCZOS).save(os.path.join(OUT, f'expansao-camp-2026_{FMT}_{W1}x{H1}.png'))
tops = {k: t // S for k, _, t, _, _ in tags}
json.dump({'formato': FMT, 'tamanho': [W1, H1], 'layout_1x': L, 'logo_ate': LOGO_BOTTOM, 'topo_cabecas': tops,
           'carimbo_ate': STAMP_BOTTOM, 'rodape_y': FOOT,
           'ordem_camadas': ['1_fundo', '2_pessoas', '3_titulo', '4_informacoes', '5_logo']},
          open(os.path.join(OUT, 'layout.json'), 'w'), ensure_ascii=False, indent=1)
print('logo até', LOGO_BOTTOM, '| cabeças', tops, '| carimbo até', STAMP_BOTTOM, '| rodapé', FOOT, '-', FOOT + 48, 'de', H1)
