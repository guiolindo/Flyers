# Flyer do culto Expansão (Preletor Vitor) composto em camadas, como no Photoshop:
# fundo fotográfico + luz/fumaça/névoa em modo Tela + pessoa integrada + título com textura
# + tratamento de cor único no final.  uso: python3 compor_vitor.py saida.png
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 2160, 2700
P = 'assets/packs/'
AC = P + 'Acervo pessoal/'
LUZ = P + 'Overlays de luz — usar em TelaScreen/'
FUM = P + 'Fumaça, névoa e poeira/'
TEX = P + 'Texturas/'
FONT = '/root/.local/share/fonts/'
AMARELO = (245, 183, 10)


# ---------- utilitários de camada ----------
def f32(im):
    return np.asarray(im.convert('RGB')).astype(np.float32) / 255


def cover(path, w, h, ox=.5, oy=.5, zoom=1.0):
    im = Image.open(path).convert('RGB')
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = int((im.width - w) * ox), int((im.height - h) * oy)
    return im.crop((x, y, x + w, y + h))


def place(canvas_size, im, x, y):
    """coloca uma imagem RGB numa tela preta do tamanho do flyer (para mesclar em Tela)."""
    c = Image.new('RGB', canvas_size, 'black')
    c.paste(im, (x, y))
    return c


def feather(im, f=.25):
    """escurece as bordas de uma camada (para Tela) e evita cortes retos."""
    a = f32(im); h, w = a.shape[:2]
    y = np.clip(np.minimum(np.arange(h), h - 1 - np.arange(h)) / (h * f), 0, 1)[:, None]
    x = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / (w * f), 0, 1)[None, :]
    m = (y * x) ** 1.5
    return Image.fromarray((a * m[..., None] * 255).astype(np.uint8))


def screen(base, top, op=1.0):
    return base + (1 - (1 - base) * (1 - top) - base) * op


def multiply(base, top, op=1.0):
    return base + (base * top - base) * op


def overlay(base, top, op=1.0):
    r = np.where(base < .5, 2 * base * top, 1 - 2 * (1 - base) * (1 - top))
    return base + (r - base) * op


def softlight(base, top, op=1.0):
    r = (1 - 2 * top) * base * base + 2 * top * base
    return base + (r - base) * op


def over(base, rgba, x=0, y=0, op=1.0):
    """alpha-composite normal de uma imagem RGBA em (x, y)."""
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer.alpha_composite(rgba, (x, y))
    a = np.asarray(layer).astype(np.float32) / 255
    al = a[..., 3:4] * op
    return base * (1 - al) + a[..., :3] * al


def levels(a, black=0., white=1., gamma=1.):
    return np.clip(((a - black) / (white - black)), 0, 1) ** (1 / gamma)


def font(name, size, var=None):
    f = ImageFont.truetype(FONT + name, size)
    if var:
        f.set_variation_by_name(var)
    return f


# ---------- 1. fundo: palco com mãos levantadas ----------
bg = f32(cover(AC + 'Pessoas em igrejas/igreja-louvando-a-deus.jpg', W, H, ox=.5, oy=.35, zoom=1.0)
         .filter(ImageFilter.GaussianBlur(5)))
# grade do fundo: escuro, puxado para o âmbar
L = bg.mean(-1, keepdims=True)
bg = L * np.array([1.05, .78, .48]) * .85 + bg * .15
bg = levels(bg, .10, .92, .85) * .55
# escurece o topo e a base para dar palco
yy = np.linspace(0, 1, H)[:, None, None]
bg *= (0.45 + .55 * np.clip(1 - abs(yy - .55) / .55, 0, 1) ** .6)
img = bg

# ---------- 2. luz de palco vindo de cima ----------
leak = f32(cover(LUZ + 'Resource Boy - Light Leak Overlays/049.jpg', W, 1500, oy=0))
leak = leak * np.array([1, .75, .35])
img = screen(img, f32(place((W, H), feather(Image.fromarray((leak * 255).astype(np.uint8)), .35), 0, -250)), .5)
rays = Image.open(AC + 'Elementos/pngwing.com (22).png').convert('RGBA')
rays = rays.resize((1700, round(1700 * rays.height / rays.width)))
r2 = ImageOps.mirror(rays)
ra = np.asarray(rays).astype(np.float32)/255; ra[...,:3]*=np.array([1,.8,.45]); rays=Image.fromarray((ra*255).astype(np.uint8),'RGBA'); r2=ImageOps.mirror(rays)
img = over(img, rays, -350, -120, .38)
img = over(img, r2, W - 1350, -120, .38)

# ---------- 3. palavra gigante atrás da pessoa ----------
title = Image.new('L', (W, 760), 0)
d = ImageDraw.Draw(title)
ft = font('Anton-Regular.ttf', 520)
tw = d.textlength('EXPANSÃO', font=ft)
d.text(((W - tw) / 2, 20), 'EXPANSÃO', font=ft, fill=255)
TY = 760
grunge = Image.open(TEX + 'Resource Boy - Grunge Textures/007.jpg').convert('L').resize((W, 760))
mask = np.asarray(title).astype(np.float32) / 255
mask *= 1 - .55 * (np.asarray(grunge).astype(np.float32) / 255)   # textura "comendo" a letra
grad = np.linspace(1, .62, 760)[:, None, None] * np.array([1, .96, .9])  # branco quente descendo
tl = np.dstack([grad.repeat(W, 1), mask[..., None]])
title_rgba = Image.fromarray((np.clip(tl, 0, 1) * 255).astype(np.uint8), 'RGBA')
# sombra suave da palavra no fundo
sh = Image.new('RGBA', (W, 760), (0, 0, 0, 0))
sh.putalpha(title.filter(ImageFilter.GaussianBlur(30)).point(lambda v: v * .7))
img = over(img, sh, 18, TY + 30)
img = over(img, title_rgba, 0, TY, .92)

# ---------- 4. fumaça atrás da pessoa ----------
smoke = cover(FUM + 'Resource Boy - Smoke Textures/06.jpg', 1400, 1000)
smoke_t = f32(smoke) * np.array([1, .82, .55])
img = screen(img, f32(place((W, H), feather(Image.fromarray((smoke_t * 255).astype(np.uint8))), -250, 1050)), .38)
smoke2 = ImageOps.mirror(cover(FUM + 'Resource Boy - Smoke Textures/09.jpg', 1300, 1000))
smoke2_t = f32(smoke2) * np.array([1, .82, .55])
img = screen(img, f32(place((W, H), feather(Image.fromarray((smoke2_t * 255).astype(np.uint8))), 1050, 1000)), .34)

# ---------- 5. pessoa integrada ----------
pes = Image.open('assets/preletor-14nov.png').convert('RGBA')
PW = 1560
pes = pes.resize((PW, round(pes.height * PW / pes.width)), Image.LANCZOS)
pa = np.asarray(pes).astype(np.float32) / 255
rgb, al = pa[..., :3], pa[..., 3:4]
# cor da cena na pessoa: sombras âmbar, contraste e leve escurecimento embaixo
Lp = rgb.mean(-1, keepdims=True)
rgb = rgb * .82 + (Lp * np.array([1.06, .86, .6])) * .18
rgb = levels(rgb, .03, 1.0, .92) * .93
ph = rgb.shape[0]
rgb *= np.linspace(1.0, .72, ph)[:, None, None]
# luz de recorte quente vinda de cima (borda superior do contorno)
A = Image.fromarray((al[..., 0] * 255).astype(np.uint8))
inner = np.asarray(A.filter(ImageFilter.MinFilter(13)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32)[..., None] / 255
edge = np.clip(al - inner, 0, 1)
up = np.clip(1 - np.linspace(0, 1, ph) * 1.6, 0, 1)[:, None, None]
rgb = rgb + edge * up * np.array([1., .72, .3]) * .6
pes = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), al]) * 255).astype(np.uint8), 'RGBA')
PX, PY = (W - PW) // 2 + 40, 1010
# sombra de contato atrás/embaixo
cs = Image.new('RGBA', pes.size, (0, 0, 0, 0))
cs.putalpha(pes.split()[3].filter(ImageFilter.GaussianBlur(40)).point(lambda v: v * .75))
img = over(img, cs, PX + 25, PY + 45)
img = over(img, pes, PX, PY)

# ---------- 6. névoa no chão, na frente ----------
fog = cover(FUM + 'Resource Boy - Fog Textures/104.jpg', W, 900, oy=.8)
fog_t = f32(fog) * np.array([1, .85, .62])
img = screen(img, f32(place((W, H), feather(Image.fromarray((fog_t * 255).astype(np.uint8)), .3), 0, 1950)), .75)
# base escura para os textos do rodapé
yb = np.clip((yy - .80) / .2, 0, 1)
img = img * (1 - .78 * yb)

# ---------- 7. "Culto" manuscrito por cima + flare ----------
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
fs = font('Bride.ttf', 300)
d.text((150, TY - 210), 'Culto', font=fs, fill=AMARELO + (255,))
lay = lay.rotate(6, center=(500, TY), resample=Image.BICUBIC)
shd = Image.new('RGBA', (W, H), (0, 0, 0, 0))
shd.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * .8))
img = over(img, shd, 10, 16)
img = over(img, lay)
flare = cover(LUZ + 'Resource-Boy-Lens-Flare-Overlays/08.jpg', W + 600, 520)
img = screen(img, f32(place((W, H), feather(flare, .2), -300, TY - 120)), .8)

# ---------- 8. textos de informação ----------
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
logo = Image.open('assets/logo-expansao-oficial-branco.png').convert('RGBA')
logo = logo.resize((560, round(560 * logo.height / logo.width)), Image.LANCZOS)
lay.alpha_composite(logo, (132, 120))
fb = font('Montserrat[wght].ttf', 40, 'SemiBold')
txt = 'N O V A   C O N T A G E M'
d.text((W - 132 - d.textlength(txt, font=fb), 140), txt, font=fb, fill=(235, 225, 210, 255))
d.rectangle([W - 132 - d.textlength(txt, font=fb) - 150, 160, W - 132 - d.textlength(txt, font=fb) - 40, 164], fill=AMARELO + (255,))
# preletor
fl = font('Montserrat[wght].ttf', 44, 'Bold')
fn = font('Montserrat[wght].ttf', 120, 'ExtraBold')
d.text((132, 1540), 'P R E L E T O R', font=fl, fill=AMARELO + (255,))
d.text((126, 1590), 'Vitor', font=fn, fill=(255, 255, 255, 255))
# data em bloco amarelo
fd = font('Anton-Regular.ttf', 150)
fdd = font('Montserrat[wght].ttf', 52, 'Bold')
dy = 2245
d.rectangle([132, dy, 132 + 520, dy + 200], fill=AMARELO + (255,))
d.text((160, dy + 12), '14.11', font=fd, fill=(15, 12, 10, 255))
d.text((690, dy + 22), 'SÁBADO', font=fdd, fill=(255, 255, 255, 255))
d.text((690, dy + 92), 'ÀS 18 HORAS', font=fdd, fill=AMARELO + (255,))
# rodapé
ipda = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ipda = ipda.resize((190, round(190 * ipda.height / ipda.width)), Image.LANCZOS)
lay.alpha_composite(ipda, (W - 132 - 190, 2240))
fr = font('Montserrat[wght].ttf', 40, 'Bold')
fr2 = font('Montserrat[wght].ttf', 34, 'Medium')
lines = [('Setorial Nova Contagem', fr, AMARELO), ('R. VL-6, 1000 · Nova Contagem, Contagem - MG', fr2, (240, 235, 225)),
         ('PASTOR RESPONSÁVEL: PB. JOSÉ MARCOS', fr2, (190, 180, 165))]
y = 2490
for t, f, c in lines:
    d.text((132, y), t, font=f, fill=c + (255,)); y += 58
img = over(img, lay)

# ---------- 9. acabamento: textura, grão, vinheta e cor final ----------
gr = cover(TEX + 'Resource Boy - Grunge Textures/016.jpg', W, H)
img = screen(img, f32(gr), .12)
noise = np.random.default_rng(3).normal(.5, .5, (H, W, 1)).astype(np.float32).clip(0, 1)
img = overlay(img, np.repeat(noise, 3, -1), .06)
yv, xv = np.mgrid[0:H, 0:W].astype(np.float32)
vig = ((xv / W - .5) ** 2 * 1.2 + (yv / H - .5) ** 2) ** .5
img *= np.clip(1.12 - vig * 0.9, 0, 1)[..., None]
# curva final: pretos levemente quentes, altas luzes cremosas
img = levels(img, .0, .97, 1.0)
img = img * .97 + np.array([.025, .012, .0]) * (1 - img)
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(sys.argv[1] if len(sys.argv) > 1 else 'vitor-composto.png')
