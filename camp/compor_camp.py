# Flyer EXPANSÃO CAMP 2026 (preletores) — gera camadas separadas + PNG final.
# uso: python3 camp/compor_camp.py story|feed pasta_saida
# Camadas (PNG RGBA no tamanho final): 1_fundo, 2_pessoas, 3_titulo, 4_informacoes, 5_logo  → final.png
import json
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FMT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
S = 2                                                       # supersampling
W1, H1 = (1080, 1920) if FMT == 'story' else (1080, 1350)
W, H = W1 * S, H1 * S
F = '/root/.local/share/fonts/'
C = 'assets/camp/'
PK = 'assets/packs/'
LAR, FER, CRE, NAV, PRE = (226, 99, 42), (200, 80, 30), (246, 236, 220), (29, 42, 56), (11, 13, 16)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rng = np.random.default_rng(456)

# ---------------- layout por formato (coordenadas em 1x) ----------------
if FMT == 'story':
    L = dict(kick=150, logo_y=185, logo_w=560, sun=(540, 790, 360), base=1190,
             date_y=1005, date_s=270, dez_y=1360, dias_y=1418, names_y=1490, line_y=1610,
             info_y=1632, foot_y=1745)
    PEOPLE = [  # nome, arquivo, largura, x_centro, base_y, escala de brilho
        ('carla', None, 330, 950, 1120, .9),
        ('jose', C + '04_preletores/novas/pr_jose_fernandes_recorte.png', 400, 175, 1190, .9),
        ('marcos', C + '04_preletores/novas/marcos_vinicius_recorte.png', 400, 745, 1190, .95),
        ('mardem', C + '04_preletores/novas/pb_mardem_santana_recorte.png', 540, 460, 1190, 1.0),
    ]
else:
    L = dict(kick=56, logo_y=80, logo_w=400, sun=(540, 530, 280), base=820,
             date_y=690, date_s=200, dez_y=943, dias_y=992, names_y=1046, line_y=1150,
             info_y=1166, foot_y=1268)
    PEOPLE = [
        ('carla', None, 250, 950, 770, .9),
        ('jose', C + '04_preletores/novas/pr_jose_fernandes_recorte.png', 300, 180, 820, .9),
        ('marcos', C + '04_preletores/novas/marcos_vinicius_recorte.png', 300, 745, 820, .95),
        ('mardem', C + '04_preletores/novas/pb_mardem_santana_recorte.png', 400, 465, 820, 1.0),
    ]
NOMES = [('preletor', 'PR. JOSÉ', 'FERNANDES'), ('preletor', 'PB. MARDEM', 'SANTANA'),
         ('preletor', 'MARCOS', 'VINÍCIUS'), ('preletora', 'CARLA', '')]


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


# ================= 1. FUNDO =================
sx, sy, sr = s(L['sun'][0]), s(L['sun'][1]), s(L['sun'][2])
photo = f32(cover(C + '01_sitio_panoramicas/recorte_vertical_D1.jpg', W, H, oy=0))
Lp = (photo * [.3, .59, .11]).sum(-1, keepdims=True)
Lp = np.clip((Lp - .5) * 1.25 + .5, 0, 1)
duo = (np.array(PRE) / 255) * (1 - Lp) + (np.array(NAV) / 255 * .6 + np.array(FER) / 255 * .4) * Lp   # sítio em duotom
bg = duo * .55
# céu de entardecer: degradê de cima (marinho) para o horizonte (laranja)
hz = s(L['base']) - s(260)
sky = np.clip(1 - np.abs(yy - hz) / s(900), 0, 1)[..., None] ** 1.6
bg = screen(bg, sky * np.array(LAR) / 255, .45)
# sol / círculo da campanha
disk = np.clip((sr - np.hypot(xx - sx, yy - sy)) / s(3), 0, 1)[..., None]
sun_col = (np.array([241, 128, 60]) / 255) * (1 - (yy - (sy - sr)) / (2 * sr) * .35)[..., None]
bg = bg * (1 - disk * .92) + sun_col * disk * .92
bg = screen(bg, radial(sx, sy, sr * 2.1, sr * 2.1, 2.2)[..., None] * np.array(LAR) / 255, .45)   # halo
# anéis finos (eco da arte anterior), bem sutis
ring = Image.new('L', (W, H), 0)
dr = ImageDraw.Draw(ring)
for k, rr in enumerate((sr + s(70), sr + s(150))):
    dr.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], outline=120 - 45 * k, width=s(1.5))
bg = screen(bg, (np.asarray(ring).astype(np.float32)[..., None] / 255) * np.array(CRE) / 255, .5)
# morros escuros na frente do sol (silhueta do sítio)
hills = np.zeros((H, W), np.float32)
xs = np.arange(W) / S
ridge = (s(L['base']) - s(250) + s(40) * np.sin(xs / 190 + 1.3) + s(26) * np.sin(xs / 73 + .4) + s(12) * np.sin(xs / 31))
hills = (yy > ridge[None, :]).astype(np.float32)
hills = np.asarray(Image.fromarray((hills * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s(1.5)))).astype(np.float32)[..., None] / 255
hill_col = np.array(PRE) / 255 * .9 + duo * .25
bg = bg * (1 - hills * .85) + hill_col * hills * .85
# poeira/névoa quente e textura de papel
fog = f32(cover(PK + 'Fumaça, névoa e poeira/Resource Boy - Fog Textures/104.jpg', W, s(520), oy=.8))
fl = np.zeros((H, W, 3), np.float32)
fy = s(L['base']) - s(330)
vf = np.sin(np.linspace(0, math.pi, s(520)))[:, None, None] ** 1.5          # some nas duas bordas
fl[fy:fy + s(520)] = fog * np.array([1, .62, .35]) * vf
bg = screen(bg, fl, .3)
paper = f32(cover(PK + 'Texturas/Resource Boy - Crumpled Paper Textures/69.jpg', W, H)).mean(-1, keepdims=True)
bg = bg * (.86 + .28 * paper)
bg *= np.clip(1.25 - np.sqrt(((xx / W - .5) * 1.1) ** 2 + (yy / H - .45) ** 2) * 1.2, .35, 1)[..., None]
bg = np.clip(bg + rng.normal(0, .018, (H, W, 1)).astype(np.float32), 0, 1)
fundo = rgba(bg, np.ones((H, W)))
save(fundo, '1_fundo')

# ================= 2. PESSOAS =================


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


pes = Image.new('RGBA', (W, H), (0, 0, 0, 0))
fade_top = s(L['base']) - s(170)
for nome, path, w, xc, base, gain in PEOPLE:
    w, xc, base = s(w), s(xc), s(base)
    im = silhouette(w) if path is None else Image.open(path).convert('RGBA')
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    if path is not None:
        Lum = rgb.mean(-1, keepdims=True)
        rgb = np.clip((rgb - .5) * 1.06 + .5, 0, 1) * gain
        rgb = rgb * .88 + Lum * np.array([1.05, .9, .78]) * .12                 # puxa para o laranja da cena
    # luz de recorte laranja vindo do sol (atrás)
    A = Image.fromarray((al * 255).astype(np.uint8))
    inner = np.asarray(A.filter(ImageFilter.MinFilter(s(5) | 1)).filter(ImageFilter.GaussianBlur(s(4)))).astype(np.float32) / 255
    edge = np.clip(al - inner, 0, 1)[..., None] * np.clip(1 - np.arange(al.shape[0]) / (al.shape[0] * .8), 0, 1)[:, None, None]
    rgb = np.clip(rgb + edge * np.array(LAR) / 255 * (1.1 if path is None else .7), 0, 1)
    x, y = xc - w // 2, base - im.height
    # some na base (sem corte reto), atrás do título
    ys = y + np.arange(al.shape[0])
    al = al * np.clip((base - ys) / s(170), 0, 1)[:, None]
    im = rgba(rgb, al)
    pad_shadow(pes, im, x, y, s(18), .55, s(-10), s(8))
    pes.alpha_composite(im, (x, y))
# escurecimento da base das pessoas (para o título ler bem por cima)
pa = np.asarray(pes).astype(np.float32) / 255
dark = np.clip((yy - (s(L['base']) - s(330))) / s(330), 0, 1)[..., None]
pa[..., :3] *= 1 - dark * .55
pes = rgba(pa[..., :3], pa[..., 3])
save(pes, '2_pessoas')

# ================= 3. TÍTULO: carimbo de data 4·5·6 =================
tit = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(tit)
fd = font('Anton-Regular.ttf', L['date_s'])
digs = ['4', '5', '6']
gap = s(L['date_s'] * .32)
ws_ = [d.textlength(c, font=fd) for c in digs]
total = sum(ws_) + gap * 2
x = (W - total) / 2
ty = s(L['date_y'])
m = Image.new('L', (W, H), 0)
dm = ImageDraw.Draw(m)
cy_dot = None
for i, (c, cw) in enumerate(zip(digs, ws_)):
    dm.text((x, ty), c, font=fd, fill=255)
    if i < 2:
        bb = dm.textbbox((x, ty), c, font=fd)
        cy_dot = (bb[1] + bb[3]) / 2
        r = s(L['date_s'] * .055)
        cxd = x + cw + gap / 2
        d.ellipse([cxd - r, cy_dot - r, cxd + r, cy_dot + r], fill=LAR + (255,))
    x += cw + gap
ma = np.asarray(m).astype(np.float32) / 255
tex = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/016.jpg', W, H)).mean(-1)
face_a = ma * (1 - .18 * tex)
grad = np.clip(1.02 - (yy - ty) / s(L['date_s']) * .12, .86, 1.02)[..., None]
face = rgba(np.array(CRE) / 255 * grad, face_a)
sh = Image.fromarray((ma * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s(14)))
shl = Image.new('RGBA', (W, H), PRE + (0,))
shl.putalpha(sh.point(lambda v: int(v * .75)))
tit2 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
tit2.alpha_composite(shl, (s(4), s(10)))
tit2.alpha_composite(face)
tit2.alpha_composite(tit)
tit = tit2
DATE_BOTTOM = int(np.nonzero(ma.max(1) > .5)[0].max() / S)
st = FMT == 'story'
L['dez_y'] = DATE_BOTTOM + (24 if st else 18)
L['dias_y'] = L['dez_y'] + (56 if st else 44)
L['names_y'] = L['dias_y'] + (62 if st else 48)
L['line_y'] = L['names_y'] + (118 if st else 100)
L['info_y'] = L['line_y'] + (16 if st else 12)
L['foot_y'] = L['info_y'] + (128 if st else 108)
print('data termina em', DATE_BOTTOM, '| rodapé termina em', L['foot_y'] + 52, 'de', H1)
d = ImageDraw.Draw(tit)
fz = font('Inter.ttf', 44 if FMT == 'story' else 36, 'ExtraBold')
dz = 'DE  DEZEMBRO'
txt = ' '.join(dz)
fi = font('InstrumentSerif-Italic.ttf', 64 if FMT == 'story' else 50)
lw = d.textlength('de', font=fi) + s(18) + d.textlength('D E Z E M B R O', font=fz)
x0 = (W - lw) / 2
d.text((x0, s(L['dez_y']) - s(14)), 'de', font=fi, fill=LAR + (255,))
d.text((x0 + d.textlength('de', font=fi) + s(18), s(L['dez_y'])), 'D E Z E M B R O', font=fz, fill=CRE + (255,))
save(tit, '3_titulo')

# ================= 4. INFORMAÇÕES =================
inf = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(inf)
fk = font('Inter.ttf', 22 if FMT == 'story' else 18, 'SemiBold')
k = 'R E T I R O   J O V E M   ·   2 0 2 6'
d.text(((W - d.textlength(k, font=fk)) / 2, s(L['kick'])), k, font=fk, fill=CRE + (200,))
fsx = font('InstrumentSerif-Italic.ttf', 40 if FMT == 'story' else 32)
t = 'sexta a domingo'
d.text(((W - d.textlength(t, font=fsx)) / 2, s(L['dias_y'])), t, font=fsx, fill=CRE + (210,))
# preletores em 4 colunas (mesma ordem das fotos, da esquerda para a direita)
fl_, fn_ = font('InstrumentSerif-Italic.ttf', 34 if FMT == 'story' else 28), font('Inter.ttf', 27 if FMT == 'story' else 23, 'ExtraBold')
colw = W / 4
for i, (lab, n1, n2) in enumerate(NOMES):
    cx = colw * i + colw / 2
    y = s(L['names_y'])
    d.text((cx - d.textlength(lab, font=fl_) / 2, y), lab, font=fl_, fill=LAR + (255,))
    for j, n in enumerate((n1, n2)):
        if n:
            d.text((cx - d.textlength(n, font=fn_) / 2, y + s(44 if FMT == 'story' else 36) + j * s(31 if FMT == 'story' else 27)), n, font=fn_, fill=CRE + (255,))
d.line([(s(60), s(L['line_y'])), (W - s(60), s(L['line_y']))], fill=LAR + (180,), width=s(1.5))
y = s(L['info_y'])
fl2 = font('InstrumentSerif-Italic.ttf', 30 if FMT == 'story' else 26)
fb = font('Inter.ttf', 26 if FMT == 'story' else 22, 'ExtraBold')
fr = font('Inter.ttf', 20 if FMT == 'story' else 17, 'Medium')
d.text((s(60), y), 'local', font=fl2, fill=LAR + (255,))
d.text((s(60), y + s(36)), 'SÍTIO RETIRO DAS PEDRAS', font=fb, fill=CRE + (255,))
d.text((s(60), y + s(70)), 'R A V E N A   ·   S A B A R Á / M G', font=fr, fill=CRE + (170,))
R = W - s(60)
t = 'inscrições abertas'
d.text((R - d.textlength(t, font=fl2), y), t, font=fl2, fill=LAR + (255,))
fc = font('Inter.ttf', 21 if FMT == 'story' else 18, 'SemiBold')
for j, t in enumerate(('Dirlayne (31) 99402-2475', 'Caroline (31) 98406-9919', 'Anielle (31) 99370-7782')):
    d.text((R - d.textlength(t, font=fc), y + s(38) + j * s(27 if FMT == 'story' else 23)), t, font=fc, fill=CRE + (255,))
fcr = font('Inter.ttf', 14 if FMT == 'story' else 12, 'Medium')
t = 'Imagens: Tito Filmes'
d.text((W - s(24) - d.textlength(t, font=fcr), H - s(30)), t, font=fcr, fill=CRE + (110,))
save(inf, '4_informacoes')

# ================= 5. LOGO(S) =================
lg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
camp = Image.open(C + '02_logos/expansao_camp_nova_contagem_laranja.png').convert('RGBA')
camp = camp.crop(camp.getbbox())
lw = s(L['logo_w'])
camp = camp.resize((lw, round(camp.height * lw / camp.width)), Image.LANCZOS)
pad_shadow(lg, camp, (W - lw) // 2, s(L['logo_y']), s(14), .7, 0, s(10))
lg.alpha_composite(camp, ((W - lw) // 2, s(L['logo_y'])))
d = ImageDraw.Draw(lg)
ex = Image.open('assets/logo-expansao-oficial-branco.png').convert('RGBA')
ex = ex.resize((s(150), round(ex.height * s(150) / ex.width)), Image.LANCZOS)
ip = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ip = ip.resize((round(ip.width * s(52) / ip.height), s(52)), Image.LANCZOS)
fh = font('Inter.ttf', 20 if FMT == 'story' else 17, 'SemiBold')
hand = '@expansao_nova_contagem'
tw = d.textlength(hand, font=fh)
total = ex.width + s(30) + ip.width + s(30) + tw
x = (W - total) / 2
fy = s(L['foot_y'])
lg.alpha_composite(ex, (int(x), fy + (ip.height - ex.height) // 2))
x += ex.width + s(15)
d.line([(x, fy + s(8)), (x, fy + ip.height - s(8))], fill=CRE + (90,), width=s(1))
x += s(15)
lg.alpha_composite(ip, (int(x), fy))
x += ip.width + s(15)
d.line([(x, fy + s(8)), (x, fy + ip.height - s(8))], fill=CRE + (90,), width=s(1))
x += s(15)
d.text((x, fy + (ip.height - s(24)) // 2), hand, font=fh, fill=CRE + (200,))
save(lg, '5_logo')

# ================= FINAL =================
final = fundo.copy()
for layer in (pes, tit, inf, lg):
    final.alpha_composite(layer)
final = final.convert('RGB').resize((W1, H1), Image.LANCZOS)
final.save(os.path.join(OUT, f'expansao-camp-2026_{FMT}_{W1}x{H1}.png'))
json.dump({'formato': FMT, 'tamanho': [W1, H1], 'layout_1x': L,
           'ordem_camadas': ['1_fundo', '2_pessoas', '3_titulo', '4_informacoes', '5_logo']},
          open(os.path.join(OUT, 'layout.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', OUT)
