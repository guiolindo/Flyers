"""Preto e branco tratado (nao e filtro): mistura de canais, pele com poro e volume, claro segurado, preto cheio, grao fino.  uso: pb.py <coloridas> <peles> <saida> <lado|0> nomes..."""
import sys, os, cv2, numpy as np
from suave import abre
from visual import grava
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(float(s), .3)); r_ = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1)); GF = lambda a, r, e: cv2.ximgproc.guidedFilter(a.astype(np.float32), a.astype(np.float32), int(r), e)


def pb(v, pm):
    k = max(v.shape[:2]) / 1800; x = v.astype(np.float32) / 255; pele = G(np.maximum(pm[..., 0], pm[..., 1]), 3 * k); g = x @ np.float32([.22, .56, .22])          # verde e azul mostram a textura que o vermelho apaga na pele
    ro = pm[..., 1] > .5; md = float(np.median(g[ro])) if ro.sum() > 200 else .55; g = g * (1 - pele + pele * np.clip(.6 / max(md, .05), .72, 1.25))
    b = GF(g, 30 * k, 8e-3); f = GF(g, 2 * k + 1, 6e-4); alto = b - np.maximum(b - .62, 0) * .45; g = alto + (f - b) * (1.35 + .15 * pele) + (g - f) * (1.3 - .5 * pele)
    g = g + .045 * np.sin((g.clip(0, 1) - .5) * 2 * np.pi) - .02; g = np.where(g > .84, .84 + .12 * (1 - np.exp(-(g - .84) / .12)), g); h, w = g.shape
    g = g + G(np.random.default_rng(9).normal(0, 1, (h, w)).astype(np.float32), .7 * max(1, k)) * .014 * max(1, k) ** .5; g = g.clip(0, 1)[..., None]; return ((g * np.float32([1.004, 1, .988])).clip(0, 1) * 255 + .5).astype(np.uint8)


if __name__ == '__main__':
    e, pp, s, lado, *so = sys.argv[1:]; os.makedirs(s, exist_ok=True)
    for n in so:
        v = abre(f'{e}/{n}'); t = int(lado) / max(v.shape[:2]) if int(lado) else 1; v = cv2.resize(v, None, fx=t, fy=t, interpolation=cv2.INTER_AREA) if t != 1 else v
        pm = cv2.resize(cv2.imread(f'{pp}/{n[:-4]}.png'), v.shape[1::-1]).astype(np.float32) / 255; grava(pb(v, pm), f'{e}/{n}', f'{s}/{n[:-4]}_PB.JPG'); print(n, flush=True)
