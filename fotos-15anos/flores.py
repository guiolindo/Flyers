"""Flores e borboletas REAIS da festa (trepadeira do jardim, borboletas do bolo) nas fotos dela sozinha no fim da festa.
Pedido do Guilherme (26/12): "adicao de flores e coisas que condizem". Atras dela ou bem na frente, nunca em cima do rosto; nao muda rosto, corpo nem roupa.
uso: flores.py <base> <saida> <lado|0> nomes..."""
import cv2, numpy as np, os, sys
from functools import lru_cache
from PIL import Image, ImageOps
from suave import abre
from luz import G, r_, nuvem
from visual import grava, disco
O, M = '/tmp/claude-0/s/400216165702/ponte3/full', 'saida/unico/mascaras'
@lru_cache(8)
def fonte(n): return np.asarray(ImageOps.exif_transpose(Image.open(f'{O}/IMG_{n}.JPG')).convert('RGB'))
def material(tipo, n, c):
    """devolve cor linear e alfa. ramo: galho florido contra o ceu preto; cacho: flor com as folhas em volta; flor: so o cacho; borbo: borboleta do bolo"""
    a = fonte(n); e = max(a.shape) / 1800; p = a[int(c[1] * e):int(c[3] * e), int(c[0] * e):int(c[2] * e)].copy(); h, w = p.shape[:2]; f = p.astype(np.float32) / 255; L = cv2.cvtColor(f, cv2.COLOR_RGB2LAB); u = max(h, w) / 1000; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x, y = xx / w, yy / h
    if tipo == 'ramo':
        # folha e flor inteiras (sem rasgo): mascara fechada, sem ciscos, e a barra de baixo termina em folhas, nao em linha reta
        q = ((G(L[..., 0], 2.5) > 9.) | (G(L[..., 1], 2.5) > 13)).astype(np.uint8); el = lambda z: cv2.getStructuringElement(2, (z, z)); q = cv2.morphologyEx(cv2.morphologyEx(q, cv2.MORPH_CLOSE, el(17)), cv2.MORPH_OPEN, el(9))
        corta = (y + .10 * nuvem(h, w, 4, (26, 44)) > .80) & (G(L[..., 1], 2.5) < 13); q[cv2.morphologyEx(corta.astype(np.uint8), cv2.MORPH_OPEN, el(41)) > 0] = 0; q = cv2.morphologyEx(q, cv2.MORPH_OPEN, el(15)); nn, lab, st, _ = cv2.connectedComponentsWithStats(q); q[np.isin(lab, [i for i in range(1, nn) if st[i, 4] < 2600 or (st[i, 1] > .55 * h and st[i, 4] < .06 * st[1:, 4].max())])] = 0
        al = G(q.astype(np.float32), 2.6) * r_(1 - y, .0, .03) * r_(x, 0, .03)
    elif tipo in ('cacho', 'flor'):
        fl = r_(G(L[..., 1], 1.5), 12, 21); q = fl > .5; nn, lab, st, _ = cv2.connectedComponentsWithStats(q.astype(np.uint8)); ce = 1 + int(np.argmax(st[1:, 4])); mi = cv2.morphologyEx((lab == ce).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(2, (int(9 * u) | 1,) * 2)).astype(np.float32); ko = lambda z: cv2.getStructuringElement(2, (int(z * u) | 1,) * 2); cn, _ = cv2.findContours(mi.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); ch = np.zeros((h, w), np.uint8); cv2.drawContours(ch, cn, -1, 1, -1); ch = cv2.morphologyEx(cv2.erode(ch, ko(7)), cv2.MORPH_OPEN, ko(31)); buraco = ((ch > 0) & (G(L[..., 0], 1.5 * u) < 32)).astype(np.uint8); f = cv2.inpaint(p, cv2.dilate(buraco, ko(7)), 5, cv2.INPAINT_TELEA).astype(np.float32) / 255; L = cv2.cvtColor(f, cv2.COLOR_RGB2LAB); mi = ch.astype(np.float32); al = G(mi, 1.8 * u)
        if tipo == 'cacho':
            d = cv2.distanceTransform((mi < .5).astype(np.uint8), 2, 5) / (max(h, w)); ver = r_(G(L[..., 2] - L[..., 1], 3 * u), 7, 14) * r_(G(L[..., 0], 2 * u), 9, 17); al = np.maximum(al, ver * (1 - r_(d, .10, .24)))
        al *= r_(np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)), 0, .06)
    else:
        z = 700 / max(h, w); s = cv2.resize(p, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC); g = np.full(s.shape[:2], 2, np.uint8); H, W = g.shape; cv2.ellipse(g, (W // 2, H // 2), (int(.47 * W), int(.47 * H)), 0, 0, 360, 3, -1); cl = cv2.cvtColor(s, cv2.COLOR_RGB2LAB)[..., 0]; g[(g == 3) & (cl > np.percentile(cl, 82))] = 1; g[cv2.cvtColor(s, cv2.COLOR_RGB2HSV)[..., 1] > 95] = 0; g[:4] = g[-4:] = 0; g[:, :4] = g[:, -4:] = 0
        cv2.grabCut(s, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); k = ((g == 1) | (g == 3)).astype(np.uint8); nn, lab, st, _ = cv2.connectedComponentsWithStats(k); k = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.float32); f = s.astype(np.float32) / 255; L = cv2.cvtColor(f, cv2.COLOR_RGB2LAB); al = G(k, 1.8)
    if tipo != 'borbo': fl = r_(G(L[..., 1], 2), 10, 22); L[..., 2] -= 4 * fl; L[..., 1] *= 1 - .06 * fl; f = cv2.cvtColor(L, cv2.COLOR_LAB2RGB).clip(0, 1)      # puxa do salmao para o rosa do vestido
    return f ** 2.2, al.astype(np.float32)
def poe(s, luz, it, m):
    tipo, n, c = it['de']; H, W = s.shape[:2]; k = max(H, W) / 1800; f, al = material(tipo, n, tuple(c)); h, w = al.shape
    if it.get('vira'): f, al = f[:, ::-1], al[:, ::-1]
    e = it['larg'] * W / w
    if e < .6: f, al = [cv2.resize(i.copy(), None, fx=e * 1.2, fy=e * 1.2, interpolation=cv2.INTER_AREA) for i in (f * al[..., None], al)]; e = 1 / 1.2; h, w = al.shape
    else: f = f * al[..., None]
    A = cv2.getRotationMatrix2D((w / 2, h / 2), it.get('giro', 0), e); A[:, 2] += (it['x'] * W - w / 2, it['y'] * H - h / 2); f, al = [cv2.warpAffine(i.astype(np.float32), A, (W, H), flags=cv2.INTER_LINEAR) for i in (f, al)]
    r = it.get('foco', 1.) * k
    if r > .8: q = disco(max(1.2, r), .1); q = q / q.sum(); f, al = cv2.filter2D(f, -1, q), cv2.filter2D(al, -1, q).clip(0, 1)
    al, f = al[..., None], f * it.get('ganho', 1.) * luz
    if it.get('sombra'): S = np.roll(al, (int(it['sombra'] * k), int(it['sombra'] * k * .6)), (0, 1)); S = G(S[..., 0], it['sombra'] * .7 * k)[..., None] * (1 - m); s = s * (1 - .55 * S)
    v = 1. if it.get('frente') else 1 - m; return s * (1 - al * v) + f * v
V, T, U, X = ('ramo', '7367', (455, 0, 1395, 440)), ('cacho', '7365', (1130, 330, 1590, 760)), ('cacho', '7369', (130, 10, 540, 400)), ('ramo', '7367', (1060, 0, 1800, 420))
FL, FM = ('flor', '7365', (1130, 380, 1570, 720)), ('flor', '7369', (170, 40, 500, 370))
B1 = ('borbo', '6822', (446, 394, 549, 517))
RECEITA = {
 '7400': [dict(de=V, larg=1.05, x=.52, y=.125, ganho=1.35, foco=2.6), dict(de=T, larg=.46, x=.03, y=.965, ganho=.8, foco=8, frente=1, giro=25)],
 '7373': [dict(de=V, larg=.80, x=.625, y=.14, ganho=1.25, foco=2.6), dict(de=U, larg=.30, x=.985, y=.93, ganho=.75, foco=9, frente=1, giro=-15)],
 '7358': [dict(de=T, larg=.135, x=.285, y=.665, ganho=1.1, foco=1.5, sombra=6), dict(de=U, larg=.115, x=.07, y=.845, ganho=1.0, foco=1.5, sombra=6), dict(de=U, larg=.125, x=.945, y=.655, ganho=1.1, foco=1.5, sombra=6, giro=40), dict(de=T, larg=.17, x=.27, y=.21, ganho=1.0, foco=1.5, sombra=6, giro=-10)],
 '7355': [dict(de=B1, larg=.060, x=.665, y=.27, ganho=.8, foco=1., sombra=8, giro=-20), dict(de=B1, larg=.045, x=.86, y=.52, ganho=.75, foco=1., sombra=7, giro=35, vira=1), dict(de=B1, larg=.040, x=.27, y=.13, ganho=.65, foco=1.4, giro=15), dict(de=B1, larg=.095, x=.10, y=.42, ganho=.6, foco=6, frente=1, giro=-30, vira=1), dict(de=T, larg=.30, x=.97, y=.97, ganho=.9, foco=10, frente=1, giro=-20)],
}
if __name__ == '__main__':
    base, sd, lado, *so = sys.argv[1:]; os.makedirs(sd, exist_ok=True); lado = int(lado)
    for n in so:
        f = f'IMG_{n}.JPG'; b = f'{base}/{f}' if os.path.exists(f'{base}/{f}') else f'saida/unico/album/{f}'; v = abre(b); m = np.asarray(Image.open(f'{M}/IMG_{n}.png').convert('L')); h, w = v.shape[:2]; t = lado / max(h, w) if lado else 1; q = (int(w * t), int(h * t))
        if lado: v = cv2.resize(v, q, interpolation=cv2.INTER_AREA)
        m = G(cv2.resize(m, q, interpolation=cv2.INTER_AREA if m.shape[1] >= q[0] else cv2.INTER_CUBIC).astype(np.float32) / 255, .7 * max(q) / 1800).clip(0, 1)[..., None]; s = (v.astype(np.float32) / 255) ** 2.2; fu = s * (1 - m); am = np.dstack([G(fu[..., i], .10 * max(q)) for i in range(3)]) / (G(1 - m[..., 0], .10 * max(q))[..., None] + .05); y = am.mean(2, keepdims=True); luz = np.clip(.80 + 5 * y, .8, 1.5) * (.65 + .35 * am / (y + 1e-4)).clip(.6, 1.35)   # a cor do lugar pinta a flor
        for it in RECEITA[n]: s = poe(s, luz, it, m)
        s = np.where(s > .8, .8 + .2 * (1 - np.exp(-(s - .8) / .2)), s).clip(0, 1); grava((s ** (1 / 2.2) * 255 + .5).astype(np.uint8), f'{O}/{f}', f'{sd}/{f}', 94); print(n, q, flush=True)
