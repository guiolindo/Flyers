"""Leva a foto da estrada (dia, céu azul) para o NASCER DO SOL: céu em degradê (azul-marinho → laranja no horizonte),
sol no ponto de fuga da estrada, luz quente rasante no campo, sombras frias. Recorte A5 retrato em volta da estrada.
uso: python3 tratar.py <foto> <saida.jpg> <x_fuga 0..1> <y_horizonte 0..1>"""
import sys
import numpy as np
from PIL import Image, ImageFilter

src, out = sys.argv[1], sys.argv[2]
VX, VY = float(sys.argv[3]), float(sys.argv[4])
im = Image.open(src).convert('RGB')
w, h = im.size
cw = int(h * 148.5 / 210)
x0 = int(np.clip(VX * w - cw * .5, 0, w - cw))
im = im.crop((x0, 0, x0 + cw, h))
W, H = 1754, 2480
im = im.resize((W, H), Image.LANCZOS)
a = np.asarray(im).astype(np.float32) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vx = (VX * w - x0) / cw * W
vy = VY * H
L = (a * [.3, .59, .11]).sum(-1, keepdims=True)
# máscara do céu: azul e claro, acima do horizonte (suavizada)
sky = np.clip((a[..., 2:3] - a[..., 0:1] - .05) / .15, 0, 1) * (yy[..., None] < vy + 20)
sky = np.maximum(sky, (yy[..., None] < vy - 60).astype(np.float32) * .0)
sky = np.asarray(Image.fromarray((sky[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)[..., None] / 255
# céu novo: degradê vertical (alto azul-marinho → âmbar no horizonte), nuvens preservadas pela luminância
t = np.clip(yy / vy, 0, 1)[..., None]
top, mid, hor = np.array([.11, .16, .26]), np.array([.55, .38, .40]), np.array([1.0, .66, .34])
grad = np.where(t < .55, top + (mid - top) * (t / .55), mid + (hor - mid) * ((t - .55) / .45))
clouds = np.clip((L - .55) / .45, 0, 1)
sky_new = grad * (.85 + .35 * clouds) + clouds * np.array([1, .72, .5]) * .25
a = a * (1 - sky) + sky_new * sky
# chão: menos verde, mais dourado; contraste
g = a * (1 - sky)
Lg = (g * [.3, .59, .11]).sum(-1, keepdims=True)
warm = Lg + (g - Lg) * .5
warm = warm * np.array([1.16, .98, .70])
a = a * sky + np.clip(warm, 0, 1) * (1 - sky)
# luz do sol: brilho no ponto de fuga + luz rasante pela estrada
r = np.sqrt(((xx - vx) / W) ** 2 + ((yy - vy) / H * 1.3) ** 2)[..., None]
glow = np.exp(-r / .05) * 1.0 + np.exp(-r / .16) * .45 + np.exp(-r / .45) * .2
a = 1 - (1 - a) * (1 - np.clip(glow, 0, 1) * np.array([1, .78, .48]))
# disco do sol
disk = np.clip(1 - np.sqrt((xx - vx) ** 2 + (yy - vy + 8) ** 2)[..., None] / 34, 0, 1) ** .6
a = np.maximum(a, disk * np.array([1, .95, .85]))
# sombras frias em baixo (contraluz) e vinheta
fund = np.clip((yy - vy) / (H - vy), 0, 1)[..., None]
a = a * (1 - .45 * fund ** 1.4) + np.array([.08, .1, .16]) * .45 * fund ** 1.4
vig = np.clip(1.25 - np.sqrt(((xx / W - .5) * 1.2) ** 2 + ((yy / H - .45)) ** 2) * 1.05, .55, 1)[..., None]
a = a * vig
a = np.clip((a - .5) * 1.06 + .5, 0, 1)
Image.fromarray((a * 255).astype(np.uint8)).save(out, quality=94)
print('ok', round(vx), round(vy))
