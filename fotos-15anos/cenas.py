"""Fotos de ambiente/decoracao: cada foto tem a SUA receita (cenas.json), escrita depois de olhar para ela. Sempre a partir da original.
uso: cenas.py <originais> <enquadramento> <saida> <lado|0> nomes...
receita: ev | branco [x,y,forca] ponto que e branco de verdade | luz [[x,y,rx,ry,ev,calor]] | fora ev do que esta longe da 1a luz | brilho bloom das lampadas/neon
 clar contraste local | cor saturacao | quente tom geral | verde/roxo [forca,a,b] troca a cor de laser pela cor do lugar (area opcional [x0,y0,x1,y1]) | ceu [y0,y1,forca] azul de noite | gira graus | ruido"""
import cv2, numpy as np, os, sys, json
from PIL import Image
from suave import abre
from vestido import corte
from visual import grava
r_ = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(float(s), .3))
def GG(a, s):
    f = max(1, int(s / 6)); h, w = a.shape[:2]
    return cv2.resize(G(cv2.resize(a, (max(2, w // f), max(2, h // f)), interpolation=cv2.INTER_AREA), s / f), (w, h), interpolation=cv2.INTER_LINEAR)
def cena(o, c):
    H, W = o.shape[:2]; k = max(H, W) / 1800; g = lambda n, d: c.get(n, d)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); xx /= W; yy /= H
    x = (o.astype(np.float32) / 255) ** 2.2
    bp = np.percentile(cv2.resize(x, None, fx=.2, fy=.2, interpolation=cv2.INTER_AREA), .4) * g('nevoa', .8); x = np.maximum(x - bp, 0) / (1 - bp)
    if 'branco' in c:
        px, py, f = c['branco']; R = int(.012 * W); a = x[int(py * H) - R:int(py * H) + R, int(px * W) - R:int(px * W) + R].reshape(-1, 3); m = np.median(a, 0) + 1e-4; x = x * ((m.mean() / m) ** f)
    # luz: um campo em EV, macio, que respeita os objetos
    L = c.get('luz', []); E = np.full((H, W), g('ev', 0.), np.float32); cal = np.zeros((H, W), np.float32)
    for i, (cx, cy, rx, ry, ev, q) in enumerate(L):
        b = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) * .7); E += ev * b; cal += q * b
        if i == 0: E += g('fora', 0.) * (1 - np.exp(-(((xx - cx) / (rx * 1.35)) ** 2 + ((yy - cy) / (ry * 1.35)) ** 2) * .8))
    x = x * (2 ** E)[..., None]; q = (g('quente', .0) + cal)[..., None]; x = x * (1 + q * np.float32([.10, .012, -.13]))
    if g('brilho', 0):                                                                    # lampada e neon espalham luz em volta, como na lente
        l = x.max(2); s = x * r_(l, .75, 1.3)[..., None]; x = x + c['brilho'] * (.5 * GG(s, 14 * k) + .35 * GG(s, 50 * k) + .25 * GG(s, 150 * k))
    j = .55; x = np.where(x > j, j + (1 - j) * (1 - np.exp(-(x - j) / (1 - j))), x); r = x.clip(0, 1) ** (1 / 2.2)
    A = cv2.cvtColor(r.astype(np.float32), cv2.COLOR_RGB2LAB); y = A[..., 0] / 100; n = g('ruido', 1.)
    y1 = cv2.ximgproc.guidedFilter(y, y, max(2, int(1.6 * k)), 2.2e-4 * n); det = y - y1; y1 = (y1 + det * np.clip(.45 / max(n, .6), .15, .7)).astype(np.float32)
    for i in (1, 2): A[..., i] = cv2.ximgproc.guidedFilter(y1, A[..., i], max(3, int(6 * k)), 6e-4 * n)
    b1 = cv2.ximgproc.guidedFilter(y1, y1, int(28 * k), 1.2e-2); y1 = y1 + g('clar', .25) * (y1 - b1) * r_(y1, .04, .25)                    # contraste local sem halo
    y1 = y1.clip(0, 1); mu = .42; y1 = np.where(y1 < mu, mu * (np.maximum(y1, 0) / mu) ** g('contr', 1.10), 1 - (1 - mu) * ((1 - y1) / (1 - mu)) ** (1 + (g('contr', 1.10) - 1) * .8)); Y = y1 * 100
    hu = np.degrees(np.arctan2(A[..., 2], A[..., 1])); cr = np.hypot(A[..., 1], A[..., 2])
    for nome, c0 in (('verde', 155), ('roxo', -52), ('vermelho', 30)):
        for f, ta, tb, *ar in c.get(nome, []):
            d = np.abs((hu - c0 + 180) % 360 - 180); w = (1 - r_(d, 38, 62)) * r_(cr, 5, 13) * f
            if ar: x0, y0, x1, y2 = ar; w = w * r_(xx, x0 - .02, x0 + .02) * (1 - r_(xx, x1 - .02, x1 + .02)) * r_(yy, y0 - .02, y0 + .02) * (1 - r_(yy, y2 - .02, y2 + .02))
            w = G(w.astype(np.float32), 5 * k)[..., None]; A[..., 1:] += (np.float32([ta, tb]) - A[..., 1:]) * w
    for fx, fy, ax, ay, f in c.get('rosto', []):                                           # rosto com luz de festa: cor de pele por igual, sem mancha
        w = 1 - r_(np.hypot((xx - fx) / ax, (yy - fy) / ay), .7, 1.25); w = (w * f * r_(Y, 6, 22)).astype(np.float32)[..., None]; e = r_(Y, 5, 60); alvo = np.dstack([5 + 9 * e, 6 + 12 * e]); A[..., 1:] += (alvo + .2 * (A[..., 1:] - alvo) - A[..., 1:]) * w
    cr = np.hypot(A[..., 1], A[..., 2]); A[..., 1:] *= (1 + (g('cor', 1.12) - 1) * (1 - .7 * r_(cr, 38, 75)))[..., None]
    sm = 1 - r_(Y, 8, 45); A[..., 2] -= 2.2 * sm * r_(Y, 1, 8) * g('frio', 1.); A[..., 2] += 1.6 * r_(Y, 55, 90)       # sombra levemente fria, claro levemente quente
    if 'ceu' in c:
        y0, y9, f = c['ceu']; w = (1 - r_(yy, y0, y9)) * (1 - r_(G(Y.astype(np.float32), 6 * k), 9, 20)) * f; Y = Y + 9 * w * (.45 + .55 * yy / max(y9, .01)); A[..., 1] += 1.5 * w; A[..., 2] -= 17 * w; Y = Y + np.random.default_rng(3).normal(0, .35, Y.shape) * w
    Y = Y * (1 - g('vinheta', .16) * r_(np.hypot((xx - .5) * 2, (yy - .5) * 2), .65, 1.45)); s0 = Y - G(Y.astype(np.float32), 1.1 * k); Y = Y + .35 * np.clip(s0, -6, 6)
    A[..., 0] = np.clip(Y, 0, 100); r = (cv2.cvtColor(A.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1) * 255 + .5).astype(np.uint8)
    if g('gira', 0):
        t = c['gira']; z = np.radians(abs(t)); f = np.cos(z) + max(W / H, H / W) * np.sin(z); r = cv2.warpAffine(r, cv2.getRotationMatrix2D((W / 2, H / 2), t, f), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    assert np.isfinite(A).all(), 'valor invalido'
    return r
if __name__ == '__main__':
    e, va, sd, lado, *so = sys.argv[1:]; lado = int(lado); R = json.load(open('cenas.json')); os.makedirs(sd, exist_ok=True); cv2.setNumThreads(1)
    for n in so:
        o, v = abre(f'{e}/{n}'), abre(f'{va}/{n}'); h, w = v.shape[:2]; x, y = corte(n, o, v); o = o[y:y + h, x:x + w]
        if lado: t = lado / max(h, w); o = cv2.resize(o, (int(w * t), int(h * t)), interpolation=cv2.INTER_AREA)
        r = cena(o, R[n[:-4]])
        for q in (95, 93, 91, 89):
            grava(r, f'{e}/{n}', f'{sd}/{n}', q)
            if os.path.getsize(f'{sd}/{n}') < 7.25e6: break
        print(n, flush=True)
