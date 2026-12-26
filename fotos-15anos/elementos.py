"""Elementos nas fotos dela sozinha no fim da festa: um elemento por cenario, sempre ATRAS dela, com a luz do elemento chegando no lugar e no contorno.
Parte da foto pronta (saida/unico/album) e da mascara; nao muda rosto, corpo nem roupa.   uso: elementos.py <saida> <lado|0> nomes..."""
import cv2, numpy as np, os, sys
from PIL import Image
from suave import abre
from luz import G, nuvem, r_, vivo
from visual import grava
B, M, O = 'saida/unico/album', 'saida/unico/mascaras', '/tmp/claude-0/s/400216165702/ponte3/full'
QUENTE, LUAR = np.float32([1, .60, .24]), np.float32([.55, .72, 1])
def grade(H, W): return np.mgrid[0:H, 0:W].astype(np.float32)
def pontos(H, W, ps):
    """soma de pontos de luz (x, y, raio px, forca): nucleo claro e halo curto"""
    nu, ha = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    for x, y, r, f in ps:
        R = int(r * 14) + 2; x0, x1, y0, y1 = max(0, int(x) - R), min(W, int(x) + R), max(0, int(y) - R), min(H, int(y) + R)
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.hypot(xx - x, yy - y) / r; nu[y0:y1, x0:x1] += f * np.exp(-d ** 2.4); ha[y0:y1, x0:x1] += f * (np.exp(-d / 2.2) * .22 * r_(14 - d, 0, 8))
    return nu, ha
class Cena:
    def __init__(s, v, m):
        s.H, s.W = v.shape[:2]; s.L = max(s.H, s.W); s.k = s.L / 1800; s.x = (v.astype(np.float32) / 255) ** 2.2; s.m = m; s.b = s.x.copy(); s.p = s.x.copy(); s.yy, s.xx = grade(s.H, s.W)
    def d(s, x, y): return np.hypot(s.xx - x * s.W, s.yy - y * s.H) / s.L
    def escurece(s, ev, sat=1.):
        t = G(s.m, 60 * s.k); s.b *= (2 ** (ev * (1 - .45 * t)))[..., None]; y = s.b.mean(2, keepdims=True); s.b = np.maximum(y + (s.b - y) * sat, 0)
    def borda(s, x, y, f, c):
        S = G(s.m, 7 * s.k); gx, gy = cv2.Sobel(S, 5, 1, 0), cv2.Sobel(S, 5, 0, 1); dx, dy = x * s.W - s.xx, y * s.H - s.yy
        q = np.clip(-(gx * dx + gy * dy) / ((np.hypot(gx, gy) + 1e-6) * (np.hypot(dx, dy) + 1)), 0, 1) * np.clip((1 - S) * 2.1, 0, 1); s.p *= 1 + (G(q.astype(np.float32), 1.5 * s.k) * f)[..., None] * c
    def fim(s, frio=0.):
        m = s.m[..., None]; y = s.b * (1 - m) + s.p * m; br = np.maximum(y - .75, 0); y += np.dstack([G(br[..., i], 12 * s.k) for i in range(3)]) * .35
        y = np.where(y > .75, .75 + .25 * (1 - np.exp(-(y - .75) / .25)), y).clip(0, 1) ** (1 / 2.2); g = G(np.random.default_rng(5).normal(0, 1, (s.H, s.W)).astype(np.float32), .6 * max(1, s.k)); return ((y + (g / g.std() * .0035)[..., None]).clip(0, 1) * 255 + .5).astype(np.uint8)
def vagalumes(s, n=64, sem=4, cor=(.80, 1., .22), ev=-.35):
    s.escurece(ev, 1.05); g = np.random.default_rng(sem); lv = G(s.m, 14 * s.k); ps = []
    while len(ps) < n:
        x, y = g.uniform(0, s.W), s.H * g.beta(1.5, 1.4)
        if lv[int(min(y, s.H - 1)), int(min(x, s.W - 1))] < .12: ps.append((x, y, s.k * (1.5 + 3.6 * g.random() ** 2.4), g.uniform(.35, 1.)))
    nu, ha = pontos(s.H, s.W, ps); c = np.float32(cor); il = G(nu, 38 * s.k); il = il / il.max(); s.b = s.b * (1 + 1.5 * il[..., None] * c) + nu[..., None] * (c * .55 + .45) * 1.1 + ha[..., None] * c * .55
def varal(s, linhas, ev=-.6, tam=1., passo=.085):
    """varal de lampadas de filamento pendurado atras dela"""
    s.escurece(ev, 1.02); ss = 1; fio = np.zeros((s.H, s.W), np.float32); vid, fil, soq = [np.zeros((s.H, s.W), np.float32) for _ in range(3)]; il = np.zeros((s.H, s.W), np.float32); g = np.random.default_rng(2); r = 11 * s.k * tam; P = lambda *q: tuple(int(round(t * 16)) for t in q)
    for x0, y0, x1, y1, sag in linhas:
        t = np.linspace(0, 1, 200); X, Y = (x0 + (x1 - x0) * t) * s.W, (y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)) * s.H; cv2.polylines(fio, [np.int32(np.stack([X, Y], 1) * 16)], False, 1., max(1, int(2.2 * s.k * tam)), cv2.LINE_AA, 4)
        for u in np.arange(passo * g.uniform(.2, .9), 1, passo):
            i = int(u * 199); a = g.uniform(-9, 9); ra = np.radians(a); cx, cy = X[i], np.interp(X[i], X, Y); ax = lambda q: (cx - np.sin(ra) * q, cy + np.cos(ra) * q)
            cv2.line(soq, P(*ax(0)), P(*ax(1.1 * r)), 1., max(1, int(.85 * r)), cv2.LINE_AA, 4); c = ax(2.5 * r); cv2.ellipse(vid, (P(*c), (0, 0), a) and P(*c), P(1.0 * r, 1.45 * r), a, 0, 360, 1., -1, cv2.LINE_AA, 4)
            cv2.ellipse(fil, P(*c), P(.42 * r, .85 * r), a, 0, 360, 1., -1, cv2.LINE_AA, 4); d = np.hypot(s.xx - c[0], s.yy - c[1]) / s.L; il += np.exp(-(d / .055) ** 1.2) * .9 + np.exp(-d / .16) * .10
    fil, borda = G(fil, .22 * r), G(vid, .12 * r); som = G(np.maximum(fio, soq), .6 * s.k)[..., None]; s.b = s.b * (1 + 1.7 * il[..., None] * QUENTE) * (1 - .88 * som)
    s.b = s.b * (1 - .55 * borda[..., None]) + borda[..., None] * QUENTE * .55 + fil[..., None] * np.float32([1.5, 1.15, .72]) + il[..., None] * QUENTE * .035
    s.p *= 1 + .10 * G(il, 60 * s.k)[..., None] * QUENTE
def microled(s, n=260, sem=7, ev=-.25, lim=.93):
    """fio de microled enrolado na trepadeira: so onde ha folha, seguindo galhos"""
    s.escurece(ev, 1.05); g = np.random.default_rng(sem); lv = G(s.m, 8 * s.k); f = cv2.cvtColor((s.x ** (1 / 2.2)).astype(np.float32), cv2.COLOR_RGB2LAB); folha = G(r_(f[..., 0], 9, 22), 10 * s.k); ps = []
    for _ in range(20):
        x, y, a = g.uniform(0, lim) * s.W, g.uniform(0, 1) * s.H, g.uniform(0, 6.28)
        for _ in range(26):
            a += g.normal(0, .55); x += np.cos(a) * 46 * s.k; y += np.sin(a) * 46 * s.k
            if not (0 <= x < s.W * lim and 0 <= y < s.H): a += 2.2; x, y = np.clip(x, 0, s.W * lim - 1), np.clip(y, 0, s.H - 1)
            if lv[int(y), int(x)] < .1 and folha[int(y), int(x)] > .12: ps.append((x, y, s.k * g.uniform(1.9, 3.3), g.uniform(.45, 1.)))
    nu, ha = pontos(s.H, s.W, ps[:n]); il = G(nu, 26 * s.k); il /= il.max(); s.b = s.b * (1 + 2.4 * il[..., None] * QUENTE) + nu[..., None] * np.float32([1.3, 1.05, .72]) + ha[..., None] * QUENTE * .8
def lanternas(s, ls, ev=-.15):
    """lanternas de papel penduradas nas arvores: (x, y, raio em fracao da largura, desfoque px)"""
    s.escurece(ev, 1.); il = np.zeros((s.H, s.W), np.float32)
    for x, y, r, bl in ls:
        X, Y, R = x * s.W, y * s.H, r * s.W; u, v = (s.xx - X) / R, (s.yy - Y) / (R * .90); d = np.hypot(u, v); a = np.clip((1 - d) * R / 1.5 + .5, 0, 1); z = np.sqrt(np.clip(1 - d ** 2, 0, 1)); g = np.random.default_rng(int(x * 1000))
        ner = np.arcsin(np.clip(v, -1, 1)) / (np.pi / 2); gomo = 1 - .20 * np.abs(np.cos(ner * np.pi * 6)) ** 14 * r_(z, .05, .4); papel = 1 + .05 * nuvem(s.H, s.W, int(x * 99), (40, 90)); miolo = np.exp(-(np.hypot(u * .9, v - .12) / .62) ** 2)
        c = (np.float32([.78, .33, .10]) * (.42 + .58 * z)[..., None] + miolo[..., None] * np.float32([.55, .50, .30])) * (gomo * papel)[..., None]
        capa = ((np.abs(u) < .30) & ((np.abs(v + .985) < .05) | (np.abs(v - .985) < .045))).astype(np.float32); fio = np.zeros_like(a); cv2.line(fio, (int(X), 0), (int(X), int(Y - R * .92)), 1., max(1, int(1.4 * s.k)), cv2.LINE_AA)
        d2 = d * r; il = np.exp(-(d2 / .075) ** 1.2) * .85 + np.exp(-d2 / .16) * .16
        s.b = s.b * (1 + 2.6 * il[..., None] * QUENTE) + (il * .020)[..., None] * QUENTE; q = lambda w: G(w.astype(np.float32), max(.5, bl * s.k)); fi, al, ca = q(fio)[..., None], q(a)[..., None], q(capa)[..., None]
        s.b = s.b * (1 - .8 * fi); s.b = s.b * (1 - al) + np.dstack([q(c[..., i] * a) for i in range(3)]); s.b = s.b * (1 - .93 * ca); s.borda(x, y, .35, QUENTE)
def luminaria(s, x, y, tam, chao, ev=-1.0):
    """luminaria pendente de metal sobre a mesa de sinuca, com o cone de luz caindo no pano"""
    w = tam * s.W; X, Y = x * s.W, y * s.H; P = lambda q: np.int32(np.array(q) * 16); px, py, rx, ry = chao; po = np.exp(-(((s.xx / s.W - px) / rx) ** 2 + ((s.yy / s.H - py) / ry) ** 2) ** 1.15); q = 2 ** (ev * (1 - po)); s.b *= q[..., None]; s.p *= (2 ** (.12 * ev * (1 - po)))[..., None]
    s.b *= 1 + .75 * po[..., None] * np.float32([1, .84, .60]); s.p *= 1 + .22 * po[..., None] * np.float32([1, .84, .60])
    dy = (s.yy - Y) / s.L; dx = np.abs(s.xx - X) / s.L; lar = .5 * w / s.L + np.maximum(dy, 0) * .75; cone = np.clip(1 - (dx / lar) ** 2.2, 0, 1) * np.exp(-np.maximum(dy, 0) / .13) * (dy > 0) * .085; s.b += G(cone.astype(np.float32), 5 * s.k)[..., None] * np.float32([1, .80, .50]); s.b += (np.exp(-np.hypot(dx, dy * 1.5) / .05) * .10)[..., None] * QUENTE
    h = .42 * w; cup = np.zeros((s.H, s.W), np.float32); t = np.linspace(-1, 1, 60); perf = [(X + a * .5 * w, Y - h * (1 - abs(a) ** 2.6) * .78 - h * .02) for a in t]; cv2.fillPoly(cup, [P(perf)], 1., cv2.LINE_AA, 4); cv2.rectangle(cup, (int(X - .055 * w), int(Y - h * 1.05)), (int(X + .055 * w), int(Y - h * .7)), 1., -1)
    cabo = np.zeros_like(cup); cv2.line(cabo, (int(X), 0), (int(X), int(Y - h)), 1., max(2, int(.016 * w)), cv2.LINE_AA); u = (s.xx - X) / (.5 * w); z = np.clip((Y - s.yy) / h, 0, 1); met = np.float32([.012, .040, .026]) * (.6 + 1.6 * np.exp(-((u + .38) / .16) ** 2) + .5 * z)[..., None]; bei = np.exp(-((s.yy - Y + .035 * h) / (.03 * h)) ** 2)[..., None] * np.float32([.30, .22, .11]); cup, cabo = G(cup, .9 * s.k)[..., None], G(cabo, .7 * s.k)[..., None]
    s.b = s.b * (1 - cabo) + cabo * .006; s.b = s.b * (1 - cup) + cup * (met + bei); boca = np.zeros(cup.shape[:2], np.float32); boca[:] = np.clip((1 - np.hypot(u / .97, (s.yy - Y) / (.052 * w))) * .052 * w + .5, 0, 1); lam = np.exp(-(u / .42) ** 2)[..., None]; boca = G(boca, .8 * s.k)[..., None]; s.b = s.b * (1 - boca) + boca * np.float32([1.2, .92, .55]) * (.28 + 1.1 * lam)
def estrelas(s, hor, n=420, sem=11, ev=.0):
    """ceu estrelado acima da linha da cidade"""
    s.escurece(ev, 1.05); g = np.random.default_rng(sem); lv = G(s.m, 9 * s.k); alt = 1 - r_(s.yy / s.H, hor - .10, hor); ps = []
    for _ in range(n):
        x, y = g.uniform(0, s.W - 1), g.uniform(0, hor) * s.H
        if lv[int(y), int(x)] < .06: ps.append((x, y, s.k * (.75 + 1.15 * g.random() ** 7), (.10 + .9 * g.random() ** 3.2) * (1 - .8 * (y / s.H / hor) ** 3)))
    nu, ha = pontos(s.H, s.W, ps); u = s.yy / s.H / hor; ceu = np.float32([.006, .014, .040]) * (.6 + 1.5 * np.clip(u, 0, 1) ** 2)[..., None]; faixa = np.exp(-(((s.yy / s.H - .20) - .32 * (.5 - s.xx / s.W)) / .085) ** 2) * np.clip(1 + .55 * nuvem(s.H, s.W, 9, (6, 14, 30, 60)), 0, 2.4)
    s.b += (ceu + faixa[..., None] * np.float32([.011, .012, .020])) * alt[..., None] + nu[..., None] * np.float32([.92, .96, 1]) * alt[..., None] + ha[..., None] * LUAR * .10 * alt[..., None]
    s.b += (np.exp(-(np.abs(s.yy / s.H - hor) / np.where(s.yy / s.H < hor, .075, .16)) ** 1.6))[..., None] * np.float32([.014, .009, .007])
RECEITA = {
 '7355': [(vagalumes, {})],
 '7358': [(varal, dict(tam=1.35, ev=-.75, linhas=[(-.05, -.02, 1.03, -.06, .19), (-.02, .33, 1.06, .16, .07)]))],
 '7364': [(microled, {})],
 '7373': [(lanternas, dict(ls=[(.085, .20, .048, 1.2), (.205, .055, .030, 2.2), (.70, .13, .036, 1.8), (.90, .27, .060, 1.0), (.985, .07, .028, 2.4)]))],
 '7382': [(luminaria, dict(x=.24, y=.20, tam=.21, chao=(.30, .72, .34, .34)))],
 '7400': [(estrelas, dict(hor=.225))],
}
if __name__ == '__main__':
    sd, lado, *so = sys.argv[1:]; os.makedirs(sd, exist_ok=True); lado = int(lado)
    for n in so:
        f = f'IMG_{n}.JPG'; v = abre(f'{B}/{f}'); m = np.asarray(Image.open(f'{M}/IMG_{n}.png').convert('L')); h, w = v.shape[:2]; t = lado / max(h, w) if lado else 1; q = (int(w * t), int(h * t)); v = cv2.resize(v, q, interpolation=cv2.INTER_AREA) if lado else v; m = cv2.resize(m, q, interpolation=cv2.INTER_AREA if m.shape[1] > q[0] else cv2.INTER_CUBIC).astype(np.float32) / 255
        s = Cena(vivo(v, m, .22), m)
        for fn, a in RECEITA[n]: fn(s, **a)
        grava(s.fim(), f'{O}/{f}', f'{sd}/{f}', 94); print(n, q, flush=True)
