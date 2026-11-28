# Story da Cantina do Expansão — v4: combo no centro (limpo) + cardápio com miniatura de cada item. Base: v3 "anúncio de lanchonete" usando os packs/acervo do Guilherme.
# Camadas: papel preto amassado · faixa grunge amarela (marca) · fogo na base · anel de fogo · faíscas ·
# fumaça · lanches com sombra/luz · título CANTINA com volume 3D · "do Expansão" sobre pincelada amarela ·
# preços como adesivos inclinados · bloco de data (assinatura do Guilherme).
# uso: python3 cantina/compor_cantina_v2.py saida.png '{"cachorro":"10,00","pao":"10,00","torta":"7,00"}' "HOJE · SÁBADO 28/11"
import json
import math
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 2160, 3840
FONT = '/root/.local/share/fonts/'
PK = 'assets/packs/'
AC = PK + 'Acervo pessoal/'
Y = (255, 196, 20)
YD = (196, 128, 0)
CR = (255, 246, 228)
INK = (14, 10, 8)
OUT = sys.argv[1]
PRECO = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
DATA = sys.argv[3] if len(sys.argv) > 3 else 'HOJE · SÁBADO 28/11'
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rng = np.random.default_rng(10)


def font(n, s, v=None):
    f = ImageFont.truetype(FONT + n, s)
    if v:
        f.set_variation_by_name(v)
    return f


def f32(im):
    return np.asarray(im.convert('RGB')).astype(np.float32) / 255


def cover(path, w, h, ox=.5, oy=.5, rot=0):
    im = Image.open(path).convert('RGB')
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = int((im.width - w) * ox), int((im.height - h) * oy)
    return im.crop((x, y, x + w, y + h))


def radial(cx, cy, rx, ry, p=1.6):
    return np.clip(1 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1) ** p


def screen(base, top, op=1.0):
    return 1 - (1 - base) * (1 - np.clip(top, 0, 1) * op)


def put(base, im, x, y, op=1.0):
    a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]
    m = s[..., 3:] * op
    base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - m) + s[..., :3] * m


def soft_shadow(base, im, x, y, blur=40, op=.8, dx=14, dy=40):
    pad = blur * 3                                        # margem: sem corte reto na borda da sombra
    al = Image.new('L', (im.width + 2 * pad, im.height + 2 * pad), 0)
    al.paste(im.split()[3], (pad, pad))
    s = Image.new('RGBA', al.size, (0, 0, 0, 0))
    s.putalpha(al.filter(ImageFilter.GaussianBlur(blur)))
    put(base, s, x + dx - pad, y + dy - pad, op)


def food(path, width, rot=0):
    im = Image.open(path).convert('RGBA')
    im = im.crop(im.getbbox())
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    a = np.asarray(im).astype(np.float32) / 255
    a[..., 3] = np.clip((a[..., 3] - .2) / .8, 0, 1)          # remove fundo quase transparente da foto
    a[..., :3] = np.clip(np.clip((a[..., :3] - .5) * 1.12 + .52, 0, 1) * np.array([1.04, 1.0, .93]), 0, 1)
    # luz quente de recorte vinda de baixo (do fogo)
    A = Image.fromarray((a[..., 3] * 255).astype(np.uint8))
    inner = np.asarray(A.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(8))).astype(np.float32) / 255
    edge = np.clip(a[..., 3] - inner, 0, 1)[..., None] * np.linspace(.2, 1, a.shape[0])[:, None, None]
    a[..., :3] = np.clip(a[..., :3] + edge * np.array([1, .55, .15]) * .5, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8), 'RGBA')


# ================= 1. FUNDO =================
paper = f32(cover(PK + 'Texturas/Resource Boy - Crumpled Paper Textures/69.jpg', W, H))
img = np.clip((paper - .5) * 1.6 + .5, 0, 1) * .55 * np.array([1.0, .93, .86])       # papel preto amassado
img *= np.clip(1.25 - np.sqrt(((xx / W - .5) * 1.1) ** 2 + (yy / H - .5) ** 2) * 1.35, .25, 1)[..., None]

# faixa grunge amarela diagonal (marca), a partir do grunge preto/amarelo do acervo
g = f32(cover(AC + 'Elementos/—Pngtree—abstract black and yellow grunge_1342528.jpg', W + 400, 2700, rot=-14))
gy = np.clip((g[..., 0] - .45) * 3, 0, 1) * np.clip((g[..., 1] - .30) * 3, 0, 1)        # onde é amarelo
gy = 1 - gy                                                                            # vira a faixa (o miolo preto)
band = np.zeros((H, W), np.float32)
band[1000:3700] = gy[:, 200:200 + W]
band *= np.clip((np.arange(H)[:, None] - 1200) / 200, 0, 1) * np.clip((2380 - np.arange(H)[:, None]) / 200, 0, 1)
band = np.clip((band - .35) * 2.2, 0, 1) * np.clip(radial(W / 2, 1800, 1900, 1100, .6) * 2.2, 0, 1)   # amarelo chapado, sem meio-tom oliva
yc = np.array(Y) / 255
img = img * (1 - band[..., None] * .95) + yc * (.86 + .14 * paper.mean(-1, keepdims=True) / .5) * band[..., None] * .95
# retícula dentro da faixa
dots = (np.sin(xx * np.pi / 9) * np.sin(yy * np.pi / 9)) > .45
img = np.where((dots & (band > .5))[..., None], img * .86, img)

# fogo na base (quentinho)
fire = f32(cover(AC + 'Background/desktop-wallpaper-black-fire-group-flame-background-png.jpg', W, 1300, oy=1.0))
fire = np.asarray(Image.fromarray((fire * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
fm = np.zeros((H, W, 3), np.float32)
fm[1100:2400] = fire * np.clip(np.linspace(0, 1, 1300) * 2, 0, 1)[:, None, None]
img = screen(img, fm * radial(W / 2, 2250, 1500, 500, .8)[..., None], .75)

# luz quente central
img = screen(img, radial(W / 2, 1800, 1100, 800, 2.0)[..., None] * np.array([1, .6, .22]), .45)

# ================= 2. COMIDA: combo em destaque =================
refri = food('assets/cantina/refrigerante.webp', 560, 6)
pao = food('assets/cantina/pao-com-linguica.png', 820, 14)
torta = food('assets/cantina/torta-frango.webp', 500, -20)
dog = food('assets/cantina/cachorro-quente.webp', 1120, -6)
smk = f32(cover(PK + 'Fumaça, névoa e poeira/Resource Boy - Smoke Textures/06.jpg', 1500, 1100))
sm = np.zeros((H, W, 3), np.float32)
sm[1100:2200, 330:1830] = smk
img = screen(img, sm * radial(1080, 1550, 850, 500, 1.0)[..., None], .18)
# camadas: atrás (pão à esquerda, refri à direita) -> frente (cachorro-quente no centro, torta à direita)
POS = {}
for nome, im, x, y, bl in (('pao', pao, 40, 1300, 40), ('refri', refri, 1560, 1275, 45),
                           ('dog', dog, 470, 2345 - dog.height, 50), ('torta', torta, 1560, 2350 - torta.height, 40)):
    soft_shadow(img, im, x, y, bl, .88, 18, 50)
    put(img, im, x, y)
    POS[nome] = (x, y, x + im.width, y + im.height)
print('comida:', POS)

# ================= 3. TÍTULO (zona 500–1100) =================
TOP = 480
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ipda = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ipda = ipda.resize((round(130 * ipda.width / ipda.height), 130), Image.LANCZOS)
lay.alpha_composite(ipda, (130, TOP))
lg = Image.open('assets/logo-expansao-oficial-branco.png').convert('RGBA')
lg = lg.resize((400, round(400 * lg.height / lg.width)), Image.LANCZOS)
lay.alpha_composite(lg, (W - 130 - 400, TOP + 40))
put(img, lay, 0, 0)
ft = font('Anton-Regular.ttf', 400)
t = 'CANTINA'
tw = ImageDraw.Draw(Image.new('L', (1, 1))).textlength(t, font=ft)
TY = TOP + 110
m = Image.new('L', (W, 700), 0)
ImageDraw.Draw(m).text(((W - tw) / 2, 0), t, font=ft, fill=255)
ma = np.asarray(m).astype(np.float32) / 255
img[TY + 40:TY + 740] *= 1 - np.asarray(m.filter(ImageFilter.GaussianBlur(40))).astype(np.float32)[..., None] / 255 * .8
for k in range(22, 0, -1):
    c = (np.array(YD) / 255) * (1 - k / 22 * .75)
    a = ma[:, :W - k, None]
    img[TY + k:TY + k + 700, k:W] = img[TY + k:TY + k + 700, k:W] * (1 - a) + c * a
tex = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/016.jpg', W, 700)).mean(-1, keepdims=True)
face = np.array(CR) / 255 * np.clip(1.05 - np.linspace(0, .2, 700)[:, None, None], 0, 1) * (1 - tex * .12)
img[TY:TY + 700] = img[TY:TY + 700] * (1 - ma[..., None]) + face * ma[..., None]
sc = Image.new('RGBA', (1400, 400), (0, 0, 0, 0))
ImageDraw.Draw(sc).text((20, 0), 'do Expansão', font=font('Bride.ttf', 200), fill=Y + (255,))
sc = sc.crop(sc.getbbox()).rotate(4, expand=True, resample=Image.BICUBIC)
ss = Image.new('RGBA', sc.size, (0, 0, 0, 0)); ss.putalpha(sc.split()[3].filter(ImageFilter.GaussianBlur(12)))
SCY = TY + 400
put(img, ss, (W - sc.width) // 2 + 360, SCY + 12, .9)
put(img, sc, (W - sc.width) // 2 + 350, SCY)

# ================= 4. CARDÁPIO (zona 2440–3040) =================
MX, MY, MW, MH = 110, 2370, W - 220, 570
pan = Image.new('RGBA', (MW, MH), (0, 0, 0, 0))
d = ImageDraw.Draw(pan)
d.rounded_rectangle([0, 0, MW - 1, MH - 1], 40, fill=INK + (238,), outline=Y + (255,), width=5)
rows = (('CACHORRO-QUENTE', '+ REFRI', PRECO.get('cachorro')), ('PÃO C/ LINGUIÇA', '+ REFRI', PRECO.get('pao')),
        ('TORTA DE FRANGO', '', PRECO.get('torta')))
fn, fsb = font('Oswald[wght].ttf', 70, 'Bold'), font('Oswald[wght].ttf', 46, 'Bold')
fr, fc, fs = font('Anton-Regular.ttf', 140), font('Anton-Regular.ttf', 60), font('Anton-Regular.ttf', 56)
RH = MH // 3
THUMB = ['assets/cantina/cachorro-quente.webp', 'assets/cantina/pao-com-linguica.png', 'assets/cantina/torta-frango.webp']
for i, (nm, sub, val) in enumerate(rows):
    y0 = i * RH
    if i:
        d.line([(60, y0), (MW - 60, y0)], fill=(90, 70, 30, 255), width=2)
    th = Image.open(THUMB[i]).convert('RGBA')
    th = th.crop(th.getbbox())
    th.thumbnail((210, RH - 26), Image.LANCZOS)
    pan.alpha_composite(th, (40 + (210 - th.width) // 2, y0 + (RH - th.height) // 2))
    TXL = 280
    nw = d.textlength(nm, font=fn)
    d.text((TXL, y0 + (RH - 100) // 2 - 6), nm, font=fn, fill=CR + (255,))
    if sub:
        d.text((TXL + 20 + nw, y0 + (RH - 100) // 2 + 20), sub, font=fsb, fill=Y + (255,))
    reais, cent = ((val or '__').split(',') + ['00'])[:2]
    wr, wc = d.textlength(reais, font=fr), d.textlength(',' + cent, font=fc)
    xr = MW - 70 - wc - wr
    d.text((xr - 90, y0 + RH // 2 - 10), 'R$', font=fs, fill=Y + (255,))
    d.text((xr, y0 + RH // 2 - 98), reais, font=fr, fill=Y + (255,))
    d.text((xr + wr + 4, y0 + RH // 2 - 76), ',' + cent, font=fc, fill=Y + (255,))
    lx0, lx1 = TXL + nw + (d.textlength(sub, font=fsb) + 40 if sub else 20), xr - 110
    for x in range(int(lx0), int(lx1), 26):
        d.ellipse([x, y0 + RH // 2 + 26, x + 7, y0 + RH // 2 + 33], fill=(120, 95, 40, 255))
soft_shadow(img, pan, MX, MY, 30, .85, 10, 24)
put(img, pan, MX, MY)

# ================= 5. DATA + ENDEREÇO (zona 3090–3420) =================
fd = font('Oswald[wght].ttf', 112, 'Bold')
fa = font('ArchivoBlack-Regular.ttf', 58)
d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
blk = Image.new('RGBA', (1800, 300), (0, 0, 0, 0))
d = ImageDraw.Draw(blk)
tw = d.textlength(DATA, font=fd)
d.rectangle([0, 0, tw + 80, 160], fill=Y + (255,))
d.text((40, 12), DATA, font=fd, fill=INK + (255,))
t2 = 'LOGO APÓS O CULTO'
d.rectangle([40, 160, 40 + d.textlength(t2, font=fa) + 70, 262], fill=CR + (255,))
d.text((75, 176), t2, font=fa, fill=INK + (255,))
blk = blk.crop(blk.getbbox()).rotate(-2, expand=True, resample=Image.BICUBIC)
BX, BY = (W - blk.width) // 2, 2985
soft_shadow(img, blk, BX, BY, 18, .8)
put(img, blk, BX, BY)
ft1, ft2 = font('Oswald[wght].ttf', 46, 'Bold'), font('Oswald[wght].ttf', 40, 'Medium')
l1, l2 = 'SETORIAL NOVA CONTAGEM  ·  R. VL-6, 1000', 'Nova Contagem, Contagem - MG'
lay = Image.new('RGBA', (W, 140), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
w1 = d.textlength(l1, font=ft1)
cx0 = (W - w1 - 70) / 2
cx, cy = cx0 + 22, 50
d.ellipse([cx - 22, cy - 40, cx + 22, cy + 4], fill=Y + (255,))
d.polygon([(cx - 19, cy - 6), (cx + 19, cy - 6), (cx, cy + 34)], fill=Y + (255,))
d.ellipse([cx - 9, cy - 27, cx + 9, cy - 9], fill=INK + (255,))
d.text((cx0 + 70, 8), l1, font=ft1, fill=CR + (255,))
d.text((cx0 + 70 + (w1 - d.textlength(l2, font=ft2)) / 2, 70), l2, font=ft2, fill=(210, 200, 180, 255))
AY = BY + blk.height + 20
put(img, lay, 0, AY)
print('título até', SCY + sc.height, '| comida', min(v[1] for v in POS.values()), '-', max(v[3] for v in POS.values()), '| cardápio', MY, '-', MY + MH, '| data', BY, '-', BY + blk.height, '| endereço até', AY + 130)

# ================= 6. ACABAMENTO =================
dust = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/007.jpg', W, H))
img = screen(img, dust * np.array([1, .85, .6]), .05)
img = np.clip(img + rng.normal(0, .02, (H, W, 1)).astype(np.float32), 0, 1)
Image.fromarray((img * 255).astype(np.uint8)).save(OUT)
