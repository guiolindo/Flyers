# Story da Cantina do Expansão (1080×1920, renderizado em 2160×3840).
# uso: python3 cantina/compor_cantina.py saida.png '{"cachorro":"10,00","pao":"10,00","torta":"7,00"}' "HOJE · SÁBADO 28/11"
# Preço que faltar sai como "R$ __" (nunca inventar preço).
import json
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 2160, 3840
FONT = '/root/.local/share/fonts/'
PK = 'assets/packs/'
Y = (255, 196, 30)
CR = (255, 244, 224)
INK = (22, 12, 6)
OUT = sys.argv[1]
PRECO = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
DATA = sys.argv[3] if len(sys.argv) > 3 else 'HOJE · SÁBADO 28/11'
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def font(n, s, v=None):
    f = ImageFont.truetype(FONT + n, s)
    if v:
        f.set_variation_by_name(v)
    return f


def f32(im):
    return np.asarray(im.convert('RGB')).astype(np.float32) / 255


def cover(path, w, h, ox=.5, oy=.5):
    im = Image.open(path).convert('RGB')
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
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]
    m = s[..., 3:] * op
    base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - m) + s[..., :3] * m


def food(path, width, rot=0):
    im = Image.open(path).convert('RGBA')
    im = im.crop(im.getbbox())
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    a = np.asarray(im).astype(np.float32) / 255
    # leve contraste e calor, para casar com a luz quente da cena
    a[..., :3] = np.clip(np.clip((a[..., :3] - .5) * 1.08 + .51, 0, 1) * np.array([1.03, 1.0, .95]), 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8), 'RGBA')


def shadow(base, im, x, y, blur=40, op=.75, dy=40):
    a = im.split()[3].filter(ImageFilter.GaussianBlur(blur))
    s = Image.new('RGBA', im.size, (0, 0, 0, 0))
    s.putalpha(a)
    put(base, s, x + 10, y + dy, op)


def contact(base, cx, cy, rx, ry, op=.8):
    m = radial(cx, cy, rx, ry, 1.3)[..., None]
    base *= 1 - m * op


# ---------------- fundo quente com luz de palco ----------------
img = np.ones((H, W, 3), np.float32) * np.array([16, 9, 5]) / 255
img = screen(img, radial(W * .5, 2000, 1600, 1300, 1.7)[..., None] * np.array([.86, .38, .10]), .6)   # luz âmbar atrás da comida
img = screen(img, radial(W * .5, 2050, 900, 650, 2.0)[..., None] * np.array([1, .78, .4]), .45)        # núcleo mais claro
leak = f32(cover(PK + 'Overlays de luz — usar em TelaScreen/Resource Boy - Light Leak Overlays/049.jpg', W, H))
img = screen(img, leak * np.array([1, .7, .35]) * radial(W, 0, 2400, 2400, 1.2)[..., None], .3)
# raios suaves saindo do centro
ang = np.arctan2(yy - 2100, xx - W / 2)
rays = (np.sin(ang * 18) * .5 + .5) ** 6 * radial(W / 2, 2100, 2200, 2200, 1.0)
img = screen(img, rays[..., None] * np.array([1, .8, .45]), .12)
# bokeh
rng = np.random.default_rng(28)
bok = np.zeros((H, W), np.float32)
lay = Image.new('L', (W, H), 0)
d = ImageDraw.Draw(lay)
for _ in range(70):
    x, y, r = rng.uniform(0, W), rng.uniform(300, 3500), rng.choice([10, 16, 24, 40, 60])
    d.ellipse([x - r, y - r, x + r, y + r], fill=int(rng.uniform(40, 140) if r > 20 else rng.uniform(120, 255)))
bok = np.asarray(lay.filter(ImageFilter.GaussianBlur(6))).astype(np.float32)[..., None] / 255
img = screen(img, bok * np.array([1, .78, .4]), .35)

# vinheta antes dos textos e da comida
img *= np.clip(1.25 - np.sqrt(((xx / W - .5) * 1.1) ** 2 + (yy / H - .5) ** 2) * 1.3, .35, 1)[..., None]

# ---------------- título ----------------
TOP = 500
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
ipda = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ipda = ipda.resize((round(150 * ipda.width / ipda.height), 150), Image.LANCZOS)
lay.alpha_composite(ipda, (140, TOP))
lg = Image.open('assets/logo-expansao-oficial-branco.png').convert('RGBA')
lg = lg.resize((440, round(440 * lg.height / lg.width)), Image.LANCZOS)
lay.alpha_composite(lg, (W - 140 - 440, TOP + 42))

ft = font('Anton-Regular.ttf', 400)
t = 'CANTINA'
tw = d.textlength(t, font=ft)
TY = TOP + 190
# sombra + título creme com leve degradê
m = Image.new('L', (W, H), 0)
ImageDraw.Draw(m).text(((W - tw) / 2, TY), t, font=ft, fill=255)
img *= 1 - (np.asarray(m.filter(ImageFilter.GaussianBlur(30))).astype(np.float32)[..., None] / 255) * .7
ma = np.asarray(m).astype(np.float32)[..., None] / 255
grad = np.clip(1.02 - (yy[..., None] - TY) / 900 * .18, .82, 1.02)
img = img * (1 - ma) + np.array(CR) / 255 * grad * ma
# "do Expansão" em manuscrito amarelo cruzando o título
sc = Image.new('RGBA', (1500, 560), (0, 0, 0, 0))
ImageDraw.Draw(sc).text((20, 10), 'do Expansão', font=font('Bride.ttf', 250), fill=Y + (255,))
sc = sc.rotate(6, resample=Image.BICUBIC, center=(750, 280))
ss = Image.new('RGBA', sc.size, (0, 0, 0, 0))
ss.putalpha(sc.split()[3].filter(ImageFilter.GaussianBlur(14)))
put(img, ss, 600, TY + 350, .8)
put(img, sc, 580, TY + 330)
put(img, lay, 0, 0)

# ---------------- comida (herói) ----------------
refri = food('assets/cantina/refrigerante.webp', 760, 0)
pao = food('assets/cantina/pao-com-linguica.png', 1000, -4)
torta = food('assets/cantina/torta-frango.webp', 640, -8)
dog = food('assets/cantina/cachorro-quente.webp', 1420, 6)
# fumaça subindo dos lanches (quentinho)
smk = f32(cover(PK + 'Fumaça, névoa e poeira/Resource Boy - Smoke Textures/06.jpg', 1400, 1200))
sm = np.zeros((H, W, 3), np.float32)
sm[1100:2300, 380:1780] = smk * np.array([1, .9, .78])
img = screen(img, sm * radial(1080, 1700, 800, 600, 1.0)[..., None], .22)


def item(im, x, y, cx_off, rx, blur=45, op=.8):
    contact(img, x + cx_off, y + im.height - int(im.height * .12), rx, rx * .14, .7)
    shadow(img, im, x, y, blur, op, 45)
    put(img, im, x, y)


item(refri, 90, 1300, 380, 330)                 # atrás, à esquerda
item(pao, 1080, 1330, 520, 470)                 # atrás, à direita
item(dog, 260, 1690, 760, 700)                  # frente, no centro
item(torta, 1470, 2130, 320, 300)               # frente, à direita

# ---------------- etiquetas de preço ----------------


def tag(nome, sub, valor, x, y, rot=0):
    w, h = 640, 320
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 20 + w, 20 + h], 34, fill=INK + (240,), outline=Y + (255,), width=6)
    d.text((52, 36), nome, font=font('Oswald[wght].ttf', 48, 'Bold'), fill=CR + (255,))
    if sub:
        d.text((52, 92), sub, font=font('Oswald[wght].ttf', 40, 'Bold'), fill=Y + (255,))
    if valor:
        reais, cent = (valor.split(',') + ['00'])[:2]
        fr, fc, fs = font('Anton-Regular.ttf', 160), font('Anton-Regular.ttf', 70), font('Anton-Regular.ttf', 62)
        d.text((52, 196), 'R$', font=fs, fill=Y + (255,))
        d.text((148, 140), reais, font=fr, fill=Y + (255,))
        d.text((158 + d.textlength(reais, font=fr), 162), ',' + cent, font=fc, fill=Y + (255,))
    else:
        d.text((52, 150), 'R$ __', font=font('Anton-Regular.ttf', 140), fill=Y + (255,))
    im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(24)))
    put(img, sh, x + 16, y + 26, .8)
    put(img, im, x, y)


TGY = 2770
for i, (nm, sub, k) in enumerate((('CACHORRO-QUENTE', '+ REFRI', 'cachorro'),
                                  ('PÃO C/ LINGUIÇA', '+ REFRI', 'pao'),
                                  ('TORTA DE FRANGO', '', 'torta'))):
    tag(nm, sub, PRECO.get(k), 50 + i * 690, TGY)

# ---------------- data + chamada (assinatura do Guilherme: bloco inclinado) ----------------
blk = Image.new('RGBA', (1700, 380), (0, 0, 0, 0))
d = ImageDraw.Draw(blk)
fd = font('Oswald[wght].ttf', 140, 'Bold')
tw = d.textlength(DATA, font=fd)
d.rectangle([0, 0, tw + 90, 200], fill=Y + (255,))
d.text((45, 18), DATA, font=fd, fill=INK + (255,))
fa = font('ArchivoBlack-Regular.ttf', 74)
t2 = 'LOGO APÓS O CULTO'
d.rectangle([60, 200, 60 + d.textlength(t2, font=fa) + 80, 330], fill=CR + (255,))
d.text((100, 218), t2, font=fa, fill=INK + (255,))
blk = blk.crop(blk.getbbox()).rotate(-3, expand=True, resample=Image.BICUBIC)
bs = Image.new('RGBA', blk.size, (0, 0, 0, 0))
bs.putalpha(blk.split()[3].filter(ImageFilter.GaussianBlur(20)))
BX, BY = (W - blk.width) // 2, 3130
put(img, bs, BX + 16, BY + 22, .7)
put(img, blk, BX, BY)

# ---------------- acabamento ----------------
dust = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/016.jpg', W, H))
img = screen(img, dust * np.array([1, .85, .6]), .06)
img = np.clip(img + rng.normal(0, .018, (H, W, 1)).astype(np.float32), 0, 1)
Image.fromarray((img * 255).astype(np.uint8)).save(OUT)
