"""Correcoes de uma foto so, depois do acabamento. uso: pontuais.py <originais> <mascaras> <acabadas> <saida>"""
import sys, cv2, numpy as np
from PIL import Image, ImageOps
from visual import grava
from acabamento import r_
e, mm, ac, sd = sys.argv[1:]
abre = lambda p: np.asarray(ImageOps.exif_transpose(Image.open(p)).convert('RGB')).astype(np.float32) / 255
lab = lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2LAB)
sai = lambda L, n: grava((np.clip(cv2.cvtColor(L, cv2.COLOR_LAB2RGB), 0, 1) * 255 + .5).astype(np.uint8), f'{e}/{n}', f'{sd}/{n}')

n = 'IMG_7335.JPG'; a, o = lab(abre(f'{ac}/{n}')), lab(abre(f'{e}/{n}')); assert a.shape == o.shape           # vestido e bracos claros demais: devolve o detalhe da original
m = cv2.resize(cv2.imread(f'{mm}/{n[:-4]}.png', 0), a.shape[1::-1]).astype(np.float32)[..., None] / 255
a[..., :1] += (np.minimum(o[..., :1] * 1.02, 100) - a[..., :1]) * m; a[..., 1:] *= 1 - .12 * m; sai(a, n)

n = 'IMG_7180.JPG'; a = lab(abre(f'{ac}/{n}')); H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); xx /= W; yy /= H   # gola branca voltou amarela
h = np.degrees(np.arctan2(a[..., 2], a[..., 1])); w = r_(h, 78, 86) * r_(a[..., 0], 45, 60) * (1 - r_(np.hypot((xx - .15) / .11, (yy - .55) / .19), .85, 1.1))
w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), W / 1200); a[..., 1:] *= 1 - .68 * w[..., None]; sai(a, n)

n = 'IMG_6775.JPG'; a = lab(abre(f'{ac}/{n}')); H, W = a.shape[:2]                                            # luz verde do DJ no rosto
h = np.degrees(np.arctan2(a[..., 2], a[..., 1])) % 360; w = r_(h, 75, 100) * (1 - r_(h, 215, 240)) * (1 - r_(np.mgrid[0:H, 0:W][1] / W, .52, .62))
w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), W / 600); a[..., 1] += (6 - a[..., 1]) * w * .9; a[..., 2] += (9 - a[..., 2]) * w * .9
a[..., 1:] *= (.12 + .88 * r_(cv2.GaussianBlur(a[..., 0], (0, 0), W / 500), 8, 24))[..., None]; sai(a, n)              # paleto preto sem manchas de cor
