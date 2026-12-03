"""Thumbnail do Faltam 1 (quadro 0 do vídeo). Fórmula diferente da do 2 (pedido do Guilherme): o "1" é uma PORTA DE LUZ
aberta no escuro — ele é a fonte; a luz vaza em volta e cai no chão à frente. Sem pessoas; o 1 no centro (Status do WhatsApp).
uso: python3 camp/contagem/faltam1/thumb.py <thumb.png>"""
import sys
import numpy as np
from PIL import Image, ImageFilter
OUT = sys.argv[1]
sys.argv = [sys.argv[0], '/dev/null']
import importlib.util
sp = importlib.util.spec_from_file_location('f2', 'camp/contagem/faltam2/faltam2.py'); f2 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(f2)
f3, W, H, xx, yy, LAR, CRE = f2.f3, f2.W, f2.H, f2.xx, f2.yy, f2.LAR, f2.CRE


def blur(a, r):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255


img = np.zeros((H, W, 3), np.float32) + np.array([.02, .035, .05])
# parede e chão: o horizonte fica na base do 1
g = f3.tm('1', 1350, 0)
x1, y1 = (W - g.shape[1]) // 2 + 30, 300
base = y1 + g.shape[0]
img[base:] = np.array([.03, .05, .065])
face = f3.place(g, x1, y1)
# luz derramada no chão (trapézio que abre para a frente, a partir da porta)
xs = np.where(face.sum(0) > 0)[0]
xa, xb = xs.min(), xs.max()
haste = np.where(face.sum(0) > face.sum(0).max() * .9)[0]
ha, hb = haste.min(), haste.max()
prof = np.clip((yy - base) / (H - base), 0, 1)
meio = (ha + hb) / 2
larg = (hb - ha) / 2 * (1 + prof * 3.2)
chao = ((yy >= base) & (np.abs(xx - meio) <= larg)).astype(np.float32) * (1 - prof) ** 1.4
chao = blur(chao, 10)
img = 1 - (1 - img) * (1 - chao[..., None] * np.array([1, .78, .55]) * .55)
# brilho em volta (vários raios), luz quente
for r, k in ((12, .55), (45, .35), (140, .25)):
    img = 1 - (1 - img) * (1 - blur(face, r)[..., None] * np.array([1, .72, .42]) * k)
# dentro do 1: núcleo branco-quente que vira laranja perto das bordas
nucleo = blur(face, 28) * face
cor = LAR * (1 - nucleo[..., None]) + np.array([1, .96, .88]) * nucleo[..., None]
img = img * (1 - face[..., None]) + np.clip(cor * 1.05, 0, 1) * face[..., None]
# moldura escura fina (o batente da porta) para o desenho do 1 ficar nítido
bat = np.clip(blur(face, 3) - face, 0, 1) * 1.6
img = img * (1 - np.clip(bat, 0, 1)[..., None] * .5)
# FALTAM em cima, DIA embaixo, info
fal = f3.tm('FALTAM', 180, -.02)
a = f3.place(fal, (W - fal.shape[1]) // 2, 90)
img = img * (1 - a[..., None]) + CRE * a[..., None]
d = f3.tm('DIA', 230, -.03)
yd = base + 120
sh = blur(f3.place(d, (W - d.shape[1]) // 2, yd + 10), 14)
img = img * (1 - sh[..., None] * .7)
a = f3.place(d, (W - d.shape[1]) // 2, yd)
img = img * (1 - a[..., None]) + CRE * a[..., None]
mm = f3.tmask('AMANHÃ  ·  EXPANSÃO CAMP  ·  4 · 5 · 6 DEZ', f3.fnt('Inter.ttf', 34, 'Bold'), 3)
a = f3.place(mm, (W - mm.shape[1]) // 2, yd + d.shape[0] + 50)
img = img * (1 - a[..., None]) + LAR * a[..., None]
img = img * f3.VIG + f3.GRAIN[0] * .5
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(OUT)
print('ok', OUT)
