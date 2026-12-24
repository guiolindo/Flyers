"""Flor em primeiro plano, bem definida: recorte em resolucao cheia da propria festa, desfoque leve de lente, luz da cena.
item: [foto, [x0,y0,x1,y1] em 1800, tamanho (fracao do lado maior), giro, x, y (0..1), desfoque em 1800, luz]"""
import cv2, numpy as np
from PIL import Image, ImageOps
from visual import disco, rampa
P = '/tmp/claude-0/s/400216165702/ponte3/full/'
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(s, .3))
def flor(v, itens):
    H, W = v.shape[:2]; L = max(H, W); k = L / 1800; s = (v.astype(np.float32) / 255) ** 2.2
    for foto, c, tam, giro, x, y, r, luz in itens:
        im = ImageOps.exif_transpose(Image.open(P + foto)).convert('RGB'); e = max(im.size) / 1800; p = np.asarray(im.crop([int(t * e) for t in c])).astype(np.float32) / 255
        lab = cv2.cvtColor(p, cv2.COLOR_RGB2LAB); hh, ww = p.shape[:2]; tom = lab.copy(); tom[..., 1] *= 1.12; tom[..., 2] *= .92; p = cv2.cvtColor(tom, cv2.COLOR_LAB2RGB).clip(0, 1); u = max(hh, ww) / 600
        verm = rampa(G(lab[..., 1], 2 * u), 14, 24); verde = rampa(G(-lab[..., 1], 2 * u), 6, 12) * rampa(G(lab[..., 0], 2 * u), 26, 40); a = np.maximum(verm, verde * .9).astype(np.float32); a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((int(9 * u) | 1,) * 2))
        yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); a = a * (1 - rampa(np.hypot((xx - ww / 2) / (ww / 2), (yy - hh / 2) / (hh / 2)), .82, 1.))
        esc = tam * L / max(hh, ww); M = cv2.getRotationMatrix2D((ww / 2, hh / 2), giro, esc); M[:, 2] += (x * W - ww / 2, y * H - hh / 2)
        pr = cv2.warpAffine(p ** 2.2 * a[..., None] * luz, M, (W, H), flags=cv2.INTER_AREA); aa = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_AREA); q = disco(max(1.2, r * k), .1); q /= q.sum()
        pr, aa = cv2.filter2D(pr, -1, q), np.clip(cv2.filter2D(aa, -1, q), 0, 1); s = s * (1 - aa[..., None]) + pr
    return ((s.clip(0, 1) ** (1 / 2.2)) * 255 + .5).astype(np.uint8)
