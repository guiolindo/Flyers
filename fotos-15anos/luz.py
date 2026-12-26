"""Construcao de luz (nivel das referencias do Guilherme): fonte de luz com origem visivel, nevoa com volume, contraluz na borda das pessoas,
fundo com clima proprio e petalas reais do jardim em varias distancias. Nao muda rosto, corpo nem roupa.
uso: luz.py <originais> <base> <mascaras> <saida> <lado|0> nomes...     receitas em RECEITA"""
import cv2, numpy as np, os, sys
from PIL import Image, ImageOps
from suave import abre
from vestido import corte
from visual import grava, disco
P = '/tmp/claude-0/s/400216165702/ponte3/full/'
r_ = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def G(a, s):
    e = max(1, int(s / 5)); H, W = a.shape[:2]
    return cv2.GaussianBlur(a, (0, 0), max(s, .3)) if e == 1 else cv2.resize(cv2.GaussianBlur(cv2.resize(a, (max(1, W // e), max(1, H // e)), interpolation=cv2.INTER_AREA), (0, 0), s / e), (W, H), interpolation=cv2.INTER_LINEAR)
def nuvem(H, W, sem, esc=(3, 6, 12, 24), est=1.):
    g = np.random.default_rng(sem); a = np.zeros((H, W), np.float32)
    for i, n in enumerate(esc): a += cv2.resize(g.normal(0, 1, (max(2, int(n * H / W * est)) + 2, n + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) / (i + 1.2)
    return a / a.std()
# receita: base fundo[ev, sat], tom frio da sombra (a,b), luzes [x, y, raio, forca, cor, feixes n, direcao, abertura, alcance], nevoa [forca, cor, y0, y1], contra [x, y, forca, cor], chao, petalas [n, semente, tamanho], corte
OURO, ROSA, LILAS, AZUL, AMBAR = (1, .56, .20), (1, .42, .62), (.62, .42, 1), (.30, .48, 1), (1, .52, .20)
LUA, NEON, MAGENTA, VELA = (.62, .78, 1), (.86, .76, 1), (1, .20, .62), (1, .60, .26)
Q, N = (1.2, .8), (0, -7)                                                                               # sombra quente / noite
# cada foto tem UMA ideia, tirada da propria cena. Efeito repetido vira carimbo ("o mesmo efeito em varias nao faz sentido"): petala so na 7399.
RECEITA = {
 '7399': dict(fundo=(-.10, 1.05), sombra=N, luzes=[[.035, .41, .12, .75, AMBAR, 8, 6, 60, .70]], nevoa=[.022, (.16, .30, 1), -.1, .50], contra=[.0, .40, 2.1, AMBAR], petalas=[38, 12, .008], ev=.02),
 '7114': dict(fundo=(-.95, .85), sombra=Q, luzes=[[.70, .0, .10, .85, OURO, 11, 108, 70, .80]], nevoa=[.016, (1, .62, .34), .25, .60], contra=[.70, .02, 1.9, OURO], poca=[.58, .87, .40, .12, .95, OURO], ev=.10, cab=.45, gente=[[.125, .34], [.31, .34], [.31, .47], [.40, .47], [.40, .54], [.33, .60], [.31, .86], [.18, .86], [.13, .60]], corte=[.0, .0, .935, .925]),
 '6991': dict(fundo=(-.85, .85), sombra=Q, luzes=[[.30, .30, .20, .30, VELA, 0, 0, 0, .8, 1.9]], contra=[.0, .10, 1.7, VELA], ev=.06, fio=.585),                               # abraco: so um calor atras deles, sem efeito
 '7286': dict(fundo=(-.75, .95), sombra=(.6, -2.5), luzes=[[.355, .84, .10, .11, NEON, 0, 0, 0, .55], [.355, .80, .17, .20, NEON, 0, 0, 0, .55, 1.3]], contra=[.36, .86, 1.7, NEON], poca=[.36, .98, .24, .09, 1.3, NEON], ev=.22),      # o neon do 15 ilumina a cena
 '7393': dict(fundo=(-.10, 1.1), sombra=N, luzes=[[.045, .485, .085, .60, AMBAR, 0, 0, 0, .55], [.855, .495, .085, .60, AMBAR, 0, 0, 0, .55]], nevoa=[.020, (.16, .30, 1), -.1, .45], contra=[.02, .50, 1.6, AMBAR], ev=.05),
 '7084': dict(fundo=(-.45, .8), sombra=(0, -4), luzes=[[.50, -.10, .22, .55, LUA, 6, 90, 70, .9]], nevoa=[.050, (.72, .82, 1), .15, .95], contra=[.50, -.1, 1.8, LUA], ev=.08),                     # a fumaca da valsa, iluminada por tras
 '7159': dict(fundo=(-.60, 1.1), sombra=(1.5, -2), luzes=[[.80, .34, .24, .25, MAGENTA, 0, 0, 0, .7, 1.6]], contra=[1.0, .25, 1.6, MAGENTA], poca=[.50, .96, .36, .07, .8, MAGENTA], ev=.12),
 '7132': dict(fundo=(-.70, 1.1), sombra=(1., -2.), luzes=[[.63, .02, .13, .55, MAGENTA, 7, 100, 80, .7]], contra=[.63, -.05, 1.6, MAGENTA], ev=.10),
 '7377': dict(fundo=(-.05, .95), sombra=N, luzes=[[.10, -.05, .16, .34, LUA, 6, 58, 34, 1.0]], nevoa=[.020, (.30, .48, 1), .0, .75], contra=[.05, -.05, 1.8, LUA], poca=[.42, .93, .34, .10, .8, LUA], ev=.03),        # luar entre as arvores
 '7367': dict(fundo=(.12, 1.0), sombra=N, luzes=[[.62, .28, .28, .12, (1, .86, .72), 0, 0, 0, .8, .85]], contra=[.90, .20, 1.7, VELA], flores=[['IMG_7369.JPG', [180, 60, 480, 360], .24, 150, .05, 1.0, 5, .40], ['IMG_7365.JPG', [1180, 380, 1530, 700], .26, 75, .98, .97, 6, .42], ['IMG_7363.JPG', [1575, 440, 1800, 660], .17, 205, .90, 1.03, 5, .36]], ev=.02),                                                                       # a trepadeira acesa por dentro; unica com flor na frente
 '7324': dict(fundo=(-.75, 1.), sombra=Q, luzes=[[.17, .84, .22, .30, VELA, 0, 0, 0, .60, 1.7]], contra=[.12, .74, 2.0, VELA], ev=.08),                                                                               # luz de vela vinda do bolo
 '7382': dict(fundo=(-.55, 1.), sombra=(.5, .5), luzes=[[.47, -.04, .09, .45, OURO, 5, 90, 62, .7]], contra=[.47, -.2, 1.4, OURO], poca=[.42, .66, .36, .20, .55, OURO], ev=.10),                      # luminaria sobre a mesa
 '7129': dict(fundo=(-.55, .9), sombra=(0, -4), luzes=[[.70, .42, .26, .25, OURO, 0, 0, 0, .8, 2.0]], contra=[1., .08, 2.0, OURO], poca=[.50, .95, .30, .06, .9, OURO], ev=.10),
 # 26/12: dela sozinha, no nivel da 7399 (a luz do lugar vira o clima da foto inteira)
 '7400': dict(fundo=(.05, 1.1), sombra=N, luzes=[[.722, .332, .10, .72, AMBAR, 6, 150, 230, .34]], nevoa=[.030, (.14, .28, 1), -.2, .55], contra=[.95, .25, 2.4, AMBAR], ev=-.04),
 '7373': dict(fundo=(.25, 1.05), sombra=N, luzes=[[.088, .682, .13, .95, AMBAR, 0, 0, 0, .85]], nevoa=[.028, (.16, .34, 1), -.1, .60], contra=[.0, .55, 2.4, AMBAR], ev=-.04),
 # retratos: a ideia e o enquadramento fechado no gesto e o lugar mais escuro; nada foi acrescentado
 '6894': dict(fundo=(-.70, .85), sombra=Q, luzes=[], contra=[.5, -.2, 0., VELA], ev=.10, corte=[0.094, 0.15, 0.761, 0.95]),
 '6902': dict(fundo=(-.70, .85), sombra=Q, luzes=[], contra=[.5, -.2, 0., VELA], ev=.10, corte=[0.0, 0.244, 0.907, 1.0]),
 '6909': dict(fundo=(-.70, .85), sombra=Q, luzes=[], contra=[.5, -.2, 0., VELA], ev=.10, corte=[0.072, 0.0, 0.906, 1.0]),
 '6930': dict(fundo=(-.70, .85), sombra=Q, luzes=[], contra=[.5, -.2, 0., VELA], ev=.10, corte=[0.1, 0.1, 0.9, 1.0]),
 '7036': dict(fundo=(-.70, .85), sombra=N, luzes=[], contra=[.5, -.2, 0., VELA], ev=.10, corte=[0.0, 0.177, 0.988, 1.0]),
 '7120': dict(fundo=(-.70, .85), sombra=Q, luzes=[], contra=[.5, -.2, 0., VELA], ev=.10, corte=[0.1, 0.05, 0.892, 1.0]),
 '7127': dict(fundo=(-.70, .85), sombra=Q, luzes=[], contra=[.5, -.2, 0., VELA], ev=.10, corte=[0.289, 0.05, 0.796, 1.0]),
 '7139': dict(fundo=(-.70, .85), sombra=N, luzes=[], contra=[.5, -.2, 0., VELA], ev=.10, corte=[0.072, 0.167, 0.5, 0.968]),
 '7191': dict(fundo=(.10, 1.05), sombra=(0, -2), luzes=[], contra=[.5, -.2, 0., VELA], ev=.05, corte=[0.489, 0.0, 1.0, 0.958]),
 '7215': dict(fundo=(-.70, .85), sombra=Q, luzes=[], contra=[.5, -.2, 0., VELA], ev=.10, corte=[0.05, 0.267, 0.9, 0.975]),
 '7250': dict(fundo=(-.70, .85), sombra=Q, luzes=[], contra=[.5, -.2, 0., VELA], ev=.10, corte=[0.0, 0.083, 0.611, 1.0]),
}
def recorte(n, v, m, orig, lado=1500, fx=1., cab=1.1):
    """alfa fio a fio medido na foto ORIGINAL (o cabelo ainda nitido contra a parede clara); a cor da borda sai do proprio cabelo"""
    from mao import Foto
    from pymatting import estimate_foreground_ml
    f = Foto.__new__(Foto); f.n = f'orig{n}'; f.o = orig.astype(np.float32) / 255; f.H, f.W = v.shape[:2]; f.m0 = m.astype(np.float32); f._recorte(lado, cab); a = f.a; H, W = a.shape; k = max(H, W) / 1800; x = v.astype(np.float32) / 255
    o = f.F ** 2.2; b = x ** 2.2; den = a > .97; l = o.mean(2); esc = (l < .06).astype(np.float32) * a; ca = r_(G(esc, 5 * k), .25, .6); ca[:, int(fx * W):] = 0; a = np.where(ca > .05, r_(a, .07, .97), a).astype(np.float32)                                            # onde a pessoa e cabelo escuro
    g = float(np.clip(np.median(b.mean(2)[den & (l < .03)]) / max(np.median(l[den & (l < .03)]), 1e-4), .2, 1.6)) if (den & (l < .03)).sum() > 200 else 1.
    z = min(1, 1400 / max(H, W)); q = lambda t: cv2.resize(t, (int(W * z), int(H * z)), interpolation=cv2.INTER_AREA); F, B = estimate_foreground_ml(q(x).astype(np.float64), q(a).astype(np.float64), return_background=True); up = lambda t: cv2.resize(t.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    w = r_(a, .9, 1)[..., None]; F = x * w + up(F) * (1 - w); fio = (np.minimum(o, .10) * g) ** (1 / 2.2); w = (ca * (1 - r_(G(a, 4 * k), .93, .995)))[..., None]; F = F * (1 - w) + fio * w
    w = r_(1 - a, .9, 1)[..., None]; return a, F.astype(np.float32), (x * w + up(B) * (1 - w)).astype(np.float32)
def petalas(H, W, n, sem, tam, livre, luz):
    """petala = pedaco real da flor do jardim, em forma de petala, girado e curvado; as de longe pequenas e atras, as de perto grandes e desfocadas na frente"""
    k = max(H, W); g = np.random.default_rng(sem); im = Image.open(P + 'IMG_7363.JPG').convert('RGB'); e = max(im.size) / 1800; T = np.asarray(im.crop([int(t * e) for t in (1595, 470, 1770, 620)])).astype(np.float32) / 255
    out = {}
    for cam in ('atras', 'frente'): out[cam] = [np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)]
    for i in range(n):
        z = g.random() ** 1.5; cam = 'frente' if z > .30 else 'atras'; t = tam * k * (.50 + 1.9 * z ** 2); x, y = g.uniform(-.02, 1.02) * W, g.uniform(-.02, 1.02) * H
        if livre[int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1))] > .15: continue
        s = int(max(8, t * 1.5)); yy, xx = np.mgrid[-1:1:complex(0, 2 * s), -1:1:complex(0, 2 * s)].astype(np.float32); larg = g.uniform(.42, .85); fecha = g.uniform(.35, 1.); a = np.radians(g.uniform(0, 360)); u, v = xx * np.cos(a) + yy * np.sin(a), (-xx * np.sin(a) + yy * np.cos(a)) / fecha
        v = v + .35 * g.uniform(-1, 1) * u * u; perfil = larg * np.sqrt(np.clip(1 - u * u, 0, 1)) * (1 - .38 * u) * (1 + .05 * np.sin(9 * u + i)); d = np.maximum(np.abs(v) / np.maximum(perfil, 1e-3), np.abs(u)); al = 1 - r_(d, 1 - 3. / s, 1.); al[np.abs(u) >= 1] = 0
        hx, hy = int(g.uniform(0, T.shape[1] * .5)), int(g.uniform(0, T.shape[0] * .5)); tx = cv2.resize(T[hy:hy + T.shape[0] // 2, hx:hx + T.shape[1] // 2], (2 * s, 2 * s), interpolation=cv2.INTER_AREA) ** 2.2
        m_ = np.median(tx.reshape(-1, 3), 0); tx = (tx * .6 + m_ * .4) * np.float32([1.05, 1.05, 1.75]); som = (.72 + .5 * r_(v / np.maximum(perfil, 1e-3) * g.choice([-1, 1]), -1, 1)) * (1 - .18 * np.exp(-(v / .05) ** 2)); c = tx * som[..., None] * g.uniform(.7, 1.25)
        r = (22. * max(0, z - .45) ** 1.3 + (1.5 if z < .12 else .5)) * k / 1800; q = disco(max(1., r), .1); q /= q.sum(); pd = int(r * 1.4) + 2; al, c = np.pad(al, pd), np.pad(c * al[..., None], ((pd, pd), (pd, pd), (0, 0))); c, al = cv2.filter2D(c.astype(np.float32), -1, q), cv2.filter2D(al.astype(np.float32), -1, q)
        x0, y0 = int(x) - al.shape[1] // 2, int(y) - al.shape[0] // 2; X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + al.shape[1]), min(H, y0 + al.shape[0])
        if X1 <= X0 or Y1 <= Y0: continue
        sl = np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; C, A = out[cam]; aa = al[sl][..., None]; pu = luz[Y0:Y1, X0:X1].mean((0, 1)); C[Y0:Y1, X0:X1] = C[Y0:Y1, X0:X1] * (1 - aa) + c[sl] * (.62 + 2.4 * pu); A[Y0:Y1, X0:X1] = A[Y0:Y1, X0:X1] * (1 - aa[..., 0]) + aa[..., 0]
    return out
def vivo(v, m, f=.38):
    """vestido dela: o rosa da propria foto com mais vida e um tom so (a luz da festa deixava metade salmao, metade lilas)"""
    A = cv2.cvtColor(v.astype(np.float32) / 255, cv2.COLOR_RGB2LAB); h = np.degrees(np.arctan2(A[..., 2], A[..., 1])); c = np.hypot(A[..., 1], A[..., 2]); k = max(v.shape[:2]) / 1800
    w = G((r_(c, 7, 14) * (1 - r_(np.abs(h + 6), 22, 36)) * r_(m, .5, .9)).astype(np.float32), 1.5 * k)
    if (w > .5).mean() < .004: return v
    h0 = float(np.median(h[w > .5])); h2 = np.radians(h + (h0 - h) * .6 * w); c2 = c * (1 + f * w * (1 - r_(c, 30, 55))); A[..., 1], A[..., 2] = np.where(w > .01, c2 * np.cos(h2), A[..., 1]), np.where(w > .01, c2 * np.sin(h2), A[..., 2])
    return (cv2.cvtColor(A.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1) * 255 + .5).astype(np.uint8)
def luz(v, m, n, orig, **o):
    H, W = v.shape[:2]; k = max(H, W) / 1800; L = max(H, W); x = v.astype(np.float32) / 255
    if o.get('gente'):                                                                                 # par dela tambem e protagonista: entra no recorte
        from editar import pessoas
        q = np.zeros((H, W), np.uint8); cv2.fillPoly(q, [np.int32(np.array(o['gente']) * [W, H])], 255); p = cv2.resize(pessoas(v, W, H).astype(np.float32), (W, H)); m = np.maximum(m, r_(p, .3, .8) * G(q.astype(np.float32) / 255, 3 * k)).astype(np.float32)
    if not o.get('pronta'): m, F, B = recorte(n, v, m, orig, fx=o.get('fio', 1.), cab=o.get('cab', 1.1))
    F = B = x                                                 # ninguem e recortado e recolado: os pixels da foto ficam, so a luz muda (o fio do cabelo e o original)
    s = x ** 2.2; fu = s; mb = G(m, 6 * k); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # um campo de luz so: o fundo cai com a distancia da fonte e das pessoas, sem degrau na borda de ninguem
    ev, sat = o['fundo']; mm = cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA); perto = cv2.resize(cv2.GaussianBlur(mm, (0, 0), .13 * L / 8), (W, H), interpolation=cv2.INTER_CUBIC); perto = r_(perto / max(perto.max(), 1e-3), .05, .75); evf = ev * (1 - .72 * perto) * (1 - .55 * mb); b = fu * (2 ** evf)[..., None]; y = b.mean(2, keepdims=True); b = np.maximum(y + (b - y) * sat, 0)
    fog = 1 + .16 * nuvem(H, W, 3, (6, 14, 30)); vol = np.zeros((H, W, 3), np.float32); ilum = np.zeros((H, W, 3), np.float32)
    soma = np.zeros((H, W, 3), np.float32)
    for i, (lx, ly, r, fo, c, nf, ang, ab, alc, *oculta) in enumerate(o['luzes']):
        dx, dy = xx - lx * W, yy - ly * H; d = np.hypot(dx, dy) / L; t = (np.degrees(np.arctan2(dy, dx)) - ang + 180) % 360 - 180; g = np.random.default_rng(20 + i); f = np.zeros((H, W), np.float32)
        for a in (np.linspace(-ab / 2, ab / 2, nf) + g.uniform(-3, 3, nf) if nf else ()): lg = g.uniform(2.2, 6.5); f += np.exp(-((t - a) / lg) ** 2) * g.uniform(.4, 1)
        c = np.float32(c); halo = np.exp(-(d / r) ** 1.3 * 1.6) * .95 + np.exp(-(d / (r * 3.)) ** 2) * .07; fe = f * np.exp(-d / alc * 2.6) * r_(d, .0, .07) * .30
        if oculta: soma += (np.exp(-(d / (r * 1.7)) ** 2) * oculta[0])[..., None] * c; ilum += (fo * np.exp(-d / alc * 1.7))[..., None] * c; continue       # lampada fora de quadro: ilumina parede e gente, sem neblina no ar
        vol += ((halo + fe) * np.clip(fog, .35, 1.9) * fo)[..., None] * (c * (1 - np.exp(-(d / r) * 2))[..., None] + np.float32([1, .90, .72]) * np.exp(-(d / r) * 2)[..., None]); ilum += (fo * np.exp(-d / alc * 1.7))[..., None] * c
    if o.get('nevoa'): fo, c, y0, y1 = o['nevoa']; vol += (fo * r_(yy / H, y0 - .15, (y0 + y1) / 2) * (1 - r_(yy / H, (y0 + y1) / 2, y1 + .15)) * np.clip(1 + .25 * nuvem(H, W, 8, (5, 11, 24), 1.6), .4, 1.7))[..., None] * np.float32(c)
    if o.get('brilho'): bx, by, br, fo, c = o['brilho']; d = np.hypot(xx - bx * W, yy - by * H) / L; vol += (np.exp(-(d / br) ** 2) * fo)[..., None] * np.float32(c)
    b = b * (1 + 1.5 * ilum + soma) + vol * (1 - b.clip(0, 1) * .6)
    if o.get('poca'):
        px, py, rx, ry, fo, c = o['poca']; po = np.exp(-(((xx / W - px) / rx) ** 2 + ((yy / H - py) / ry) ** 2)); b = b * (1 + po[..., None] * fo * np.float32(c) * 1.6)
    # pessoas: a mesma luz chega nelas; contraluz so na borda virada para a fonte
    ps = s * (2 ** (o.get('ev', 0) + evf))[..., None] * (.92 + .75 * ilum); cx, cy, fo, c = o['contra']; S = G(m, 7 * k); gx, gy = cv2.Sobel(S, 5, 1, 0), cv2.Sobel(S, 5, 0, 1); dx, dy = cx * W - xx, cy * H - yy
    q = np.clip(-(gx * dx + gy * dy) / ((np.hypot(gx, gy) + 1e-6) * (np.hypot(dx, dy) + 1)), 0, 1) ** 1.3 * np.clip((1 - S) * 2.1, 0, 1); q = G(q.astype(np.float32), 1.5 * k) * m; lum = s.mean(2); ps = ps * (1 + 1.0 * fo * q[..., None] * np.float32(c)) + (q * fo * .035 * (.5 + r_(lum, .0, .25)))[..., None] * np.float32(c)
    vb = np.dstack([G(b[..., i].astype(np.float32), 22 * k) for i in range(3)]); ps = ps + vol * .22 * m[..., None]
    pt = petalas(H, W, *o['petalas'], G(cv2.dilate(m, cv2.getStructuringElement(2, (int(38 * k) * 2 + 1,) * 2)), 4 * k), ilum) if o.get('petalas') else None
    if pt: C, A = pt['atras']; b = b * (1 - A[..., None]) + C * (1 + 1.2 * ilum) + vol * A[..., None] * .4
    mz = np.where(s.mean(2) < .02, np.maximum(m, G(m, 5 * k)), m)[..., None]; y = b * (1 - mz) + ps * mz
    if pt: C, A = pt['frente']; y = y * (1 - A[..., None]) + C
    br = np.maximum(y - .72, 0); y = y + np.dstack([G(br[..., i].astype(np.float32), 14 * k) for i in range(3)]) * .5                                                      # brilho macio das luzes
    y = y * (np.float32([1.035, 1., .93]) if o['sombra'][1] > 0 else np.float32([1.01, 1., .99]))                                          # a cor da luz pinta tudo junto, pessoa e lugar
    # cor final: sombra fria, luz quente, preto fechado; pele quase nao recebe o frio
    y = np.where(y > .7, .7 + .3 * (1 - np.exp(-(y - .7) / .3)), y).clip(0, 1) ** (1 / 2.2); A = cv2.cvtColor(y.astype(np.float32), cv2.COLOR_RGB2LAB); l = A[..., 0]; so = (1 - r_(l, 6, 48)) * r_(l, 0, 9); prot = 1 - .45 * m; A[..., 1] += o['sombra'][0] * so * prot; A[..., 2] += o['sombra'][1] * so * prot; A[..., 2] += 2.2 * r_(l, 45, 85) * (1 - .5 * m)
    t = l / 100; A[..., 0] = np.clip(100 * (t + .030 * np.sin((t - .5) * 2 * np.pi)), 0, 100); y = cv2.cvtColor(A, cv2.COLOR_LAB2RGB).clip(0, 1); gr = G(np.random.default_rng(5).normal(0, 1, (H, W)).astype(np.float32), .6 * max(1, k)); y = y + (gr / gr.std() * .0035)[..., None]
    y = (y.clip(0, 1) * 255 + .5).astype(np.uint8); c = o.get('corte'); return y[int(c[1] * H):int(c[3] * H), int(c[0] * W):int(c[2] * W)].copy() if c else y
if __name__ == '__main__':
    e, va, mm, sd, lado, *so = sys.argv[1:]; os.makedirs(sd, exist_ok=True); lado = int(lado)
    for n in so:
        n = f'IMG_{n}.JPG'; o, v = abre(f'{e}/{n}'), abre(f'{va}/{n}'); h, w = v.shape[:2]; OH, OW = o.shape[:2]; x, y = corte(n, o, v); m = np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L')); m = cv2.resize(m, (w, h), interpolation=cv2.INTER_CUBIC) if 'unico' in mm else cv2.resize(m, o.shape[1::-1])[y:y + h, x:x + w];      # mascara do unico.py ja vem no enquadramento o = o[y:y + h, x:x + w]
        if lado: t = lado / max(h, w); q = (int(w * t), int(h * t)); v, m, o = [cv2.resize(i, q, interpolation=cv2.INTER_AREA) for i in (v, m, o)]
        m = m.astype(np.float32) / 255; bi = f'/tmp/claude-0/s/400216165702/scratchpad/bi/{n[:-4]}.png'
        if 'unico' in mm:                                                                  # contorno fino do recorte.py; vao entre braco e corpo volta a ser fundo
            q = np.ones((max(3, int(.004 * max(m.shape))) | 1,) * 2, np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, q)
            if n[4:8] in ('7377', '7367', '7393', '7399', '7286'): b_ = cv2.resize(cv2.resize(cv2.imread(bi, 0), (OW, OH))[y:y + h, x:x + w], m.shape[::-1], interpolation=cv2.INTER_AREA).astype(np.float32) / 255; m = np.minimum(m, b_) if n[4:8] != '7286' else m
        r = luz(vivo(v, m) if 'unico' in mm and n[4:8] != '7191' else v, m, n[4:8], o, pronta='unico' in mm, **RECEITA[n[4:8]])
        if RECEITA[n[4:8]].get('flores'): from flor import flor; r = flor(r, RECEITA[n[4:8]]['flores'])
        for q in (95, 93, 91, 89):
            grava(r, f'{e}/{n}', f'{sd}/{n}', q)
            if os.path.getsize(f'{sd}/{n}') < 7.25e6: break
        print(n, v.shape, flush=True)
