# Story da Cantina do Expansão — v2 "anúncio de lanchonete" usando os packs/acervo do Guilherme.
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
    s = Image.new('RGBA', im.size, (0, 0, 0, 0))
    s.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(blur)))
    put(base, s, x + dx, y + dy, op)


def food(path, width, rot=0):
    im = Image.open(path).convert('RGBA')
    im = im.crop(im.getbbox())
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    a = np.asarray(im).astype(np.float32) / 255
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
band = np.clip((band - .35) * 2.2, 0, 1) * np.clip(radial(W / 2, 2300, 1900, 1500, .6) * 2.2, 0, 1)   # amarelo chapado, sem meio-tom oliva
yc = np.array(Y) / 255
img = img * (1 - band[..., None] * .95) + yc * (.86 + .14 * paper.mean(-1, keepdims=True) / .5) * band[..., None] * .95
# retícula dentro da faixa
dots = (np.sin(xx * np.pi / 9) * np.sin(yy * np.pi / 9)) > .45
img = np.where((dots & (band > .5))[..., None], img * .86, img)

# fogo na base (quentinho)
fire = f32(cover(AC + 'Background/desktop-wallpaper-black-fire-group-flame-background-png.jpg', W, 1300, oy=1.0))
fire = np.asarray(Image.fromarray((fire * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
fm = np.zeros((H, W, 3), np.float32)
fm[1900:3200] = fire * np.clip(np.linspace(0, 1, 1300) * 2, 0, 1)[:, None, None]
img = screen(img, fm * radial(W / 2, 2750, 1500, 700, .8)[..., None], .75)

# anel de fogo atrás do cachorro-quente
ring = Image.open(AC + 'Elementos/—Pngtree—fire colored flaming circle outline_6040329.png').convert('RGBA').resize((1700, 1700), Image.LANCZOS)
ra = np.asarray(ring).astype(np.float32) / 255
rl = np.zeros((H, W, 3), np.float32)
rl[1180:2880, 230:1930] = ra[..., :3] * ra[..., 3:]
img = screen(img, rl, .55)

# luz quente central
img = screen(img, radial(W / 2, 2100, 1100, 900, 2.0)[..., None] * np.array([1, .6, .22]), .45)

# ================= 2. LANCHES =================
refri = food('assets/cantina/refrigerante.webp', 820, 0)
pao = food('assets/cantina/pao-com-linguica.png', 1080, -8)
torta = food('assets/cantina/torta-frango.webp', 700, -14)
dog = food('assets/cantina/cachorro-quente.webp', 1640, 8)

smk = f32(cover(PK + 'Fumaça, névoa e poeira/Resource Boy - Smoke Textures/06.jpg', 1500, 1300))
sm = np.zeros((H, W, 3), np.float32)
sm[1150:2450, 330:1830] = smk
img = screen(img, sm * radial(1080, 1750, 850, 650, 1.0)[..., None], .25)

for im, x, y in ((refri, 40, 1290), (pao, 1060, 1360)):
    soft_shadow(img, im, x, y, 45, .85)
    put(img, im, x, y)
soft_shadow(img, dog, 170, 1700, 50, .9, 20, 60)
put(img, dog, 170, 1700)
soft_shadow(img, torta, 1420, 2060, 40, .9)
put(img, torta, 1420, 2060)

# faíscas (fogos dourados, desfocados) subindo
for k, (fx, fy, fs, op) in enumerate(((-200, 1500, 1300, .45), (1300, 1250, 1100, .35), (500, 2500, 1400, .3))):
    fw = f32(cover(PK + f'Overlays de luz — usar em TelaScreen/Resource Boy - Fireworks Textures/{["04", "130", "06"][k]}.jpg', fs, fs))
    fw = np.asarray(Image.fromarray((fw * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255
    lay = np.zeros((H, W, 3), np.float32)
    x0, y0, x1, y1 = max(fx, 0), max(fy, 0), min(fx + fs, W), min(fy + fs, H)
    lay[y0:y1, x0:x1] = fw[y0 - fy:y1 - fy, x0 - fx:x1 - fx]
    img = screen(img, lay * np.array([1, .75, .4]), op)

# ================= 3. TÍTULO =================
TOP = 500
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ipda = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ipda = ipda.resize((round(150 * ipda.width / ipda.height), 150), Image.LANCZOS)
lay.alpha_composite(ipda, (130, TOP))
lg = Image.open('assets/logo-expansao-oficial-branco.png').convert('RGBA')
lg = lg.resize((440, round(440 * lg.height / lg.width)), Image.LANCZOS)
lay.alpha_composite(lg, (W - 130 - 440, TOP + 42))
put(img, lay, 0, 0)

ft = font('Anton-Regular.ttf', 440)
t = 'CANTINA'
d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
tw = d0.textlength(t, font=ft)
TX, TY = int((W - tw) / 2), TOP + 170
m = Image.new('L', (W, 800), 0)
ImageDraw.Draw(m).text((TX, 0), t, font=ft, fill=255)
m = m.rotate(4, resample=Image.BICUBIC, center=(W / 2, 400))
ma = np.asarray(m).astype(np.float32) / 255
# volume 3D: camadas deslocadas em amarelo escuro → preto
depth = 26
img[TY + 40:TY + 840] *= 1 - np.asarray(m.filter(ImageFilter.GaussianBlur(40))).astype(np.float32)[..., None] / 255 * .8
for k in range(depth, 0, -1):
    c = (np.array(YD) / 255) * (1 - k / depth * .75)
    sl = img[TY + k:TY + k + 800, k:W]
    a = ma[:, :W - k, None]
    img[TY + k:TY + k + 800, k:W] = sl * (1 - a) + c * a
tex = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/016.jpg', W, 800)).mean(-1, keepdims=True)
face = np.array(CR) / 255 * np.clip(1.05 - np.linspace(0, .22, 800)[:, None, None], 0, 1) * (1 - tex * .12)
img[TY:TY + 800] = img[TY:TY + 800] * (1 - ma[..., None]) + face * ma[..., None]

# pincelada amarela + "do Expansão" em manuscrito preto
br = Image.open(AC + 'Elementos/pngegg (6).png').convert('RGBA')
br = br.resize((1350, round(br.height * 1350 / br.width) + 120), Image.LANCZOS)
bra = np.asarray(br).astype(np.float32) / 255
bri = Image.fromarray(np.dstack([np.broadcast_to(np.array(Y, np.float32) / 255, bra.shape[:2] + (3,)), bra[..., 3]]).__mul__(255).astype(np.uint8), 'RGBA')
bri = bri.rotate(4, expand=True, resample=Image.BICUBIC)
BRX, BRY = (W - bri.width) // 2 + 120, TY + 470
soft_shadow(img, bri, BRX, BRY, 20, .6, 10, 18)
put(img, bri, BRX, BRY)
sc = Image.new('RGBA', (1300, 400), (0, 0, 0, 0))
ImageDraw.Draw(sc).text((30, 0), 'do Expansão', font=font('Bride.ttf', 230), fill=INK + (255,))
sc = sc.crop(sc.getbbox()).rotate(4, expand=True, resample=Image.BICUBIC)
put(img, sc, BRX + (bri.width - sc.width) // 2, BRY + (bri.height - sc.height) // 2 + 6)

# ================= 4. PREÇOS (adesivos inclinados) =================


def sticker(nome, sub, valor, x, y, rot, r=270):
    s = 2 * r + 60
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = s // 2
    pts = []
    for i in range(36):                                   # selo estrelado
        a = i * math.pi / 18
        rr = r if i % 2 == 0 else r * .9
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=INK + (255,))
    d.ellipse([cx - r * .8, cy - r * .8, cx + r * .8, cy + r * .8], outline=Y + (255,), width=7)
    lim = r * 1.25
    sz = 46
    while ImageDraw.Draw(Image.new('L', (1, 1))).textlength(nome, font=font('Oswald[wght].ttf', sz, 'Bold')) > lim:
        sz -= 2
    fn, fsb = font('Oswald[wght].ttf', sz, 'Bold'), font('Oswald[wght].ttf', 40, 'Bold')
    d.text((cx - d.textlength(nome, font=fn) / 2, cy - 150), nome, font=fn, fill=CR + (255,))
    if sub:
        d.text((cx - d.textlength(sub, font=fsb) / 2, cy - 98), sub, font=fsb, fill=Y + (255,))
    reais, cent = ((valor or '__').split(',') + ['00'])[:2]
    fr, fc, fs = font('Anton-Regular.ttf', 200), font('Anton-Regular.ttf', 74), font('Anton-Regular.ttf', 60)
    wr = d.textlength(reais, font=fr)
    x0 = cx - (wr + 140) / 2 + 40
    d.text((x0 - 80, cy + 8), 'R$', font=fs, fill=Y + (255,))
    d.text((x0, cy - 70), reais, font=fr, fill=Y + (255,))
    d.text((x0 + wr + 6, cy - 40), ',' + cent, font=fc, fill=Y + (255,))
    im = im.rotate(rot, resample=Image.BICUBIC)
    soft_shadow(img, im, x, y, 22, .85, 12, 24)
    put(img, im, x, y)


sticker('CACHORRO-QUENTE', '+ REFRI', PRECO.get('cachorro'), 60, 2480, 10)
sticker('PÃO C/ LINGUIÇA', '+ REFRI', PRECO.get('pao'), 1500, 1820, -10, 255)
sticker('TORTA DE FRANGO', '', PRECO.get('torta'), 1580, 2610, -6, 215)

# ================= 5. DATA =================
blk = Image.new('RGBA', (1800, 400), (0, 0, 0, 0))
d = ImageDraw.Draw(blk)
fd = font('Oswald[wght].ttf', 118, 'Bold')
tw = d.textlength(DATA, font=fd)
d.rectangle([0, 0, tw + 80, 170], fill=INK + (255,))
d.text((40, 14), DATA, font=fd, fill=Y + (255,))
fa = font('ArchivoBlack-Regular.ttf', 62)
t2 = 'LOGO APÓS O CULTO'
d.rectangle([50, 170, 50 + d.textlength(t2, font=fa) + 70, 280], fill=CR + (255,))
d.text((85, 186), t2, font=fa, fill=INK + (255,))
blk = blk.crop(blk.getbbox()).rotate(-3, expand=True, resample=Image.BICUBIC)
BX, BY = (W - blk.width) // 2, 2860
soft_shadow(img, blk, BX, BY, 20, .8)
put(img, blk, BX, BY)

# endereço (pílula preta com pino), acima da área que o Instagram cobre
ft1, ft2 = font('Oswald[wght].ttf', 50, 'Bold'), font('Oswald[wght].ttf', 42, 'Medium')
l1, l2 = 'SETORIAL NOVA CONTAGEM  ·  R. VL-6, 1000', 'Nova Contagem, Contagem - MG'
dd = ImageDraw.Draw(Image.new('L', (1, 1)))
pw = int(max(dd.textlength(l1, font=ft1), dd.textlength(l2, font=ft2))) + 200
pil = Image.new('RGBA', (pw, 170), (0, 0, 0, 0))
d = ImageDraw.Draw(pil)
d.rounded_rectangle([0, 0, pw - 1, 169], 40, fill=INK + (235,), outline=Y + (255,), width=4)
cx, cy = 70, 85                                           # pino de localização
d.ellipse([cx - 26, cy - 46, cx + 26, cy + 6], fill=Y + (255,))
d.polygon([(cx - 22, cy - 6), (cx + 22, cy - 6), (cx, cy + 40)], fill=Y + (255,))
d.ellipse([cx - 10, cy - 30, cx + 10, cy - 10], fill=INK + (255,))
d.text((130, 22), l1, font=ft1, fill=Y + (255,))
d.text((130, 92), l2, font=ft2, fill=CR + (255,))
PX_, PY_ = (W - pw) // 2, BY + blk.height + 25
soft_shadow(img, pil, PX_, PY_, 16, .7, 8, 14)
put(img, pil, PX_, PY_)
print('endereço termina em y', PY_ + 170, '(story seguro até ~3440)')

# ================= 6. ACABAMENTO =================
dust = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/007.jpg', W, H))
img = screen(img, dust * np.array([1, .85, .6]), .05)
img = np.clip(img + rng.normal(0, .02, (H, W, 1)).astype(np.float32), 0, 1)
Image.fromarray((img * 255).astype(np.uint8)).save(OUT)
