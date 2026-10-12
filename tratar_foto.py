# Tratamento da foto recortada da preletora: borda, cor e luz para a cena escura/quente.
import sys
import numpy as np
from PIL import Image, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
a = np.asarray(im).astype(np.float32) / 255
rgb, al = a[..., :3], a[..., 3]

# 1) Borda: recolhe 2px e suaviza (tira a franja do fundo antigo)
A = Image.fromarray((al * 255).astype(np.uint8))
A = A.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6))
A = A.point(lambda v: 0 if v < 70 else min(255, int((v - 70) * 255 / 150)))  # corta o "véu" semitransparente dos cachos soltos
al2 = np.asarray(A).astype(np.float32) / 255
# descontamina a cor perto da borda: puxa cor do interior (blur pesado ponderado pelo alfa)
core = (al2 > .98).astype(np.float32)
num = np.stack([np.asarray(Image.fromarray((rgb[..., c] * core * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))) for c in range(3)], -1) / 255
den = np.asarray(Image.fromarray((core * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)[..., None] / 255
inner = num / np.maximum(den, 1e-3)
edge = ((al2 > 0) & (al2 < .98))[..., None]
rgb = np.where(edge, np.minimum(inner, rgb), rgb)  # só escurece a franja clara do fundo antigo

# pontinhos claros do fundo antigo dentro do cabelo: troca pela mediana local
Limg = Image.fromarray((np.clip((rgb * [.299, .587, .114]).sum(-1), 0, 1) * 255).astype(np.uint8))
Lmed = np.asarray(Limg.filter(ImageFilter.MedianFilter(9))).astype(np.float32) / 255
Lpx = np.asarray(Limg).astype(np.float32) / 255
med = np.stack([np.asarray(Image.fromarray((rgb[..., c] * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9))) for c in range(3)], -1) / 255
speck = ((Lpx - Lmed > .25) & (Lmed < .3))[..., None]
rgb = np.where(speck, med, rgb)

# luminância
L = (rgb * [.299, .587, .114]).sum(-1, keepdims=True)

# 2) Tira o azul do cabelo/sombras e aquece as sombras
sh = np.clip(1 - L / .45, 0, 1)
sat = rgb - L
rgb = L + sat * (1 - .55 * sh)            # dessatura sombras azuladas
rgb = rgb + sh * np.array([.035, .012, -.03])  # sombra quente

# camisa branca puxando pro azul: neutraliza claros frios
cool = np.clip((rgb[..., 2:3] - rgb[..., 0:1] - .04) * 6, 0, 1) * np.clip((L - .25) / .2, 0, 1)
rgb = L + (rgb - L) * (1 - .9 * cool)
rgb = rgb + cool * (np.array([.04, .02, -.01]) + .12 * L)  # branco levemente quente e mais claro

# 3) Curva em S (contraste) e compressão das altas luzes (camisa branca)
def curve(x):
    x = np.clip(x, 0, 1)
    s = x + .10 * np.sin((x - .5) * np.pi) * (1 - abs(2 * x - 1)) * 1.6
    return np.clip(s, 0, 1)
rgb = curve(rgb)
hi = np.clip((L - .7) / .3, 0, 1)
rgb = rgb * (1 - .16 * hi) + hi * np.array([.02, .005, -.02])

# 4) Tom geral quente para casar com o fundo + leve abertura dos médios
rgb = rgb + .05 * np.clip(1 - abs(L - .4) / .3, 0, 1)
rgb = rgb * np.array([1.04, 1.0, .94])
# leve vibrance na pele (tons médios)
mid = np.clip(1 - abs(L - .5) / .3, 0, 1)
L2 = (rgb * [.299, .587, .114]).sum(-1, keepdims=True)
rgb = L2 + (rgb - L2) * (1 + .12 * mid)

# 5) Luz de recorte laranja vinda da direita (faixa/palco)
H, W = al2.shape
xs = np.linspace(0, 1, W)[None, :, None]
blur = np.asarray(Image.fromarray((al2 * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(28))).astype(np.float32)[..., None] / 255
rim = np.clip(al2[..., None] - blur - .15, 0, 1) * np.clip((xs - .5) / .5, 0, 1)
rgb = rgb + rim * np.array([.55, .25, .08]) * 0  # desligado: manchava os cachos

out = np.dstack([np.clip(rgb, 0, 1), al2])
Image.fromarray((out * 255).astype(np.uint8)).save(dst)
