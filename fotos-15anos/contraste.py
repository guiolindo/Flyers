"""Devolve preto e profundidade as fotos que ficaram lavadas, sem mexer no que ja esta bom (vestido, pele, roupa clara).
Medido foto a foto contra a versao anterior: quanto mais o preto subiu, mais ele volta. So escurece sombra; nada clareia, nada estoura.
A cor tambem e medida (pele e resto em separado) e volta ate a forca da anterior; na pele so metade do caminho, para nao alaranjar.
uso: contraste.py <originais> <base> <anterior> <mascaras> <pele> <saida> <lado|0> nomes..."""
import os, sys, cv2, numpy as np
from PIL import Image
from suave import abre
from vestido import corte
from visual import grava
ALVO = {'7398': 58, '7399': 58, '7378': 58, '7377': 56, '7159': 52, '7324': 52, '7335': 50}   # corte mudou: claridade do rosto escolhida olhando a foto
MAO = '7270 7271 7282 7286 7360 7373 7381 7382 7385 7387 7390'.split()   # sozinha, corte mudou: ja editada a mao, sem reforco automatico de volume
QUENTE = {'7381': (2, 7), '7382': (1, 8), '7385': (1, 5), '7387': (1, 7), '7390': (1, 1)}   # sinuca: pele e batom tinham puxado para o roxo
r_ = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(float(s), .3))


def pct(p, *q): i = cv2.imread(p, cv2.IMREAD_REDUCED_COLOR_8); return np.percentile(cv2.cvtColor(i.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)[..., 0], q)


def forca(nova, velha): a, b = pct(nova, 1, 5, 25), pct(velha, 1, 5, 25); return float(a[0]), float(np.clip(max((a[1] - b[1]) / 6, (a[2] - b[2]) / 9), 0, 1))


def croma(p, pele):
    i = cv2.imread(p, cv2.IMREAD_REDUCED_COLOR_8); l = cv2.cvtColor(i.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); c = np.hypot(l[..., 1], l[..., 2]); q = cv2.resize(pele, c.shape[::-1]) > 128
    return (float(c[q].mean()) if q.sum() > 50 else 0.), float(c[~q].mean())


def cor(nova, velha, pele):
    a, b = croma(nova, pele), croma(velha, pele); return (float(np.clip(1 + .5 * (b[0] / a[0] - 1), 1, 1.14)) if a[0] and b[0] else 1.), float(np.clip(b[1] / max(a[1], 1) * 1.06, 1.02, 1.4))


def edita(v, m, pm, p1, f, sp=1., sr=1.1):
    k = max(v.shape[:2]) / 1800; A = cv2.cvtColor(v.astype(np.float32) / 255, cv2.COLOR_RGB2LAB); L = A[..., 0]; m = G(m, 1.2 * k); pele = np.clip(np.maximum(pm[..., 0], pm[..., 1]), 0, 1) * m
    livre = 1 - .8 * G(pele, 2 * k); bp = max(p1 - 1.2, 0) * min(1, f * 1.2)
    N = L - bp * (1 - r_(L, 0, 42)) * (.35 + .65 * livre)                                   # ponto preto
    N = N - 5. * f * r_(N, 2, 22) * (1 - r_(N, 26, 62)) * livre * (1 - .35 * m)             # meia sombra mais funda (parede, cabelo, roupa escura)
    c = np.hypot(A[..., 1], A[..., 2]); hu = np.degrees(np.arctan2(A[..., 2], A[..., 1])); am = r_(hu, 50, 68) * (1 - r_(hu, 100, 120))
    pl = G(pele, 2 * k); tecido = (r_(c, 5, 16) * (1 - m) + r_(c, 16, 30) * m) * (1 - r_(c, 50, 85)) * (1 - am * (1 - .6 * m))         # neutro continua neutro; cor ja forte nao satura; amarelo da parede nao volta
    s = 1 + (sr - 1) * 1.25 * tecido * (1 - pl) + (sp - 1) * pl; rs = r_(hu, -45, -20) * (1 - r_(hu, 34, 48)) * r_(c, 9, 20) * (1 - r_(c, 45, 70)) * (1 - m); s = s * (1 + .2 * rs * float(np.clip((sr - 1.04) / .08, 0, 1)))   # painel, baloes, toalha
    A[..., 1] *= s; A[..., 2] *= s
    A[..., 0] = np.maximum(N, 0); return (cv2.cvtColor(A, cv2.COLOR_LAB2RGB).clip(0, 1) * 255 + .5).astype(np.uint8)


def luz_rosto(v, pm, velha, alvo=None):
    """rosto da frente que ficou mais escuro que na versao anterior: sobe ate ela (no maximo L 60). Brilho estourado do flash nao volta. alvo = L fixo quando o corte mudou"""
    k = max(v.shape[:2]) / 1800; A = cv2.cvtColor(v.astype(np.float32) / 255, cv2.COLOR_RGB2LAB); L = A[..., 0]; r = (pm[..., 1] > .5).astype(np.uint8)
    V = None if velha is None else cv2.resize(cv2.cvtColor(cv2.resize(velha, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)[..., 0], L.shape[::-1])
    n, l, s, _ = cv2.connectedComponentsWithStats(r); mx = s[1:, 4].max() if n > 1 else 0; C = np.zeros_like(L); M = np.zeros_like(L); mm = 0
    for i in range(1, n):
        if s[i, 4] < max(mx * .3, 2e-4 * L.size): continue
        x, y, w, h = s[i, :4]; q = l[y:y + h, x:x + w] == i; a = float(np.median(L[y:y + h, x:x + w][q])); b = alvo if V is None else float(np.median(V[y:y + h, x:x + w][q]))
        if b is None: continue
        d = float(np.clip(min(b, 60) - a, 0, 11)) if b - a > 3 else 0.; C[y:y + h, x:x + w][q] = d; M[y:y + h, x:x + w][q] = 1; mm = max(mm, d); r_s = (w * h) ** .5
    if mm < 2: return v, 0
    z = .3; pq = lambda a: cv2.resize(a, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); sg = r_s * .45 * z; m1 = G(pq(M), sg); f = cv2.resize((G(pq(C), sg) / np.maximum(m1, .02) * r_(m1, .01, .22)).astype(np.float32), L.shape[::-1])
    pl = G(np.clip(np.maximum(pm[..., 0], pm[..., 1]), 0, 1), 5 * k); A[..., 0] = L + f * pl * r_(L, 8, 32) * (1 - r_(L, 64, 84)); g = np.where(L > 5, A[..., 0] / np.maximum(L, 5), 1); g = 1 + (g - 1) * .7; A[..., 1] *= g; A[..., 2] *= g
    return (cv2.cvtColor(A, cv2.COLOR_LAB2RGB).clip(0, 1) * 255 + .5).astype(np.uint8), mm


def quente(v, pm, da, db):
    A = cv2.cvtColor(v.astype(np.float32) / 255, cv2.COLOR_RGB2LAB); w = G(np.clip(np.maximum(pm[..., 0], pm[..., 1]), 0, 1), 4 * max(v.shape[:2]) / 1800) * r_(A[..., 0], 8, 35) * r_(np.hypot(A[..., 1], A[..., 2]), 4, 12)
    A[..., 1] += da * w; A[..., 2] += db * w; return (cv2.cvtColor(A, cv2.COLOR_LAB2RGB).clip(0, 1) * 255 + .5).astype(np.uint8)


def vida_rosto(v, pm, velha):
    """volume e calor da pele: contraste volta a ~93% e cor a ~100% da versao anterior. So amplia volume medio (nao textura de pele) e segura o brilho do flash. velha=None (corte mudou): ganho tipico"""
    k = max(v.shape[:2]) / 1800; z = .4; pq = lambda a: cv2.resize(a, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); A = cv2.cvtColor(v.astype(np.float32) / 255, cv2.COLOR_RGB2LAB); L = A[..., 0]
    pl = np.clip(np.maximum(pm[..., 0], pm[..., 1]), 0, 1); r = (pm[..., 1] > .5).astype(np.uint8); n, _, s, _ = cv2.connectedComponentsWithStats(r)
    if n < 2 or s[1:, 4].max() < 2e-4 * L.size: return v, 1, 1
    g, c = 1.16, 1.05
    if velha is not None:
        t = lambda i: cv2.cvtColor(cv2.resize(i, (600, int(600 * L.shape[0] / L.shape[1])), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, cv2.COLOR_RGB2LAB); a, b = t(v), t(velha); q = cv2.resize(pm[..., 1], a.shape[1::-1]) > .6
        if q.sum() < 40: q = cv2.resize(pm[..., 1], a.shape[1::-1]) > .4
        if q.sum() < 20: return v, 1, 1
        g = float(np.clip(.93 * b[q][:, 0].std() / max(a[q][:, 0].std(), 1), 1, 1.38)); c = float(np.clip(np.hypot(b[q][:, 1], b[q][:, 2]).mean() / max(np.hypot(a[q][:, 1], a[q][:, 2]).mean(), 1), 1, 1.25))
    sg = float(np.sqrt(s[1:, 4].max())) * .55 * z; p = pq(pl); Lp = pq(L); base = G(Lp * p, sg) / np.maximum(G(p, sg), .03); d = G(Lp, 1.2 * k * z / .4) - base; d = np.clip(d, -22, 22) * np.where(d > 0, 1 - r_(Lp, 66, 82), 1.)
    f = cv2.resize((d * (g - 1)).astype(np.float32), L.shape[::-1]); w = G(pl, 3 * k); A[..., 0] = np.maximum(L + f * w, 0); A[..., 1] *= 1 + (c - 1) * w; A[..., 2] *= 1 + (c - 1) * w
    return (cv2.cvtColor(A, cv2.COLOR_LAB2RGB).clip(0, 1) * 255 + .5).astype(np.uint8), g, c


if __name__ == '__main__':
    e, va, an, mm, pp, sd, lado, *so = sys.argv[1:]; os.makedirs(sd, exist_ok=True); lado = int(lado)
    for n in so:
        p1, f = forca(f'{va}/{n}', f'{an}/{n}')
        pl8 = cv2.imread(f'{pp}/{n[:-4]}.png').max(2); sp, sr = cor(f'{va}/{n}', f'{an}/{n}', pl8)
        o, v = abre(f'{e}/{n}'), abre(f'{va}/{n}'); h, w = v.shape[:2]; x, y = corte(n, o, v)
        m = cv2.resize(np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L')), o.shape[1::-1])[y:y + h, x:x + w]; m = cv2.resize(m, (w, h)); pm = cv2.imread(f'{pp}/{n[:-4]}.png')
        if lado: t = lado / max(h, w); q = (int(w * t), int(h * t)); v, m = cv2.resize(v, q, interpolation=cv2.INTER_AREA), cv2.resize(m, q, interpolation=cv2.INTER_AREA)
        pm = cv2.resize(pm, v.shape[1::-1]).astype(np.float32) / 255; r = edita(v, m.astype(np.float32) / 255, pm, p1, f, sp, sr); b = np.asarray(Image.open(f'{an}/{n}').convert('RGB')); mesmo = abs(b.shape[0] / b.shape[1] - h / w) < .004
        r, lz = luz_rosto(r, pm, cv2.resize(b, r.shape[1::-1]) if mesmo and n[4:8] not in ALVO else None, ALVO.get(n[4:8])); gv = cv = 1
        if n[4:8] not in MAO: r, gv, cv = vida_rosto(r, pm, cv2.resize(b, r.shape[1::-1], interpolation=cv2.INTER_AREA) if mesmo and n[4:8] not in ALVO else None)
        if n[4:8] in QUENTE: r = quente(r, pm, *QUENTE[n[4:8]])
        grava(r, f'{e}/{n}', f'{sd}/{n}')
        for q in (93, 91, 89):
            if os.path.getsize(f'{sd}/{n}') > 7.25e6: grava(r, f'{e}/{n}', f'{sd}/{n}', q)   # limite de envio do Drive
        print(n, 'rosto +%.0f' % lz, 'vida %.2f %.2f' % (gv, cv), round(p1, 1), round(f, 2), round(sp, 2), round(sr, 2), flush=True)
