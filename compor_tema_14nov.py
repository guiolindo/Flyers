# Projetor 14/11 com acabamento: o título (camada renderizada de tema-14nov.html, fiel ao flyer)
# sobre fundo preto com luz de palco, multidão sutil, névoa, brilho dourado, grão e vinheta.
# uso: python3 compor_tema_14nov.py camada_titulo.png saida.png
import sys
import numpy as np
from PIL import Image, ImageFilter, ImageOps

W, H = 1920, 1080
PK = 'assets/packs/'
GOLD = np.array([240, 181, 69]) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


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


# fundo: quase preto azulado-quente
img = np.ones((H, W, 3), np.float32) * np.array([6, 6, 8]) / 255

# multidão de mãos levantadas, bem escura, só na base
crowd = f32(cover(PK + 'Acervo pessoal/Pessoas em igrejas/igreja-louvando-a-deus.jpg', W, 620, oy=.6)).mean(-1, keepdims=True)
crowd = np.clip((crowd - .5) * 1.5 + .5, 0, 1) * np.array([1, .9, .75]) * .22
m = np.clip((np.arange(620)[:, None, None] - 120) / 380, 0, 1)
img[H - 620:] = img[H - 620:] * (1 - m) + crowd * m

# feixes de luz de palco vindos de cima
beams = np.zeros((H, W), np.float32)
for cx, ang, w in ((560, .38, 120), (960, 0, 150), (1360, -.38, 120)):
    d = np.abs((xx - cx) - (yy + 80) * ang)
    beams += np.clip(1 - d / (w + yy * .35), 0, 1) ** 2 * np.clip(1 - yy / 1000, 0, 1)
beams = np.asarray(Image.fromarray((np.clip(beams, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(28))).astype(np.float32) / 255
img = screen(img, beams[..., None] * np.array([1, .9, .72]), .22)

# brilho dourado atrás do título
img = screen(img, radial(960, 470, 1050, 380, 1.8)[..., None] * GOLD, .38)

# névoa na base
fog = f32(cover(PK + 'Fumaça, névoa e poeira/Resource Boy - Fog Textures/104.jpg', W, 520, oy=.8)) * np.array([1, .92, .8])
fm = np.clip((np.arange(520)[:, None, None]) / 520, 0, 1)
img[H - 520:] = screen(img[H - 520:], fog * fm, .35)

# vinheta (antes do título, para não apagar as letras)
img *= np.clip(1.25 - np.sqrt(((xx / W - .5) * 1.2) ** 2 + (yy / H - .45) ** 2) * 1.25, .3, 1)[..., None]

# título (camada transparente): sombra, gradiente leve e textura discreta
t = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(np.float32) / 255
a = t[..., 3:4]
sh = np.asarray(Image.fromarray((a[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))).astype(np.float32)[..., None] / 255
img = img * (1 - sh * .75)
grad = np.clip(1.06 - (yy / H) * .12, .92, 1)[..., None]                 # luz vindo de cima nas letras
grunge = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/016.jpg', W, H)).mean(-1, keepdims=True)
rgb = np.clip(t[..., :3] * grad * (1 - grunge * .1), 0, 1)
img = img * (1 - a) + rgb * a
# brilho suave das letras (bloom)
bloom = np.asarray(Image.fromarray((np.clip(rgb * a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30))).astype(np.float32) / 255
img = screen(img, bloom, .22)

# flare dourado fino passando sob "EXPANSÃO"
flare = f32(cover(PK + 'Overlays de luz — usar em TelaScreen/Resource-Boy-Lens-Flare-Overlays/08.jpg', W + 400, 360))[:, 0:W]
fm = np.zeros((H, W, 3), np.float32)
fy = 640
fm[fy - 180:fy + 180] = flare
img = screen(img, fm * radial(960, fy, 1100, 200, .8)[..., None], .55)

# poeira, grão, vinheta
dust = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/007.jpg', W, H))
img = screen(img, dust * np.array([1, .9, .7]), .05)
img = np.clip(img + np.random.default_rng(1).normal(0, .022, (H, W, 1)), 0, 1)
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(sys.argv[2])
