"""Textura da planta (o papel azul onde a maquete fica): grade + planta baixa do templo com cotas, em linhas claras.
uso: python3 planta_textura.py saida.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
S = 4096
im = Image.new('RGB', (S, S), (21, 32, 43))
d = ImageDraw.Draw(im)
for i in range(0, S, 64):
    d.line([(i, 0), (i, S)], fill=(44, 62, 82) if i % 320 else (60, 84, 108), width=2 if i % 320 else 3)
    d.line([(0, i), (S, i)], fill=(44, 62, 82) if i % 320 else (60, 84, 108), width=2 if i % 320 else 3)
L = (220, 228, 236)
cx, cy = S // 2, S // 2
# planta baixa do templo (vista de cima), maior que a maquete, para aparecer em volta dela
w, h = 2600, 1500
d.rectangle([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], outline=L, width=7)
d.rectangle([cx - w // 2 + 90, cy - h // 2 + 90, cx + w // 2 - 90, cy + h // 2 - 90], outline=L, width=4)
for k in range(4):
    x = cx - 870 + k * 580
    d.ellipse([x - 95, cy + h // 2 - 330, x + 95, cy + h // 2 - 140], outline=L, width=6)
# cotas
def cota(x0, y0, x1, y1, txt):
    d.line([(x0, y0), (x1, y1)], fill=L, width=4)
    for (x, y) in ((x0, y0), (x1, y1)):
        d.line([(x - 18, y + 18), (x + 18, y - 18)], fill=L, width=5)
cota(cx - w // 2, cy - h // 2 - 220, cx + w // 2, cy - h // 2 - 220, '')
cota(cx + w // 2 + 220, cy - h // 2, cx + w // 2 + 220, cy + h // 2, '')
for a in range(0, 360, 30):
    pass
im = im.filter(ImageFilter.GaussianBlur(.6))
a = np.asarray(im).astype(np.float32)
a += np.random.default_rng(3).normal(0, 4, a.shape[:2])[..., None]
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(sys.argv[1])
print('ok')
