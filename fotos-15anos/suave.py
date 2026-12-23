"""Revelacao unica (v3): a LUZ vem da foto original, com uma curva so; da versao anterior ficam o corte, os retoques e a parede limpa.
Motivo: tres etapas empilhadas somavam contraste/cor/nitidez e a foto parecia estourada. Nao muda forma de ninguem.
uso: suave.py <originais> <versao anterior> <mascaras> <saida> <ajustes.json|-> <lado_max|0> nomes...
ajustes por foto: rosto (L alvo), brilho (soma em L), cor (croma x original), fundo (EV), propria (1 = usa a luz da propria versao anterior: ensaio com fundo desfocado/flores)"""
import json, os, sys, cv2, numpy as np
from PIL import Image, ImageOps
from visual import grava
from acabamento import rostos, r_
cv2.setNumThreads(1)
PAD = dict(rosto=67, brilho=0, cor=1.17, fundo=-.50, propria=0, contraste=1.35, teto=90, djretoque=0, corfundo=0, abre=0, vestido=1)
B = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)


def abre(p): return np.asarray(ImageOps.exif_transpose(Image.open(p)).convert('RGB'))


def acha(o, v):
    """onde o corte v esta dentro da original o (mesma escala)"""
    if o.shape == v.shape: return 0, 0, 1.
    g = lambda a: cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); bor = lambda a: cv2.magnitude(cv2.Sobel(a, 5, 1, 0), cv2.Sobel(a, 5, 0, 1)); go, gv = g(o), g(v); e = 6
    mi = lambda a: cv2.resize(a, (a.shape[1] // e, a.shape[0] // e), interpolation=cv2.INTER_AREA)
    _, c, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(bor(mi(go)), bor(mi(gv)), cv2.TM_CCOEFF_NORMED)); x, y = x * e, y * e
    h, w = gv.shape; t = 700; a, b = (h - t) // 2, (w - t) // 2; p = 14; y0, x0 = max(0, y + a - p), max(0, x + b - p)
    _, c2, _, (dx, dy) = cv2.minMaxLoc(cv2.matchTemplate(bor(go[y0:y + a + t + p, x0:x + b + t + p]), bor(gv[a:a + t, b:b + t]), cv2.TM_CCOEFF_NORMED))
    x, y = x0 + dx - b, y0 + dy - a
    return int(np.clip(x, 0, o.shape[1] - w)), int(np.clip(y, 0, o.shape[0] - h)), float(max(c, c2))


def suave(o, v, m, **k):
    k = {**PAD, **k}; H, W = v.shape[:2]; e = max(H, W) / 900; w, h = int(W / e), int(H / e)
    z = lambda a: cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA); up = lambda a: cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    lab = lambda a: cv2.cvtColor(a.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    A, V = lab(v if k['propria'] else o), lab(v); L = A[..., 0]
    if k['corfundo']:                                                                     # fundo que saiu cinza na versao anterior: cor da original
        t = k['corfundo'] * (1 - cv2.GaussianBlur(cv2.resize(m, (W, H)).astype(np.float32) / 255, (0, 0), 2 * e)); V[..., 1:] += (A[..., 1:] - V[..., 1:]) * t[..., None]
    if not k['propria']:                                                                  # ruido fino da camera, de leve
        q = L / 100; L = 100 * (q + .55 * (cv2.ximgproc.guidedFilter(q, q, max(2, int(e * .7)), 2.5e-4) - q))
    l = z(L); m = z(m) / 255; fs = rostos(cv2.resize(v, (w, h), interpolation=cv2.INTER_AREA)); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # luz larga separada do detalhe: o brilho duro do flash desce, a sombra abre, a textura fica
    base = cv2.ximgproc.guidedFilter(l, l, 30, 120.); reg = np.zeros((h, w), np.float32); g = []
    for x, y, u, t in fs:
        c = l[max(0, int(y + .25 * t)):int(y + .8 * t), max(0, int(x + .22 * u)):int(x + .78 * u)]
        if c.size: g.append((float(np.percentile(c, 60)), u * t)); reg = np.maximum(reg, np.exp(-(((xx - x - u / 2) / (u * 1.0)) ** 2 + ((yy - y - t / 2) / (t * 1.0)) ** 2)))
    G = np.array(g) if g else None; pretos = float(np.percentile(l, .6))
    f = np.average(G[:, 0], weights=G[:, 1]) if g else (float(np.median(l[m > .6])) if (m > .6).mean() > .05 else 50.)
    alvo = f + (k['rosto'] - f) * .72 if g else f + (55 - f) * .35                         # pele escura continua escura
    p0, p1 = min(pretos * .75, 9), 100.; F = lambda t: np.clip((t - p0) / (p1 - p0), 0, 1) * 100
    gm = np.clip(np.log(np.clip(alvo + k['brilho'], 20, 85) / 100) / np.log(max(F(f), 12) / 100), .62, 1.25)
    gente = l[np.maximum(m, reg) > .6]                                                    # a parte clara das pessoas manda no limite: vestido e braco nao estouram por causa de um rosto escuro
    if gente.size > 800:
        t = float(np.percentile(gente, 93)); gm = max(gm, min(1.15, np.log(max(min(83, t + 10), 40) / 100) / np.log(min(F(t), 98) / 100)))
    if k['propria']: gm = float(np.clip(gm, .97, 1.06))
    def curva(t):
        t = F(t) / 100; t = t ** gm; t = t + .035 * k['contraste'] * np.sin((t - .5) * 2 * np.pi); c = k['teto'] / 100; j = .74
        return 100 * np.where(t > j, j + (c - j) * (1 - np.exp(-(t - j) / (c - j))), t) + 1.2 * (1 - np.clip(t, 0, 1)) ** 4   # branco com volume, preto sem tapar
    nb = curva(base); dl = (nb - base); gan = np.clip((curva(base + 4) - curva(base - 4)) / 8, .72, 1.25)
    pf = np.zeros((h, w), np.float32); so = np.full((h, w), 1e-3, np.float32)
    for x, y, u, t in fs:                                                                 # cada rosto no seu ponto, com transicao larga
        q = (slice(max(0, int(y + .25 * t)), int(y + .8 * t)), slice(max(0, int(x + .22 * u)), int(x + .78 * u)))
        if l[q].size: f0 = float(np.percentile(l[q], 60)); a = float(np.clip((f0 + .72 * (k['rosto'] - 2 - f0) + k['brilho'] - np.percentile(nb[q], 60)) * .7, -7, 11)); e2 = np.exp(-(((xx - x - u / 2) / (u * 1.2)) ** 2 + ((yy - y - t * .6) / (t * 1.4)) ** 2)); pf += a * e2; so += e2
    nb = nb + B(pf / np.maximum(so, 1), 4) * r_(nb, 8, 30)
    if k['abre'] and fs:                                                                   # pessoa na sombra atras de algo aceso: luz larga a partir do rosto, sem mexer no neon
        x, y, u, t = max(fs, key=lambda i: i[2] * i[3]); nb = nb + k['abre'] * np.exp(-(((xx - x - u / 2) / (u * 2.6)) ** 2 + ((yy - y - t * 1.6) / (t * 3)) ** 2)) * r_(nb, 5, 25) * (1 - r_(nb, 65, 85))
    L2 = up(nb) + (L - up(base)) * up(gan)
    perto = np.clip(B(np.maximum(m, reg), 110) * 1.5, 0, 1); esc = float(r_(np.median(nb[perto < .4]), 14, 42)) if (perto < .4).sum() > 500 else 0
    d = np.hypot((xx - w / 2) / (w * .62), (yy - h / 2) / (h * .64)); L2 = L2 * 2 ** (up(k['fundo'] * esc * (1 - perto) - .13 * r_(d, .78, 1.4)) / 2.4)
    L2 = np.where(L2 > 84, 84 + 11 * (1 - np.exp(-(L2 - 84) / 11)), L2)
    ac = r_(L, 94, 99.5); L2 = L2 * (1 - ac) + np.maximum(L2, 97) * ac                      # luz acesa (neon, pedraria) continua acesa
    # cor: tom da versao limpa, forca segurada perto da original
    ca, cv_ = np.hypot(A[..., 1], A[..., 2]), np.hypot(V[..., 1], V[..., 2]) + 1e-3
    lim = z(ca); lim = up(B(lim, 1.2)) * (1.0 if k['propria'] else 1); cl = up(B(z(L2), 2)) / np.maximum(up(B(z(L), 2)), 8); lim = lim * k['cor'] * np.clip(cl, .8, 1.35) ** .7 + 1.5
    c = np.where(cv_ > lim, lim + (cv_ - lim) * .15, cv_); c = np.where(c > 52, 52 + (c - 52) * .5, c)
    ha, hv = np.arctan2(A[..., 2], A[..., 1]), np.arctan2(V[..., 2], V[..., 1])           # tecido de cor forte (vermelho, rosa): tom da original; parede e mancha de DJ retocada ficam com a versao limpa
    wc = r_(ca, 22, 34) * r_(cv_ / np.maximum(ca, 1), .7, .85) * (1 - r_(np.degrees(ha), 40, 56)) * r_(np.degrees(ha), -70, -50); hv = hv + np.arctan2(np.sin(ha - hv), np.cos(ha - hv)) * wc
    a, b = np.cos(hv) * c, np.sin(hv) * c
    an = np.degrees(np.arctan2(b, a)); rg = up(reg); sk = r_(an, 42 - 20 * rg, 52 - 18 * rg) * (1 - r_(an, 72, 82)) * r_(c, 9, 15) * (1 - r_(c, 38, 48)) * up(np.maximum(m, reg))   # flor vermelha nao e pele; sk = B(sk.astype(np.float32), 1.2 * e)
    a0, b0 = B(z(A[..., 1]), 1.5), B(z(A[..., 2]), 1.5); h0, c0 = np.degrees(np.arctan2(b0, a0)), np.hypot(a0, b0)
    so = r_(h0, 24, 38) * (1 - r_(h0, 76, 86)) * r_(c0, 7, 12) * (1 - r_(c0, 46, 56)) * np.maximum(m, reg)   # pele achada na original, sem os buracos da versao anterior
    ks = up(np.clip(B(cv2.morphologyEx(so.astype(np.float32), cv2.MORPH_CLOSE, np.ones((7, 7))), 2.5), 0, 1))              # pele perto do flash: luz e cor voltam da original
    if not k['propria']:
        cap = np.maximum(66, up(B(z(L), 3)) + 4); lb = up(B(z(L2), 3)); L2 = L2 - np.maximum(lb - cap, 0) * .85 * ks
        if not k['djretoque']:
            q = ks * r_(up(B(z(L), 3)), 48, 62); a, b = a + (A[..., 1] * 1.1 - a) * q, b + (A[..., 2] * 1.1 - b) * q; c = np.hypot(a, b); an = np.degrees(np.arctan2(b, a))
    q = c * (1 + sk * (np.where(c > 25, (25 + (c - 25) * .5) / np.maximum(c, 1), 1) - 1)); an2 = np.radians(an + (55 - an) * np.where(an > 55, .5, .25) * np.maximum(sk, ks))
    a, b = np.where(sk > .02, q * np.cos(an2), a), np.where(sk > .02, q * np.sin(an2), b)
    # pele laranja ou vermelha volta ao tom de pele: corrige so a cor geral (borrada), boca e textura ficam
    if not k['propria']:
        ab, bb = B(z(a), 7), B(z(b), 7); hb, cb = np.degrees(np.arctan2(bb, ab)), np.hypot(ab, bb) + 1e-3
        kp = np.clip(B(np.maximum(so, r_(h0, 14, 26) * (1 - r_(h0, 76, 86)) * r_(c0, 7, 12) * reg).astype(np.float32), 5), 0, 1)
        nh = hb + np.where(hb < 53, (53 - hb) * .65, np.where(hb > 64, (64 - hb) * .5, 0)); nc = np.where(cb > 25, 25 + (cb - 25) * .45, cb)
        a = a + up((nc * np.cos(np.radians(nh)) - ab) * kp); b = b + up((nc * np.sin(np.radians(nh)) - bb) * kp)
    if k['vestido']:                                                                      # tecido rosa nao vira coral: tom volta para o da original (ate 14 graus) e a forca fica em no maximo 1,25x
        O = lab(k.get('ref', o)); oa, ob = B(z(O[..., 1]), 5), B(z(O[..., 2]), 5); xa, xb = B(z(a), 5), B(z(b), 5); ho, hx = np.degrees(np.arctan2(ob, oa)), np.degrees(np.arctan2(xb, xa)); co, cx = np.hypot(oa, ob), np.hypot(xa, xb) + 1e-3
        kv = B((r_(ho, -40, -25) * (1 - r_(ho, 26, 36)) * r_(co, 6, 11) * m).astype(np.float32), 2.5) * k['vestido']
        gi = np.radians(np.clip(ho - hx, -14, 0) * kv); fc = up(1 + (np.minimum(1, co * 1.25 / cx) - 1) * kv); cs, sn = up(np.cos(gi)), up(np.sin(gi)); a, b = (a * cs - b * sn) * fc, (a * sn + b * cs) * fc
    mc = up(np.maximum(m, .6)); b = b + 1.2 * mc * r_(L2, 25, 60)                              # calor leve, igual no album todo
    x = np.clip(cv2.cvtColor(np.dstack([np.clip(L2, 0, 100), a, b]).astype(np.float32), cv2.COLOR_LAB2RGB), 0, 1)
    return (x * 255 + .5).astype(np.uint8)


if __name__ == '__main__':
    e, va, mm, sd, j, lado, *so = sys.argv[1:]; A = {} if j == '-' else json.load(open(j)); os.makedirs(sd, exist_ok=True)
    for n in so:
        o, v = abre(f'{e}/{n}'), abre(f'{va}/{n}'); x, y, c = acha(o, v); h, w = v.shape[:2]; m = np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L')); m = cv2.resize(m, o.shape[1::-1])[y:y + h, x:x + w]; o = o[y:y + h, x:x + w]
        if int(lado):
            t = int(lado) / max(h, w); s = (int(w * t), int(h * t)); o, v, m = [cv2.resize(i, s, interpolation=cv2.INTER_AREA) for i in (o, v, m)]
        grava(suave(o, v, m, **A.get(n, {})), f'{e}/{n}', f'{sd}/{n}'); print(n, x, y, round(c, 2), flush=True)
