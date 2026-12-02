"""Thumbnail do Faltam 2 (desenho próprio, diferente do vídeo) que vira o QUADRO 0 do vídeo (miniatura do WhatsApp).
Foto cheia do abraço (y217), "2" gigante laranja ATRÁS das pessoas, FALTAM / DIAS grandes, info pequena.
uso: python3 camp/contagem/faltam2/thumb.py <thumb.png>"""
import sys
import numpy as np
from PIL import Image, ImageFilter
OUT = sys.argv[1]
sys.argv = [sys.argv[0], '/dev/null']
import importlib.util
sp = importlib.util.spec_from_file_location('f2', 'camp/contagem/faltam2/faltam2.py'); f2 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(f2)
f3, W, H, xx, yy = f2.f3, f2.W, f2.H, f2.xx, f2.yy
arr, box, size, dp = f3.foto('y217', .5, .42, 1.0)
img = f3.enquadra(arr, 1.0)
m = f3.mascara('y217', box, size)
m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((arr.shape[1], arr.shape[0]))).astype(np.float32) / 255
m = f3.enquadra(np.repeat(m[..., None], 3, -1), 1.0)[..., 0]
base = img.copy()
# fundo um pouco mais escuro para o 2 saltar
img = img * .62
# 2 gigante laranja, atrás das pessoas, com sombra suave
g = f3.tm('2', 1700, 0)
x2, y2 = (W - g.shape[1]) // 2 + 60, 260
a = f3.place(g, x2, y2)
sh = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30))).astype(np.float32) / 255
img = img * (1 - sh[..., None] * .5)
img = img * (1 - a[..., None]) + f2.LAR * a[..., None]
# pessoas na frente do 2 (com a luz original)
img = img * (1 - m[..., None]) + base * m[..., None]
# degradê embaixo para o texto
grad = np.clip((yy - 1250) / 500, 0, 1)[..., None] ** 1.2
img = img * (1 - grad * .85) + np.array([.03, .05, .07]) * grad * .85
# FALTAM em cima (caixa creme)
fal = f3.tm('FALTAM', 190, -.02)
a = f3.place(fal, (W - fal.shape[1]) // 2, 90)
img = img * (1 - a[..., None]) + f2.CRE * a[..., None]
# DIAS embaixo + info
d = f3.tm('DIAS', 260, -.03)
a = f3.place(d, (W - d.shape[1]) // 2, 1500)
img = img * (1 - a[..., None]) + f2.CRE * a[..., None]
mm = f3.tmask('EXPANSÃO CAMP  ·  4 · 5 · 6 DE DEZEMBRO', f3.fnt('Inter.ttf', 38, 'Bold'), 3)
a = f3.place(mm, (W - mm.shape[1]) // 2, 1500 + d.shape[0] + 50)
img = img * (1 - a[..., None]) + f2.LAR * a[..., None]
img = img * f3.VIG + f3.GRAIN[0] * .6
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(OUT)
print('ok', OUT)
