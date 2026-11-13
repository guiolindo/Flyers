# Flyer do Vitor v5 — hierarquia clara + fundo que chama atenção sem exagero.
# Hierarquia: 1) "EXPAN / SÃO" gigante  2) Vitor  3) data/hora  4) preletor  5) rodapé.
# Fundo amarelo da marca com vida: luz atrás do Vitor, foto de culto em duotom na base,
# retícula em degradê, poeira e a seta da marca — tudo em volume baixo, servindo ao título.
# uso: python3 compor_vitor_v5.py saida.png
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 2160, 2700
FONT = '/root/.local/share/fonts/'
AC = 'assets/packs/Acervo pessoal/Pessoas em igrejas/'
PK = 'assets/packs/'
Y = np.array([245, 183, 10]) / 255
YL = np.array([255, 214, 96]) / 255
YD = np.array([196, 128, 0]) / 255
INK = (30, 20, 8)
CR = (255, 244, 214)
FB = 2450                                      # topo do rodapé


def font(name, size, var=None):
    f = ImageFont.truetype(FONT + name, size)
    if var:
        f.set_variation_by_name(var)
    return f


def f32(im):
    return np.asarray(im.convert('RGB')).astype(np.float32) / 255


def cover(path, w, h, ox=.5, oy=.5, flip=False):
    im = Image.open(path).convert('RGB')
    if flip:
        im = ImageOps.mirror(im)
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = int((im.width - w) * ox), int((im.height - h) * oy)
    return im.crop((x, y, x + w, y + h))


def radial(cx, cy, rx, ry, p=1.6):
    return np.clip(1 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1) ** p


def put(base, rgba_im, x=0, y=0, op=1.0):
    a = np.asarray(rgba_im).astype(np.float32) / 255
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]
    m = s[..., 3:4] * op
    base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - m) + s[..., :3] * m
    return base


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# ---------- 1. fundo amarelo com luz ----------
img = Y * np.ones((H, W, 3))
img = img * (1 - .35 * np.clip(np.hypot(xx / W - .5, yy / H - .45) * 1.4, 0, 1))[..., None] \
    + YD * .35 * np.clip(np.hypot(xx / W - .5, yy / H - .45) * 1.4, 0, 1)[..., None]   # bordas mais escuras
glow = radial(1500, 1150, 1050, 1000, 1.5)[..., None]
img = img * (1 - glow * .7) + (YL * .6 + .4) * glow * .7                           # luz atrás do Vitor

# foto de culto (mãos levantadas) em duotom marrom-amarelo, multiplicada na base
ph = cover(AC + 'igreja-louvando-a-deus.jpg', W, 1300, oy=.5)
L = np.clip((f32(ph).mean(-1, keepdims=True) - .5) * 1.4 + .5, 0, 1)
duo = YD * .55 * (1 - L) + YL * L      # duotom só em tons de amarelo: dá textura sem escurecer os textos
m = np.clip((np.arange(1300)[:, None] - 250) / 700, 0, 1)[..., None]
img[FB - 1300:FB] = img[FB - 1300:FB] * (1 - m * .7) + img[FB - 1300:FB] * duo * m * .7

# raios de luz suaves saindo de trás do Vitor
rays = Image.new('L', (W, H), 0)
dr = ImageDraw.Draw(rays)
cxr, cyr = 1500, 1150
for k in range(28):
    a0 = np.radians(k * (360 / 28))
    a1 = a0 + np.radians(5)
    dr.polygon([(cxr, cyr), (cxr + 3000 * np.cos(a0), cyr + 3000 * np.sin(a0)),
                (cxr + 3000 * np.cos(a1), cyr + 3000 * np.sin(a1))], fill=255)
rm = np.asarray(rays.filter(ImageFilter.GaussianBlur(6))).astype(np.float32)[..., None] / 255
img = img * (1 - rm * .12 * radial(cxr, cyr, 1500, 1500, 1.0)[..., None]) + \
    (YL * .5 + .5) * rm * .12 * radial(cxr, cyr, 1500, 1500, 1.0)[..., None]

# retícula em degradê (pontos maiores nos cantos de baixo)
cell = 22
gx, gy = (xx % cell) - cell / 2, (yy % cell) - cell / 2
rad = (cell * .48) * np.clip(1 - radial(1300, 900, 1700, 1500, 1.0), 0, 1)
dot = (np.hypot(gx, gy) < rad)[..., None]
img = np.where(dot & (yy < FB)[..., None], img * .9, img)

# seta da marca, grande e vazada, atrás do Vitor
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
sx, sy, sw, sh, st = 1180, 760, 980, 1600, 300
pts = [(sx, sy), (sx + st, sy), (sx + sw, sy + sh / 2), (sx + st, sy + sh), (sx, sy + sh), (sx + sw - st, sy + sh / 2)]
d.polygon(pts, fill=tuple((YD * 255).astype(int)) + (110,))
d.line(pts + [pts[0]], fill=CR + (200,), width=8)
img = put(img, lay)

# ---------- 2. título gigante "EXPAN / SÃO" com textura ----------
TX, T1 = 95, 330
ft = font('Anton-Regular.ttf', 620)
tl = Image.new('L', (W, H), 0)
d = ImageDraw.Draw(tl)
b1 = d.textbbox((TX, T1), 'EXPAN', font=ft)
d.text((TX, T1), 'EXPAN', font=ft, fill=255)
b2 = d.textbbox((0, 0), 'SÃO', font=ft)
T2 = b1[3] + 45 - b2[1]
d.text((TX, T2), 'SÃO', font=ft, fill=255)
TITLE_BOTTOM = d.textbbox((TX, T2), 'SÃO', font=ft)[3]
tex = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/007.jpg', W, H)).mean(-1)
ta = np.asarray(tl).astype(np.float32) / 255 * (1 - .28 * tex)
tsh = np.asarray(tl.filter(ImageFilter.GaussianBlur(26))).astype(np.float32) / 255
img = img * (1 - tsh[..., None] * .35)
img = img * (1 - ta[..., None]) + np.array(INK) / 255 * ta[..., None]

# "Culto" manuscrito creme sobre o título
sc = Image.new('RGBA', (1100, 520), (0, 0, 0, 0))
ImageDraw.Draw(sc).text((30, 10), 'Culto', font=font('Bride.ttf', 330), fill=CR + (255,))
sc = sc.rotate(9, resample=Image.BICUBIC, center=(550, 260))
ss = Image.new('RGBA', sc.size, INK + (0,))
ss.putalpha(sc.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .6)))
img = put(img, ss, 70, 150)
img = put(img, sc, 55, 135)

# ---------- 3. Vitor na frente (à direita, sobrepondo o fim de "EXPAN") ----------
pes = Image.open('assets/vitor-sem-biblia.png').convert('RGBA')
PW = 1480
p = pes.resize((PW, round(pes.height * PW / pes.width)), Image.LANCZOS)
pa = np.asarray(p).astype(np.float32) / 255
ph_, pw_ = pa.shape[:2]
pa[..., 3] *= np.clip((ph_ - np.arange(ph_))[:, None] / 260, 0, 1)            # some suave embaixo
# luz quente vinda de trás (recorte) + leve aquecimento
A = Image.fromarray((pa[..., 3] * 255).astype(np.uint8))
inner = np.asarray(A.filter(ImageFilter.MinFilter(11)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255
edge = np.clip(pa[..., 3] - inner, 0, 1)[..., None] * np.clip(1 - np.arange(ph_)[:, None, None] / (ph_ * .7), 0, 1)
pa[..., :3] = np.clip(pa[..., :3] * np.array([1.02, 1.0, .96]) + edge * np.array([1, .8, .35]) * .45, 0, 1)
p = Image.fromarray((pa * 255).astype(np.uint8), 'RGBA')
PX, PY = W - PW + 120, FB - ph_ + 20
sh = Image.new('RGBA', p.size, INK + (0,))
sh.putalpha(p.split()[3].filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * .55)))
img = put(img, sh, PX - 40, PY + 30)
img = put(img, p, PX, PY)

# ---------- 4. informações ----------
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
logo = Image.open('assets/logo-expansao-oficial-preto.png').convert('RGBA')
logo = logo.resize((360, round(360 * logo.height / logo.width)), Image.LANCZOS)
lay.alpha_composite(logo, (W - 120 - 360, 110))
fl = font('Montserrat[wght].ttf', 40, 'ExtraBold')
d.text((W - 120 - d.textlength('NOVA CONTAGEM', font=fl), 200), 'NOVA CONTAGEM', font=fl, fill=INK + (255,))

# bloco de data (3º nível)
DX, DY = TX + 10, TITLE_BOTTOM + 70
fdate = font('Anton-Regular.ttf', 210)
bb = d.textbbox((0, 0), '14.11', font=fdate)
d.rectangle([DX, DY, DX + bb[2] + 70, DY + bb[3] - bb[1] + 60], fill=INK + (255,))
d.text((DX + 35, DY + 30 - bb[1]), '14.11', font=fdate, fill=tuple((Y * 255).astype(int)) + (255,))
DY2 = DY + bb[3] - bb[1] + 90
d.text((DX, DY2), 'SÁBADO  ·  ÀS 18H', font=font('Montserrat[wght].ttf', 66, 'Black'), fill=INK + (255,))
# preletor (4º nível)
d.text((DX, DY2 + 130), 'PRELETOR', font=font('Montserrat[wght].ttf', 44, 'Bold'), fill=INK + (255,))
d.text((DX - 4, DY2 + 175), 'Vitor', font=font('Montserrat[wght].ttf', 120, 'Black'), fill=INK + (255,))
print('título termina em', TITLE_BOTTOM, 'preletor termina em', DY2 + 175 + 150)
img = put(img, lay)

# ---------- 5. rodapé ----------
img[FB:] = np.array(INK) / 255
img[FB:FB + 8] = Y
lay = Image.new('RGBA', (W, H - FB), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
lw_ = Image.open('assets/logo-expansao-oficial-branco.png').convert('RGBA')
lw_ = lw_.resize((360, round(360 * lw_.height / lw_.width)), Image.LANCZOS)
lay.alpha_composite(lw_, (120, 95))
ip = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ip = ip.resize((140, round(140 * ip.height / ip.width)), Image.LANCZOS)
lay.alpha_composite(ip, (540, 50))
f1 = font('Montserrat[wght].ttf', 42, 'ExtraBold')
f2 = font('Montserrat[wght].ttf', 34, 'SemiBold')
d.text((740, 52), 'SETORIAL NOVA CONTAGEM', font=f1, fill=tuple((Y * 255).astype(int)) + (255,))
d.text((740, 106), 'R. VL-6, 1000 · NOVA CONTAGEM, CONTAGEM - MG', font=f2, fill=CR + (255,))
d.text((740, 154), 'PASTOR RESPONSÁVEL: PB. JOSÉ MARCOS', font=f2, fill=(200, 185, 150, 255))
img = put(img, lay, 0, FB)

# ---------- 6. acabamento ----------
dust = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/016.jpg', W, H))
img[:FB] = np.clip(img[:FB] * (1 - dust[:FB] * .12), 0, 1)
img = np.clip(img + np.random.default_rng(3).normal(0, .02, (H, W, 1)), 0, 1)
Image.fromarray((img * 255).astype(np.uint8)).save(sys.argv[1] if len(sys.argv) > 1 else 'vitor-v5.png')
