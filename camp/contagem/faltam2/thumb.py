"""Thumbnail do Faltam 2 (sem fotos de pessoas, pedido do Guilherme) que vira o QUADRO 0 do vídeo (miniatura do WhatsApp).
Só tipografia e luz: fundo azul-petróleo da série com "CAMP" fantasma, "2" gigante laranja em placa (com espessura),
uma faixa de luz embaixo (a fonte que ilumina a base do 2), FALTAM / DIAS e a info pequena.
uso: python3 camp/contagem/faltam2/thumb.py <thumb.png>"""
import sys
import numpy as np
from PIL import Image, ImageFilter
OUT = sys.argv[1]
sys.argv = [sys.argv[0], '/dev/null']
import importlib.util
sp = importlib.util.spec_from_file_location('f2', 'camp/contagem/faltam2/faltam2.py'); f2 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(f2)
f3, W, H, xx, yy, LAR, CRE = f2.f3, f2.W, f2.H, f2.xx, f2.yy, f2.LAR, f2.CRE
img = np.zeros((H, W, 3), np.float32) + np.array([.035, .07, .09])
img = img + np.clip(1 - np.sqrt(((xx - W / 2) / 900) ** 2 + ((yy - 900) / 1000) ** 2), 0, 1)[..., None] * np.array([.03, .08, .1])
for y in (40, 330, 620, 910, 1200, 1490):                                       # CAMP fantasma (textura da série)
    a = f3.place(f3.tm('CAMP', 330, -.03), -20, y)
    img = img * (1 - a[..., None] * .4) + np.array([.07, .15, .18]) * a[..., None] * .4
# FALTAM
fal = f3.tm('FALTAM', 200, -.02)
a = f3.place(fal, (W - fal.shape[1]) // 2, 120)
img = img * (1 - a[..., None]) + CRE * a[..., None]
# 2 gigante em placa
g = f3.tm('2', 1450, 0)
x2, y2 = (W - g.shape[1]) // 2 - 20, 390
face = f3.place(g, x2, y2)
lado = np.zeros((H, W), np.float32)
for i in range(22, 0, -1):
    lado = np.maximum(lado, np.roll(np.roll(face, int(i * 1.3), 1), int(i * 2.2), 0) * (1 - i / 30))
lado = lado * (1 - face)
img = img * (1 - (lado > 0)[..., None] * .95) + (LAR * .38) * lado[..., None]
sombra = np.asarray(Image.fromarray((face * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40))).astype(np.float32) / 255
img = img * (1 - np.roll(sombra, 40, 0)[..., None] * .45 * (1 - face[..., None]))
grad = np.clip((yy - y2) / g.shape[0], 0, 1)[..., None]                       # a base do 2 recebe a luz da faixa
cor2 = LAR * (.82 + .3 * grad)
img = img * (1 - face[..., None]) + np.clip(cor2, 0, 1) * face[..., None]
# faixa de luz (fonte) logo abaixo do 2
fy = y2 + g.shape[0] + 95
luz = np.exp(-(((xx - W / 2) / 360) ** 6) - ((yy - fy) / 30) ** 2)[..., None]
luz2 = np.exp(-(((xx - W / 2) / 520) ** 2) - ((yy - fy) / 170) ** 2)[..., None]
img = 1 - (1 - img) * (1 - (luz * np.array([1, .92, .8]) + luz2 * LAR * .4))
# DIAS + info
d = f3.tm('DIAS', 230, -.03)
a = f3.place(d, (W - d.shape[1]) // 2, fy + 70)
img = img * (1 - a[..., None]) + CRE * a[..., None]
mm = f3.tmask('EXPANSÃO CAMP  ·  4 · 5 · 6 DE DEZEMBRO', f3.fnt('Inter.ttf', 36, 'Bold'), 3)
a = f3.place(mm, (W - mm.shape[1]) // 2, fy + 70 + d.shape[0] + 45)
img = img * (1 - a[..., None]) + CRE * .8 * a[..., None]
img = img * f3.VIG + f3.GRAIN[0] * .5
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(OUT)
print('ok', OUT)
