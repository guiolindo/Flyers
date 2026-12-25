"""UM passe so, a partir da foto ORIGINAL. As edicoes antigas foram empilhadas (6 passes) e cada uma somou contraste, cor e desfoque.
Aqui os pixels (nitidez, textura, fios, flores) sao os da original; da edicao antiga aproveita-se so a direcao da luz e da cor, com freio.
Limites medidos contra a original e conferidos no fim: contraste, cor e preto. Nada e desfocado.
uso: unico.py <originais> <edicao> <mascaras> <pele> <saida> <lado|0> nomes..."""
import cv2, numpy as np, os, sys
from PIL import Image
from suave import abre
from vestido import corte
from visual import grava
MAX = dict(contraste=1.10, cor=1.14, preto=.02)
r_ = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(float(s), .3))
lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
def expoe(o, pm, m, alvo=57., ev=None, lim=(-.35, .75), fundo=36.):
    """exposicao como na camera: um ganho so para a foto toda, ate o rosto da frente ficar bem iluminado; o claro e segurado com ombro suave"""
    x = (o.astype(np.float32) / 255) ** 2.2
    if ev is None:
        h, w = pm.shape[:2]; p = cv2.resize(o, (w, h), interpolation=cv2.INTER_AREA); L = lab(p)[..., 0]; r = (pm[..., 1] > .5).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(r); mx = st[1:, 4].max() if n > 1 else 0
        if mx < 1.5e-4 * r.size: ev = 0.
        else: f = np.concatenate([L[l == i] for i in range(1, n) if st[i, 4] > .35 * mx]); a = float(np.median(f)); y = lambda q: ((q + 16) / 116) ** 3; ev = np.log2(y(alvo) / max(y(a), 1e-3)) * .8; claro = max(float(np.percentile(L[l == i], 75)) for i in range(1, n) if st[i, 4] > .35 * mx); ev = min(ev, max(0., np.log2(y(70.) / max(y(claro), 1e-3)))) if ev > 0 else ev
        if ev > 0:                                                                           # o fundo tambem limita: parede clara nao pode puxar o olho
            z = L[(m < .3) & (pm[..., 0] < .3)]; fu = float(np.percentile(z, 60)) if z.size > .1 * L.size else 0.
            if fu > 12: ev = min(ev, max(.18, np.log2(y(fundo) / y(fu))))
        ev = float(np.clip(ev, *lim))
    x = x * 2 ** ev; j = .62; x = np.where(x > j, j + (1 - j) * (1 - np.exp(-(x - j) / (1 - j))), x) if ev > 0 else x
    return (x.clip(0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8), round(ev, 2)
def passe(o, v, m, pm, luz=.55, ev=None, alvo=57., vestido=1., parede=1.):
    o, ev = expoe(o, pm, m, alvo, ev)
    H, W = o.shape[:2]; k = max(H, W) / 1800; q = 1 / max(1, k); w, h = int(W * q), int(H * q); pq = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); up = lambda a: cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    A = lab(o); a, b = lab(pq(o)), lab(pq(v)); guia = pq(o).astype(np.float32) / 255
    D = np.dstack([G(b[..., i], 5) - G(a[..., i], 5) for i in range(3)]).astype(np.float32); D = np.dstack([cv2.ximgproc.guidedFilter(guia, D[..., i], 14, 2e-3) for i in range(3)])     # so a direcao da luz/cor, presa nas bordas da original
    hu = np.degrees(np.arctan2(b[..., 2], b[..., 1])); cr = np.hypot(b[..., 1], b[..., 2]); pele = G(np.clip(np.maximum(pm[..., 0], pm[..., 1]), 0, 1), 2); ves = G((r_(cr, 18, 30) * (1 - r_(np.abs(hu + 8), 24, 36)) * m * (1 - pele)).astype(np.float32), 3)
    # ruido de ISO: cor limpa, luz so de leve
    y = A[..., 0] / 100; g1 = cv2.ximgproc.guidedFilter(y, y, max(2, int(1.4 * k)), 1.5e-4) * 100; A[..., 0] += (g1 - A[..., 0]) * .55
    for i in (1, 2): A[..., i] = cv2.ximgproc.guidedFilter(y, A[..., i], max(2, int(4 * k)), 4e-4)
    dl = luz * D[..., 0]; dl = np.where(dl < 0, dl * parede * (1 + .45 * (1 - G(np.clip(np.maximum(m, pele), 0, 1).astype(np.float32), 25))), dl * .6); dl = np.where(dl < 0, dl * r_(a[..., 0], 2, 26), dl); sc = .35 + .37 * ves * vestido; sc = sc * (1 - pele) + .30 * pele; dc = D[..., 1:] * sc[..., None]; ha = np.degrees(np.arctan2(a[..., 2], a[..., 1])); am = r_(ha, 72, 86) * (1 - r_(ha, 108, 122)) * (1 - pele) * (1 - .8 * G(m.astype(np.float32), 6)); dc = dc - a[..., 1:] * (.28 * G(am.astype(np.float32), 5))[..., None]
    base = lab(pq(o)); s0, c0, p0 = base[..., 0].std(), np.hypot(base[..., 1], base[..., 2]).mean(), (base[..., 0] < 5).mean(); f = 1.; fc = 1.
    fora = ves < .3
    for _ in range(12):                                                                  # freio: se passar do limite, recua ate caber
        L = base[..., 0] + f * dl; C = base[..., 1:] + fc * dc; x = L.std() / s0; c = np.hypot(C[..., 0], C[..., 1])[fora].mean() / max(np.hypot(base[..., 1], base[..., 2])[fora].mean(), .5); p = (L < 5).mean() - p0
        if x <= MAX['contraste'] and p <= MAX['preto'] and c <= MAX['cor']: break
        if x > MAX['contraste'] or p > MAX['preto']: f *= .85
        if c > MAX['cor']: fc *= .85
    A[..., 0] = np.clip(A[..., 0] + up(f * dl), 0, 100)
    if x < 1.:
        g = min(1.18, 1. / x); mu = float(L.mean()); Y = A[..., 0]; A[..., 0] = np.where(Y < mu, mu * (np.maximum(Y, 0) / mu) ** g, 100 - (100 - mu) * ((100 - Y) / (100 - mu)) ** (1 + (g - 1) * .5))
    A[..., 1:] += np.dstack([up(fc * dc[..., i]) for i in (0, 1)])
    return (cv2.cvtColor(A.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1) * 255 + .5).astype(np.uint8), (round(float(x), 2), round(float(c), 2), round(float(p), 3), round(f, 2), round(fc, 2), ev)
if __name__ == '__main__':
    e, va, mm, pp, sd, lado, *so = sys.argv[1:]; os.makedirs(sd, exist_ok=True); lado = int(lado)
    import json; AJ = json.load(open('unico.json')) if os.path.exists('unico.json') else {}
    for n in so:
        o, v = abre(f'{e}/{n}'), abre(f'{va}/{n}'); h, w = v.shape[:2]; x, y = corte(n, o, v); m = cv2.resize(np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L')), o.shape[1::-1])[y:y + h, x:x + w]; pm = cv2.resize(cv2.imread(f'{pp}/{n[:-4]}.png'), (w, h)); o = o[y:y + h, x:x + w]
        if lado: t = lado / max(h, w); q = (int(w * t), int(h * t)); o, v = [cv2.resize(i, q, interpolation=cv2.INTER_AREA) for i in (o, v)]
        H, W = o.shape[:2]; k = max(1, max(H, W) / 1800); z = (int(W / k), int(H / k)); r, inf = passe(o, v, cv2.resize(m, z).astype(np.float32) / 255, cv2.resize(pm, z).astype(np.float32) / 255, **AJ.get(n[:-4], {}).get('ajuste', {}))
        for q in (95, 93, 91, 89):
            grava(r, f'{e}/{n}', f'{sd}/{n}', q)
            if os.path.getsize(f'{sd}/{n}') < 7.25e6: break
        print(n, *inf, flush=True)
