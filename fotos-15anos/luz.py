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
RECEITA = {
 '7114': dict(fundo=(-.95, .85), sombra=(1.2, .8), luzes=[[.70, .0, .10, .85, OURO, 11, 108, 70, .80]], nevoa=[.016, (1, .62, .34), .25, .60], contra=[.70, .02, 1.9, OURO], poca=[.58, .87, .40, .12, .95, OURO], petalas=[54, 4, .0085], ev=.10, gente=[[.125, .34], [.31, .34], [.31, .47], [.40, .47], [.40, .54], [.33, .60], [.31, .86], [.18, .86], [.13, .60]], corte=[.0, .0, .935, .925]),
 '6991': dict(fundo=(-1.1, .85), sombra=(1.2, .8), luzes=[[.13, -.02, .11, .85, OURO, 9, 48, 56, .85]], nevoa=[.012, (1, .62, .34), .30, 1.0], contra=[.10, -.1, 1.9, OURO], petalas=[40, 9, .0085], ev=.0, fio=.585),
 '7286': dict(fundo=(-.60, 1.05), sombra=(1.2, .8), luzes=[[.71, -.07, .085, .75, OURO, 7, 90, 30, .85]], nevoa=[.008, (1, .62, .34), .45, .95], contra=[.80, -.3, 1.3, OURO], poca=[.71, .97, .25, .10, .9, OURO], petalas=[46, 7, .0068], brilho=[.36, .82, .13, .055, (.85, .70, 1)], ev=.32),
 '7399': dict(fundo=(-.10, 1.05), sombra=(0, -7), luzes=[[.035, .41, .12, .75, AMBAR, 8, 6, 60, .70]], nevoa=[.022, (.16, .30, 1), -.1, .50], contra=[.0, .40, 2.1, AMBAR], petalas=[38, 12, .008], ev=.02),
}
def recorte(n, v, m, orig, lado=1500, fx=1.):
    """alfa fio a fio medido na foto ORIGINAL (o cabelo ainda nitido contra a parede clara); a cor da borda sai do proprio cabelo"""
    from mao import Foto
    from pymatting import estimate_foreground_ml
    f = Foto.__new__(Foto); f.n = f'orig{n}'; f.o = orig.astype(np.float32) / 255; f.H, f.W = v.shape[:2]; f.m0 = m.astype(np.float32); f._recorte(lado, 1.1); a = f.a; H, W = a.shape; k = max(H, W) / 1800; x = v.astype(np.float32) / 255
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
def luz(v, m, n, orig, **o):
    H, W = v.shape[:2]; k = max(H, W) / 1800; L = max(H, W); x = v.astype(np.float32) / 255
    if o.get('gente'):                                                                                 # par dela tambem e protagonista: entra no recorte
        from editar import pessoas
        q = np.zeros((H, W), np.uint8); cv2.fillPoly(q, [np.int32(np.array(o['gente']) * [W, H])], 255); p = cv2.resize(pessoas(v, W, H).astype(np.float32), (W, H)); m = np.maximum(m, r_(p, .3, .8) * G(q.astype(np.float32) / 255, 3 * k)).astype(np.float32)
    m, F, B = recorte(n, v, m, orig, fx=o.get('fio', 1.)); s = F.clip(0, 1) ** 2.2; fu = B.clip(0, 1) ** 2.2; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # um campo de luz so: o fundo cai com a distancia da fonte e das pessoas, sem degrau na borda de ninguem
    ev, sat = o['fundo']; mm = cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA); perto = cv2.resize(cv2.GaussianBlur(mm, (0, 0), .13 * L / 8), (W, H), interpolation=cv2.INTER_CUBIC); perto = r_(perto / max(perto.max(), 1e-3), .05, .75); evf = ev * (1 - .72 * perto); b = fu * (2 ** evf)[..., None]; y = b.mean(2, keepdims=True); b = np.maximum(y + (b - y) * sat, 0)
    fog = 1 + .16 * nuvem(H, W, 3, (6, 14, 30)); vol = np.zeros((H, W, 3), np.float32); ilum = np.zeros((H, W, 3), np.float32)
    for i, (lx, ly, r, fo, c, nf, ang, ab, alc) in enumerate(o['luzes']):
        dx, dy = xx - lx * W, yy - ly * H; d = np.hypot(dx, dy) / L; t = (np.degrees(np.arctan2(dy, dx)) - ang + 180) % 360 - 180; g = np.random.default_rng(20 + i); f = np.zeros((H, W), np.float32)
        for a in np.linspace(-ab / 2, ab / 2, nf) + g.uniform(-3, 3, nf): lg = g.uniform(2.2, 6.5); f += np.exp(-((t - a) / lg) ** 2) * g.uniform(.4, 1)
        c = np.float32(c); halo = np.exp(-(d / r) ** 1.3 * 1.6) * .95 + np.exp(-(d / (r * 3.)) ** 2) * .07; fe = f * np.exp(-d / alc * 2.6) * r_(d, .0, .07) * .30
        vol += ((halo + fe) * np.clip(fog, .35, 1.9) * fo)[..., None] * (c * (1 - np.exp(-(d / r) * 2))[..., None] + np.float32([1, .90, .72]) * np.exp(-(d / r) * 2)[..., None]); ilum += (fo * np.exp(-d / alc * 1.7))[..., None] * c
    if o.get('nevoa'): fo, c, y0, y1 = o['nevoa']; vol += (fo * r_(yy / H, y0 - .15, (y0 + y1) / 2) * (1 - r_(yy / H, (y0 + y1) / 2, y1 + .15)) * np.clip(1 + .25 * nuvem(H, W, 8, (5, 11, 24), 1.6), .4, 1.7))[..., None] * np.float32(c)
    if o.get('brilho'): bx, by, br, fo, c = o['brilho']; d = np.hypot(xx - bx * W, yy - by * H) / L; vol += (np.exp(-(d / br) ** 2) * fo)[..., None] * np.float32(c)
    b = b * (1 + 1.5 * ilum) + vol * (1 - b.clip(0, 1) * .6)
    if o.get('poca'):
        px, py, rx, ry, fo, c = o['poca']; po = np.exp(-(((xx / W - px) / rx) ** 2 + ((yy / H - py) / ry) ** 2)); b = b * (1 + po[..., None] * fo * np.float32(c) * 1.6)
    # pessoas: a mesma luz chega nelas; contraluz so na borda virada para a fonte
    ps = s * (2 ** (o.get('ev', 0) + .30 * ev * (1 - perto)))[..., None] * (.80 + .75 * ilum); cx, cy, fo, c = o['contra']; S = G(m, 7 * k); gx, gy = cv2.Sobel(S, 5, 1, 0), cv2.Sobel(S, 5, 0, 1); dx, dy = cx * W - xx, cy * H - yy
    q = np.clip(-(gx * dx + gy * dy) / ((np.hypot(gx, gy) + 1e-6) * (np.hypot(dx, dy) + 1)), 0, 1) ** 1.3 * np.clip((1 - S) * 2.1, 0, 1); q = G(q.astype(np.float32), 1.5 * k) * m; lum = s.mean(2); ps = ps * (1 + 1.0 * fo * q[..., None] * np.float32(c)) + (q * fo * .035 * (.5 + r_(lum, .0, .25)))[..., None] * np.float32(c)
    vb = np.dstack([G(b[..., i].astype(np.float32), 22 * k) for i in range(3)]); ps = ps + vb * (np.clip(1 - G(m, 9 * k), 0, 1) * 1.1 * m * .8)[..., None] + vol * .22 * m[..., None]
    pt = petalas(H, W, *o['petalas'], G(cv2.dilate(m, cv2.getStructuringElement(2, (int(38 * k) * 2 + 1,) * 2)), 4 * k), ilum) if o.get('petalas') else None
    if pt: C, A = pt['atras']; b = b * (1 - A[..., None]) + C * (1 + 1.2 * ilum) + vol * A[..., None] * .4
    y = b * (1 - m[..., None]) + ps * m[..., None]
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
        n = f'IMG_{n}.JPG'; o, v = abre(f'{e}/{n}'), abre(f'{va}/{n}'); h, w = v.shape[:2]; x, y = corte(n, o, v); m = cv2.resize(np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L')), o.shape[1::-1])[y:y + h, x:x + w]; o = o[y:y + h, x:x + w]
        if lado: t = lado / max(h, w); q = (int(w * t), int(h * t)); v, m, o = [cv2.resize(i, q, interpolation=cv2.INTER_AREA) for i in (v, m, o)]
        grava(luz(v, m.astype(np.float32) / 255, n[4:8], o, **RECEITA[n[4:8]]), f'{e}/{n}', f'{sd}/{n}'); print(n, v.shape, flush=True)
