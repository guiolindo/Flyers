# Flyer do Vitor, receita tirada das referências (RGNR em Concerto, Obreiros, Identidade, Lâmpada):
# - fundo = várias FOTOS de culto em duotom (não efeitos), mescladas com máscaras suaves
# - retícula (halftone) + grão sobre o fundo
# - cópia fantasma grande do preletor ao fundo
# - palavra da marca gigante e apagada no topo
# - preletor grande e nítido; título serifado+condensado cruzando o tronco
# - informações pequenas e limpas; faixa clara de rodapé
# uso: python3 compor_vitor_v2.py saida.png
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 2160, 2700
AC = 'assets/packs/Acervo pessoal/Pessoas em igrejas/'
TEX = 'assets/packs/Texturas/'
FONT = '/root/.local/share/fonts/'
YEL = np.array([245, 183, 10]) / 255
CREAM = (243, 232, 208)


def f32(im):
    return np.asarray(im.convert('RGB')).astype(np.float32) / 255


def cover(path, w, h, ox=.5, oy=.5, zoom=1.0, flip=False):
    im = Image.open(path).convert('RGB')
    if flip:
        im = ImageOps.mirror(im)
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = int((im.width - w) * ox), int((im.height - h) * oy)
    return im.crop((x, y, x + w, y + h))


def duotone(rgb, dark, light, contrast=1.2, gamma=1.0):
    L = (rgb * [.3, .59, .11]).sum(-1, keepdims=True)
    L = np.clip((L - .5) * contrast + .5, 0, 1) ** gamma
    return np.array(dark) / 255 * (1 - L) + np.array(light) / 255 * L


def radial(w, h, cx, cy, rx, ry, p=1.6):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
    return np.clip(1 - d, 0, 1) ** p


def blend_at(base, layer, mask, x=0, y=0, mode='normal', op=1.0):
    h, w = layer.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    l = layer[y0 - y:y1 - y, x0 - x:x1 - x]
    m = mask[y0 - y:y1 - y, x0 - x:x1 - x][..., None] * op
    b = base[y0:y1, x0:x1]
    if mode == 'screen':
        r = 1 - (1 - b) * (1 - l)
    elif mode == 'multiply':
        r = b * l
    else:
        r = l
    base[y0:y1, x0:x1] = b * (1 - m) + r * m
    return base


def over_rgba(base, im, x, y, op=1.0):
    a = np.asarray(im).astype(np.float32) / 255
    return blend_at(base, a[..., :3], a[..., 3], x, y, op=op)


def font(name, size, var=None):
    f = ImageFont.truetype(FONT + name, size)
    if var:
        f.set_variation_by_name(var)
    return f


DARK, MID, LIGHT = (10, 9, 8), (70, 56, 30), (226, 205, 160)

# ---------- 1. fundo: fotos de culto em duotom ----------
img = np.ones((H, W, 3), np.float32) * np.array(DARK) / 255

# multidão de mãos levantadas, metade de baixo
a = duotone(f32(cover(AC + 'igreja-louvando-a-deus.jpg', W, 1500, oy=.4)), DARK, LIGHT, 1.25, 1.15)
m = np.clip((np.arange(1500)[:, None] - 150) / 650, 0, 1) * np.ones((1, W))
img = blend_at(img, a, m, 0, 1200, op=.42)

# homem orando, canto superior esquerdo
b = duotone(f32(cover(AC + 'culto-em-igreja-nos-estados-unidos.jpg', 1300, 1100, ox=.25)), DARK, LIGHT, 1.3, 1.1)
img = blend_at(img, b, radial(1300, 1100, 560, 520, 760, 620, 1.2), -180, 300, op=.38)

# silhuetas com luz de palco, canto superior direito
c = duotone(f32(cover(AC + 'louvor na igreja (1).jpg', 1300, 1000, flip=True)), DARK, LIGHT, 1.2, .95)
img = blend_at(img, c, radial(1300, 1000, 700, 420, 760, 600, 1.2), 1000, 150, op=.42)

# ---------- 2. cópia fantasma do preletor (grande, à direita) ----------
pes = Image.open('assets/preletor-14nov.png').convert('RGBA')
g = pes.resize((1500, round(pes.height * 1500 / pes.width)), Image.LANCZOS)
ga = np.asarray(g).astype(np.float32) / 255
gm = ga[..., 3] * np.clip(1 - np.arange(ga.shape[0])[:, None] / (ga.shape[0] * .75), 0, 1)
img = blend_at(img, duotone(ga[..., :3], DARK, LIGHT, 1.1), gm, 1080, 260, op=.2)

# ---------- 3. retícula + palavra da marca gigante apagada ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
dots = (np.sin(xx * np.pi / 7) * np.sin(yy * np.pi / 7)) > .35
img = np.where(dots[..., None], img * .86, img)

lay = Image.new('L', (W, 900), 0)
d = ImageDraw.Draw(lay)
fg = font('Anton-Regular.ttf', 560)
for i, yoff in enumerate((-150, 330)):
    t = 'EXPANSÃO'
    d.text(((W - d.textlength(t, font=fg)) / 2 + (i * 220 - 110), yoff), t, font=fg, fill=255)
gm = np.asarray(lay).astype(np.float32) / 255 * np.clip(1 - np.arange(900)[:, None] / 900, 0, 1)
img = blend_at(img, np.ones((900, W, 3)) * np.array(LIGHT) / 255, gm, 0, 0, op=.07)

# luz quente de palco atrás do preletor (como RGNR em Concerto)
glow = radial(W, H, W * .55, 760, 900, 800, 1.8)[..., None] * np.array([1, .62, .22])
img = 1 - (1 - img) * (1 - glow * .55)
leak = f32(cover('assets/packs/Overlays de luz — usar em TelaScreen/Resource Boy - Light Leak Overlays/049.jpg', W, 1400)) * np.array([1, .7, .3])
img[:1400] = 1 - (1 - img[:1400]) * (1 - leak * .3 * radial(W, 1400, W, 0, 1500, 1300, 1.)[..., None])
# vinheta antes dos textos
vig = np.clip(1.15 - np.sqrt(((xx / W - .5) * 1.1) ** 2 + ((yy / H - .45)) ** 2) * 1.05, 0, 1)
img *= vig[..., None]

# ---------- 4. preletor (grande, nítido) com sombra de contato ----------
PW = 1640
p = pes.resize((PW, round(pes.height * PW / pes.width)), Image.LANCZOS)
pa = np.asarray(p).astype(np.float32) / 255
rgb, al = pa[..., :3], pa[..., 3]
Lp = rgb.mean(-1, keepdims=True)
rgb = np.clip(rgb * .9 + Lp * np.array([1.04, .93, .78]) * .1, 0, 1)      # puxa para a cor da cena
rgb = np.clip((rgb - .5) * 1.06 + .5, 0, 1) * .97
p = Image.fromarray((np.dstack([rgb, al]) * 255).astype(np.uint8), 'RGBA')
PX, PY = (W - PW) // 2 + 30, 470
sh = np.asarray(p.split()[3].filter(ImageFilter.GaussianBlur(45))).astype(np.float32) / 255
img = blend_at(img, np.zeros((*sh.shape, 3)), sh, PX + 30, PY + 50, op=.8)
img = over_rgba(img, p, PX, PY)

# ---------- 5. título cruzando o tronco ----------
TY = 1235
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
fs = font('CormorantGaramond[wght].ttf', 190, 'Bold')
t1 = 'CULTO'
tw1 = d.textlength(t1, font=fs)
spacing = 34
total = tw1 + spacing * (len(t1) - 1)
x = (W - total) / 2
for ch in t1:
    d.text((x, TY), ch, font=fs, fill=CREAM + (255,)); x += d.textlength(ch, font=fs) + spacing
ft = font('Anton-Regular.ttf', 430)
t2 = 'EXPANSÃO'
d.text(((W - d.textlength(t2, font=ft)) / 2, TY + 150), t2, font=ft, fill=CREAM + (255,))
# textura de papel/grunge dentro da letra
tex = f32(cover(TEX + 'Resource Boy - Grunge Textures/007.jpg', W, H)).mean(-1)
la = np.asarray(lay).astype(np.float32) / 255
la[..., 3] *= 1 - .35 * tex
la[..., :3] *= (1 - .25 * tex)[..., None]
shadow = Image.fromarray((la[..., 3] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(28))
img = blend_at(img, np.zeros((H, W, 3)), np.asarray(shadow).astype(np.float32) / 255, 0, 14, op=.75)
img = blend_at(img, la[..., :3], la[..., 3], 0, 0)

# ---------- 6. informações ----------
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
logo = Image.open('assets/logo-expansao-oficial-branco.png').convert('RGBA')
logo = logo.resize((470, round(470 * logo.height / logo.width)), Image.LANCZOS)
ipda = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ipda = ipda.resize((120, round(120 * ipda.height / ipda.width)), Image.LANCZOS)
gx = (W - (470 + 60 + 120)) // 2
lay.alpha_composite(logo, (gx, 150))
d.line([(gx + 470 + 30, 130), (gx + 470 + 30, 260)], fill=CREAM + (120,), width=3)
lay.alpha_composite(ipda, (gx + 470 + 60, 140))

fl = font('CormorantGaramond[wght].ttf', 66, 'SemiBold')
fn = font('CormorantGaramond[wght].ttf', 104, 'Bold')
d.text((170, 940), 'PRELETOR', font=fl, fill=tuple((YEL * 255).astype(int)) + (255,))
d.text((165, 1000), 'Vitor', font=fn, fill=CREAM + (255,))

# linha de data no estilo "31 DE OUTUBRO  18H  HORÁRIO ESPECIAL"
fsm = font('Montserrat[wght].ttf', 50, 'ExtraBold')
fbig = font('Anton-Regular.ttf', 260)
DY = 2075
big = '18H'
bw = d.textlength(big, font=fbig)
d.text(((W - bw) / 2, DY), big, font=fbig, fill=CREAM + (255,))
l1, l2 = '14 DE NOVEMBRO', 'SÁBADO'
d.text(((W - bw) / 2 - 50 - d.textlength(l1, font=fsm), DY + 140), l1, font=fsm, fill=CREAM + (255,))
d.text(((W + bw) / 2 + 50, DY + 140), l2, font=fsm, fill=CREAM + (255,))
img = over_rgba(img, lay, 0, 0)

# ---------- 7. faixa clara de rodapé ----------
FH = 260
bar = np.ones((FH, W, 3), np.float32) * np.array([243, 232, 205]) / 255
img[H - FH:] = bar
lay = Image.new('RGBA', (W, FH), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
f1 = font('Montserrat[wght].ttf', 46, 'ExtraBold')
f2 = font('Montserrat[wght].ttf', 38, 'SemiBold')
ink = (28, 24, 18, 255)
d.text((120, 62), 'R. VL-6, 1000 · NOVA CONTAGEM', font=f1, fill=ink)
d.text((120, 130), 'CONTAGEM - MG', font=f2, fill=ink)
r1, r2 = 'SETORIAL NOVA CONTAGEM', 'PASTOR RESP.: PB. JOSÉ MARCOS'
d.text((W - 120 - d.textlength(r1, font=f1), 62), r1, font=f1, fill=ink)
d.text((W - 120 - d.textlength(r2, font=f2), 130), r2, font=f2, fill=ink)
img = over_rgba(img, lay, 0, H - FH)

# ---------- 8. acabamento: grão, vinheta, cor final ----------
noise = np.random.default_rng(7).normal(0, .045, (H, W, 1)).astype(np.float32)
img[:H - FH] = np.clip(img[:H - FH] + noise[:H - FH], 0, 1)
# sombras levemente frias, altas luzes quentes (contraste de temperatura)
L = img.mean(-1, keepdims=True)
img = np.clip(img + (1 - L) * np.array([-.01, .0, .02]) * .6 + L * np.array([.02, .008, -.015]), 0, 1)
Image.fromarray((img * 255).astype(np.uint8)).save(sys.argv[1] if len(sys.argv) > 1 else 'vitor-v2.png')
