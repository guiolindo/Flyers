"""Faltam 3 — quadros-chave do roteiro (animatic) para aprovação. Só fotos, uma linguagem visual.
Sistema de texto fixo: "3 dias de" (pequeno, em cima) + a palavra do momento (grande, embaixo).
uso: python3 camp/contagem/faltam3/quadros_chave.py <pasta_saida>"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
F = os.path.expanduser('~/.local/share/fonts/')
A = 'assets/camp/07_albuns/'
CRE, LAR, PRE = (246, 236, 220), (226, 99, 42), (11, 13, 16)


def grade(im):
    """unifica as fotos: paredes verdes de 2024 viram oliva neutro, luz quente, sombras para o azul-marinho; pele quase intocada."""
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    mx, mn = a.max(-1), a.min(-1)
    sat = (mx - mn) / (mx + 1e-6)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    verde = np.clip((g - np.maximum(r, b)) / .12, 0, 1) * np.clip(sat / .25, 0, 1)
    L = (a * [.3, .59, .11]).sum(-1, keepdims=True)
    neutro = L * np.array([1.02, .98, .9])
    a = a * (1 - verde[..., None] * .8) + neutro * verde[..., None] * .8
    a = L + (a - L) * .9
    sh = np.clip(1 - L / .4, 0, 1) ** 1.5
    a = a * (1 - sh * .15) + np.array([.11, .16, .22]) * sh * .15
    a = a + (L ** 2) * (np.array([1, .9, .78]) - .9) * .25
    a = np.clip((a - .5) * 1.08 + .5, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8))


def vertical(path, cx=.5, cy=.5, zoom=1.0):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    ch = int(h / zoom)
    cw = int(ch * 9 / 16)
    if cw > w:
        cw = w; ch = int(cw * 16 / 9)
    x0 = int(np.clip(cx * w - cw / 2, 0, w - cw)); y0 = int(np.clip(cy * h - ch / 2, 0, h - ch))
    return grade(im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS))


def sombra_txt(im, xy, txt, font, cor, anchor='la'):
    sh = Image.new('L', im.size, 0)
    ImageDraw.Draw(sh).text(xy, txt, font=font, fill=200, anchor=anchor)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    im.paste(Image.new('RGB', im.size, PRE), (0, 0), sh)
    ImageDraw.Draw(im).text(xy, txt, font=font, fill=cor, anchor=anchor)


def degrade(im, topo=.45, base=.7):
    a = np.asarray(im).astype(np.float32)
    y = np.linspace(0, 1, H)[:, None, None]
    k = np.clip((.22 - y) / .22, 0, 1) * topo + np.clip((y - .55) / .45, 0, 1) ** 1.3 * base
    a = a * (1 - k) + np.array(PRE) * k
    return Image.fromarray(a.astype(np.uint8))


f_top = ImageFont.truetype(F + 'InstrumentSerif-Italic.ttf', 88)
f_pal = ImageFont.truetype(F + 'InstrumentSerif-Italic.ttf', 215)
f_sml = ImageFont.truetype(F + 'Inter.ttf', 30); f_sml.set_variation_by_name('SemiBold')
MOM = [('1_palavra', A + 'a2025/a004.jpg', .5, .32, 1.25, 'Palavra.'),
       ('2_adoracao', A + 'y2024/y145.jpg', .5, .45, 1.0, 'Adoração.'),
       ('3_comunhao', A + 'y2024/y217.jpg', .5, .5, 1.0, 'Comunhão.')]
fotos = []
for nome, p, cx, cy, z, pal in MOM:
    im = degrade(vertical(p, cx, cy, z))
    sombra_txt(im, (80, 150), '3 dias de', f_top, CRE)
    sombra_txt(im, (66, 1510), pal, f_pal, CRE)
    ImageDraw.Draw(im).text((80, 1820), 'EXPANSÃO CAMP  ·  4 · 5 · 6 DE DEZEMBRO', font=f_sml, fill=(*CRE,))
    im.save(f'{OUT}/{nome}.jpg', quality=90)
    fotos.append(vertical(p, cx, cy, z))
# tríptico: os 3 momentos lado a lado (resumo dos 3 dias)
tri = Image.new('RGB', (W, H), PRE)
for i, f in enumerate(fotos):
    tw = W // 3
    tri.paste(f.crop(((W - tw) // 2, 0, (W - tw) // 2 + tw, H)), (i * tw + (2 if i else 0), 0))
for x in (W // 3, 2 * W // 3):
    ImageDraw.Draw(tri).rectangle((x - 2, 0, x + 2, H), fill=PRE)
tri = degrade(tri, .5, .5)
tri.save(f'{OUT}/4_triptico.jpg', quality=90)
# cartela: Faltam 3.
c = Image.new('RGB', (W, H), PRE)
a = np.asarray(c).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W]
g = np.clip(1 - np.sqrt(((xx - W / 2) / 700) ** 2 + ((yy - 820) / 650) ** 2), 0, 1)[..., None] ** 2
a = a + g * np.array(LAR) * .28
c = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(c)
d.text((W // 2, 430), 'Faltam', font=ImageFont.truetype(F + 'InstrumentSerif-Italic.ttf', 130), fill=CRE, anchor='mm')
d.text((W // 2, 900), '3', font=ImageFont.truetype(F + 'Anton-Regular.ttf', 760), fill=LAR, anchor='mm')
d.text((W // 2, 1330), 'dias.', font=ImageFont.truetype(F + 'InstrumentSerif-Italic.ttf', 150), fill=CRE, anchor='mm')
fi = ImageFont.truetype(F + 'Inter.ttf', 44); fi.set_variation_by_name('ExtraBold')
d.text((W // 2, 1520), '4 · 5 · 6  DE  DEZEMBRO', font=fi, fill=CRE, anchor='mm')
d.text((W // 2, 1585), 'SÍTIO RETIRO DAS PEDRAS  ·  RAVENA, SABARÁ/MG', font=f_sml, fill=(215, 205, 190), anchor='mm')
logo = Image.open('assets/camp/02_logos/expansao_camp_nova_contagem_laranja.png').convert('RGBA')
logo = logo.crop(logo.getbbox()); logo = logo.resize((380, round(logo.height * 380 / logo.width)), Image.LANCZOS)
c.paste(logo, ((W - 380) // 2, 1680), logo)
c.save(f'{OUT}/5_cartela.jpg', quality=90)
# folha única para o celular
fs = ['1_palavra', '2_adoracao', '3_comunhao', '4_triptico', '5_cartela']
ims = [Image.open(f'{OUT}/{n}.jpg').resize((432, 768)) for n in fs]
S = Image.new('RGB', (432 * 5 + 40, 768 + 20), (40, 40, 40))
for i, im in enumerate(ims):
    S.paste(im, (10 + i * 442, 10))
S.save(f'{OUT}/roteiro_quadros.jpg', quality=88)
print('ok')
