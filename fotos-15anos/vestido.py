"""Destaque do vestido da debutante, ultimo passo de cada foto. Rosa mais vivo e luminoso, pedraria acesa, dobras com volume; o resto da cena baixa um pouco.
Nao muda forma nem corte do vestido, nem a pele. Entrada = foto pronta (base), saida = mesma foto com o vestido em destaque.
uso: vestido.py <originais> <base> <mascaras> <saida> <ajustes.json|-> <lado|0> nomes...     ajustes: forca (0 desliga), dentro=[x0,y0,x1,y1] ou [[x,y],...] (0..1: onde ela esta), fora=[retangulo ou laco, ...] (roupa rosa de outra pessoa, buque, bolo), tecido=[laco, ...] (renda branca de flash)"""
import json, os, re, shutil, sys, cv2, numpy as np
from PIL import Image
from suave import abre, acha, B
from visual import grava
from acabamento import rostos, r_
cv2.setNumThreads(1)


def corte(n, o, v):
    p = f'{os.path.dirname(os.path.abspath(__file__))}/mao/f{n[4:8]}.py'
    if os.path.exists(p):
        c = re.search(r'Foto\(\d+, \[([^\]]+)\]', open(p).read())
        if c: c = [float(i) for i in c[1].split(',')]; return int(c[0] * o.shape[1]), int(c[1] * o.shape[0])
    return acha(o, v)[:2]


def mascara(A, m, fora=(), dentro=None, pm=None, tecido=()):
    """A = Lab pequeno da foto, m = pessoas 0..1. Tecido rosa: matiz e forca medidos na area (borrados), buracos da pedraria fechados, so manchas grandes"""
    h, w = m.shape; e = max(h, w) / 900; a, b = B(A[..., 1], 3 * e), B(A[..., 2], 3 * e); hu, c = np.degrees(np.arctan2(b, a)), np.hypot(a, b)
    pes = r_(m, .4, .8); lm = B(A[..., 0], 5 * e); q = r_(hu, -48, -34) * (1 - r_(hu, 24, 34)) * r_(c, 5, 9) * (1 - r_(c, 44, 54)) * r_(lm, 15, 25) * pes
    h0, w0 = m.shape; S, R, M_ = (cv2.resize(pm[..., i], (w0, h0), interpolation=cv2.INTER_AREA) for i in (0, 1, 2)) if pm is not None else (np.zeros_like(m),) * 3; S = np.maximum(S, R); pr = 1 - r_(cv2.dilate(R, cv2.getStructuringElement(2, (2 * max(1, round(2 * e)) + 1,) * 2)), .3, .55)   # rosto e corpo
    df = np.abs(A[..., 0] - B(A[..., 0], 1.3 * e)); med = lambda r: cv2.medianBlur((df * 12).clip(0, 255).astype(np.uint8), 2 * max(1, round(r * e)) + 1).astype(np.float32) / 12   # mediana: brilho espalhado (pedraria) conta, contorno de mao ou braco nao
    st_ = B(med(6), 2 * e); pedra = r_(st_, .8, 1.35) * r_(lm, 30, 40) * (1 - r_(np.abs(hu - 14), 48, 62)) * r_(c, 1.5, 3.5) * (1 - r_(c, 27, 33)) * pes * (1 - np.maximum(r_(S, .4, .65), r_(M_, .3, .7))); q = np.maximum(q, pedra)   # corpete: renda clara com pedraria (brilho miudo), que a cor sozinha nao acha
    f8 = cv2.cvtColor(np.dstack([A[..., 0], A[..., 1], A[..., 2]]).astype(np.float32), cv2.COLOR_LAB2RGB); f8 = (f8.clip(0, 1) * 255).astype(np.uint8)
    tons = []
    for x, y, u, t in rostos(f8):
        z = (slice(max(0, int(y + .4 * t)), int(y + .75 * t)), slice(max(0, int(x + .25 * u)), int(x + .75 * u)))
        if hu[z].size: tons.append(float(np.degrees(np.arctan2(np.median(b[z]), np.median(a[z])))))
        q[max(0, int(y - .1 * t)):int(y + 1.02 * t), max(0, int(x)):int(x + u)] = 0
    zona = lambda k: B(cv2.fillPoly(np.zeros((h, w), np.uint8), [np.int32(np.array(k if np.ndim(k) == 2 else [[k[0], k[1]], [k[2], k[1]], [k[2], k[3]], [k[0], k[3]]]) * [w, h])], 1).astype(np.float32), 1.2 * e)
    lim_ = np.ones_like(q)
    if dentro: lim_ = zona(dentro)
    for k in fora: lim_ = lim_ * (1 - zona(k))
    q = q * lim_
    el = lambda r: cv2.getStructuringElement(2, (2 * max(1, round(r * e)) + 1,) * 2); u8 = cv2.morphologyEx((q > .5).astype(np.uint8), cv2.MORPH_OPEN, el(3))
    k, lb, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(u8, cv2.MORPH_CLOSE, el(9))); g = np.zeros((h, w), np.float32)
    if k > 1:
        mx = st[1:, 4].max()
        for i in range(1, k):
            if (q[lb == i] > .5).mean() > .3 and st[i, 4] > max(.004 * h * w, .06 * mx): g[lb == i] = 1
    if pm is not None:   # vao pequeno de renda lisa dentro do corpete tambem e vestido
        g = np.maximum(g, cv2.morphologyEx(g, cv2.MORPH_CLOSE, el(15)) * (m > .6) * (S < .25) * (M_ < .3) * (c > 3) * (lm > 38) * (hu < 60) * (hu > -40))
        t = np.maximum(cv2.morphologyEx(g, cv2.MORPH_CLOSE, el(5)), ((S > .5) | (M_ > .5) | ((A[..., 0] < 32) & (m > .5))) * 1.) > .5; k, lb, st, _ = cv2.connectedComponentsWithStats((~t).astype(np.uint8), connectivity=4)   # renda estourada de flash, cercada de vestido, braco e roupa escura
        for i in range(1, k):
            z = lb == i; x0, y0, l0, a0_, n0 = st[i]
            if n0 < .02 * h * w and x0 > 0 and y0 > 0 and x0 + l0 < w and m[z].mean() > .8 and c[z].mean() < 14 and lm[z].mean() > 55 and (g[cv2.dilate(z.astype(np.uint8), el(3)) > 0] > .5).mean() > .12: g[cv2.dilate(z.astype(np.uint8), el(2)) > 0] = 1
        g = g * lim_
    te = np.zeros_like(g)   # marcado a mao: renda que o flash deixou branca
    for k_ in tecido: te = np.maximum(te, zona(k_) * r_(m, .5, .8) * r_(lm, 40, 50))
    g = np.maximum(g, te)
    # pele de verdade: o tom do rosto e o tom da saia desta foto decidem o limite, ponto a ponto (mao sobre a saia, decote, braco, ponta de cabelo)
    fa, fb = cv2.medianBlur(B(A[..., 1], .9 * e).astype(np.float32), 5), cv2.medianBlur(B(A[..., 2], .9 * e).astype(np.float32), 5); hf, cf, lf = np.degrees(np.arctan2(fb, fa)), np.hypot(fa, fb), B(A[..., 0], 1.2 * e); w = (g > 0) & (c > 12)
    hs = float(np.clip(np.median(tons), 38, 65)) if tons else 50.; hd = float(np.clip(np.median(hu[w]), -20, 22)) if w.sum() > 50 else 5.; lim = hd + .62 * (hs - hd)
    pele = r_(hf, lim - 4, lim + 4) * (1 - r_(hf, 95, 110)) * r_(cf, 8.5, 12); pele = np.maximum(pele, r_(hf, 12, 24) * (1 - r_(lf, 20, 30))); mi = B(med(4), e); renda = r_(mi, .8, 1.4) * r_(lm, 30, 40) * r_(cv2.erode((pedra > .5).astype(np.float32), el(2)), .2, .6); renda = B(renda, 1.2 * e); pele = pele * (1 - renda * (1 - np.maximum(r_(S, .4, .65), M_))); pele = np.maximum(pele, r_(S, .6, .82) * r_(hf, hd + 5, hd + 14)); pele = np.maximum(pele, r_(M_, .4, .8) * r_(hf, hd + 4, hd + 12)); pele = pele * (r_(np.maximum(S, M_), .05, .2) if pm is not None else 1); pele = np.maximum(pele, r_(S, .8, .92)); pele = np.maximum(pele, r_(hf, 12, 24) * (1 - r_(lf, 20, 30))); sol = cv2.morphologyEx(cv2.morphologyEx((pele > .5).astype(np.uint8), cv2.MORPH_OPEN, el(4)), cv2.MORPH_CLOSE, el(5)); pele = np.maximum(pele, sol); pele = pele * (1 - te * (1 - np.maximum(r_(S, .35, .6), r_(M_, .3, .7)))); g2 = g * (1 - pele) * pr * lim_   # unha nao vira tecido
    g2 = cv2.morphologyEx(g2.astype(np.float32), cv2.MORPH_OPEN, el(1.2)); return B(g2, .9 * e)


def destaca(v, m, forca=1., fora=(), dentro=None, pm=None, tecido=(), croma=46., luz=3., baixa=1.):
    H, W = v.shape[:2]
    if not forca: return v, np.zeros((H // 8, W // 8), np.float32)
    e = max(H, W) / 900; w, h = int(W / e), int(H / e); s = e; z = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); up = lambda a: cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    A = cv2.cvtColor(v.astype(np.float32) / 255, cv2.COLOR_RGB2LAB); a0 = np.dstack([z(A[..., i]) for i in range(3)]); m = z(m).astype(np.float32) / 255; g = mascara(a0, m, fora, dentro, pm, tecido)
    if g.mean() < .003: return v, g
    L = A[..., 0]; G = cv2.ximgproc.guidedFilter(L / 100, up(g), max(2, int(1.5 * s)), 4e-4).clip(0, 1) * forca
    # cor: rosa puro (nem coral, nem lilas), forca puxada para o alvo; pedraria prata continua prata
    ca, cb = B(a0[..., 1], 4), B(a0[..., 2], 4); c = np.hypot(ca, cb) + 1e-3; hu = np.degrees(np.arctan2(cb, ca)); alvo = c + np.maximum(croma - c, 0) * np.clip(.25 + c / 45, 0, .8); fc = up(np.clip(alvo / c, 1, 2.2)); gi = np.radians(up((np.clip(hu, -12, 0) - hu) * .7))
    x, y = A[..., 1], A[..., 2]; pr = 1 - .75 * r_(L, 82, 95); f = 1 + (fc - 1) * G * pr; cs, sn = np.cos(gi * G), np.sin(gi * G); x, y = (x * cs - y * sn) * f, (x * sn + y * cs) * f; ad = up(np.clip(25 - B(np.hypot(ca, cb), 2) * np.clip(alvo / c, 1, 2.2), 0, 18)) * G * (1 - .8 * r_(L, 74, 88) * r_(L - cv2.GaussianBlur(L, (0, 0), 1.6 * s), .5, 3)); x, y = x + ad, y - .05 * ad   # renda quase sem cor: soma um minimo de rosa
    # luz: sobe o tecido como um todo sem achatar dobra; brilho fino vira brilho de pedra
    l = a0[..., 0]; base = cv2.ximgproc.guidedFilter(l / 100, l / 100, 14, 2e-3) * 100; md = float(np.average(base, weights=g + 1e-6)); ganho = luz * np.clip((74 - md) / 20, -.3, 1.6) * r_(base, 4, 30) * (1 - r_(base, 72, 90)); dob = (base - B(base, 28)) * .38
    fino = L - cv2.GaussianBlur(L, (0, 0), 1.6 * s); L2 = L + (up(ganho + dob) + np.maximum(fino, 0) * .55 + np.minimum(fino, 0) * .2) * G; L2 = np.where(L2 > 90, 90 + 9 * (1 - np.exp(-(L2 - 90) / 9)), L2); L2 = np.maximum(L2, np.minimum(L, 100) * (L > 90))
    p = np.maximum(L2 - np.maximum(cv2.GaussianBlur(L2, (0, 0), 3 * s) + 12, 62), 0) * G; L2 = L2 + up(B(z(p.astype(np.float32)), 1.6) * 1.3 + B(z(p.astype(np.float32)), 6) * 1.2) * (1 - r_(L2, 80, 96))
    # o resto: fundo um passo atras, e rosa do painel/toalha nao disputa com o vestido
    fd = 1 - np.clip(B(np.maximum(m, g), 5), 0, 1); hr = np.degrees(np.arctan2(B(a0[..., 2], 2), B(a0[..., 1], 2))); ro = r_(hr, -45, -30) * (1 - r_(hr, 30, 45)) * r_(np.hypot(a0[..., 1], a0[..., 2]), 10, 18); F = up(fd) * min(forca, 1) * baixa; L2 = L2 * (1 - F * (.07 + .06 * up(ro))); k = 1 - F * (.10 + .16 * up(ro)); x, y = x * k, y * k
    r = cv2.cvtColor(np.dstack([L2.clip(0, 100), x, y]).astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1); return (r * 255 + .5).astype(np.uint8), g


if __name__ == '__main__':
    e, va, mm, sd, j, lado, *so = sys.argv[1:]; J = {} if j == '-' else json.load(open(j)); os.makedirs(sd, exist_ok=True); lado = int(lado)
    for n in so:
        o, v = abre(f'{e}/{n}'), abre(f'{va}/{n}'); h, w = v.shape[:2]; x, y = corte(n, o, v); m = cv2.resize(np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L')), o.shape[1::-1])[y:y + h, x:x + w]
        if m.shape != (h, w): m = cv2.resize(m, (w, h))
        pp = f'{os.path.dirname(os.path.abspath(mm))}/pele/{n[:-4]}.png'; pm = cv2.imread(pp).astype(np.float32) / 255 if os.path.exists(pp) else None; assert pm is not None or not J.get(n, {}).get('forca', 1), 'falta o mapa de pele (pelemap.py): ' + n
        if lado: t = lado / max(h, w); q = (int(w * t), int(h * t)); v, m = cv2.resize(v, q, interpolation=cv2.INTER_AREA), cv2.resize(m, q, interpolation=cv2.INTER_AREA)
        r, g = destaca(v, m, pm=pm, **J.get(n, {}))
        if lado: Image.fromarray((np.clip(cv2.resize(g, (300, int(300 * g.shape[0] / g.shape[1]))), 0, 1) * 255).astype(np.uint8)).save(f'{sd}/{n[:-4]}_m.png')
        if r is v and not lado: shutil.copy2(f'{va}/{n}', f'{sd}/{n}'); print(n, 0, flush=True); continue   # sem vestido: arquivo intacto
        grava(r, f'{e}/{n}', f'{sd}/{n}'); print(n, round(float(g.mean()), 3), flush=True)
