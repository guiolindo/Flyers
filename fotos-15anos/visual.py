"""Visual 'editorial' (2a versao), a partir do ORIGINAL: luz macia, parede limpa, profundidade. Nao muda forma de ninguem.
uso: visual.py <originais> <mascaras> <saida> <ajustes.json> [nome.JPG ...]
ajustes por foto: ev, fundo_ev, fundo_sat, desfoque (px em 1800), pele, calor, rosa (cor do vestido), denso (vestido mais fundo), contraste, macio, corte[x0,y0,x1,y1] (em 1800), retoques (ops do retocar.py)
"""
import io, json, os, sys
import cv2, numpy as np, piexif
from PIL import Image, ImageOps
from editar import rampa, pessoas
PAD = dict(ev=0, fundo_ev=-.55, fundo_sat=.75, desfoque=9, pele=.55, calor=0., corte=None, rosa=.42, denso=0., contraste=.8, macio=.80, magenta=0., bokeh=None, luzes=None, contraluz=None, apagar=None, frente=None, chao=[.55, 1.0], feixes=None, poeira=None, foco=None, pb=0, seletiva=None, foto=None, inteira=0, todos=0, teto_fundo=None, alvo=.30, leve=0)
B = lambda a, r: cv2.GaussianBlur(a, (0, 0), r)


def bl(a, r):                       # desfoque grande, rapido
    e = max(1, int(r / 4)); h, w = a.shape[:2]
    return cv2.resize(B(cv2.resize(a, (w // e, h // e), interpolation=cv2.INTER_AREA), r / e), (w, h), interpolation=cv2.INTER_LINEAR) if e > 1 else B(a, r)


def rostos(im, k):
    h, w = im.shape[:2]; p = cv2.resize(im, (int(w / k), int(h / k)), interpolation=cv2.INTER_AREA)
    d = cv2.FaceDetectorYN.create(os.path.expanduser('~/.cache/modelos/yunet.onnx'), '', (p.shape[1], p.shape[0]), .7)
    f = d.detect(p[..., ::-1].copy())[1]
    return [] if f is None else [x[:4] * k for x in f if x[2] > 45]


def disco(r, borda=.25):
    n = int(r) + 2; yy, xx = np.mgrid[-n:n + 1, -n:n + 1].astype(np.float32); d = np.hypot(xx, yy)
    return (np.clip(r - d + .5, 0, 1) * (1 + borda * np.clip((d - r * .7) / (r * .3), 0, 1))).astype(np.float32)


def lente(bg, s, m, k, o):
    """tudo atras da pessoa: bokeh = [raio, ganho, limiar, y0, y1] abre os pontos de luz REAIS em disco;
    luzes = [[x, y, raio, forca, r, g, b], ...] luzes desfocadas acrescentadas; contraluz = [x, y, raio, forca, r, g, b] claridade suave."""
    H, W = m.shape; h, w = int(H / k), int(W / k); z = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    f = z(1 - m)[..., None]; add = np.zeros((h, w, 3), np.float32)
    if o['bokeh']:
        r, g, lim, y0, y1 = o['bokeh']; p = z(s) * cv2.erode((f[..., 0] > .97).astype(np.float32), np.ones((9, 9)))[..., None]; p[:y0] = 0; p[y1:] = 0; pt = np.maximum(p - np.maximum(B(p, 12), lim), 0)
        q = disco(r); add += cv2.filter2D(pt, -1, q / q.sum()) * g
    if o['apagar']: bg = bg * (1 - o['apagar'][1] * cv2.resize(rampa(np.repeat(np.arange(h, dtype=np.float32)[:, None], w, 1), o['apagar'][0] - 30, o['apagar'][0] + 30).astype(np.float32), (W, H)))[..., None]   # [y, quanto]: escurece o fundo abaixo de y
    for x, y, r, fo, *c in o['luzes'] or []:
        q = disco(r, .35); n = q.shape[0] // 2; x, y = int(x), int(y); y0, y1, x0, x1 = max(0, y - n), min(h, y + n + 1), max(0, x - n), min(w, x + n + 1)
        if y1 > y0 and x1 > x0: add[y0:y1, x0:x1] += q[y0 - y + n:y1 - y + n, x0 - x + n:x1 - x + n, None] * np.float32(c) * fo
    add = B(add, .9)
    for x, y, ang, n, larg, fo, *c in o['feixes'] or []:      # raios de luz atras da pessoa: origem, direcao, quantidade, abertura (graus), forca, cor
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); t = np.degrees(np.arctan2(yy - y, xx - x)) - ang; t = (t + 180) % 360 - 180; r = np.hypot(xx - x, yy - y)
        g = np.random.default_rng(int(x) + 7); v = np.zeros((h, w), np.float32)
        for a in np.linspace(-larg / 2, larg / 2, n) + g.uniform(-2, 2, n): v += np.exp(-((t - a) / g.uniform(4, 9)) ** 2) * g.uniform(.45, 1)
        nev = B(g.normal(0, 1, (h // 8 + 1, w // 8 + 1)).astype(np.float32), 14); nev = cv2.resize(nev / nev.std(), (w, h), interpolation=cv2.INTER_CUBIC)
        add += (v * np.exp(-r / (1.0 * max(h, w))) * rampa(r, 60, 420) * np.clip(1 + .35 * nev, .25, 1.8) * fo)[..., None] * np.float32(c)
    if o['contraluz']:
        x, y, r, fo, *c = o['contraluz']; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        add += np.exp(-(((xx - x) / r) ** 2 + ((yy - y) / r) ** 2) * 1.2)[..., None] * np.float32(c) * fo
    return bg + cv2.resize(add.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC).clip(0) + np.random.default_rng(3).normal(0, .0012, (H, W, 1)).astype(np.float32)


def poeira(s, m, k, o):
    """brilho dourado desfocado perto da lente: [quantos, raio_max, forca, r, g, b, semente]; desvia do rosto"""
    q, R, fo, *c, sem = o['poeira']; H, W = m.shape; h, w = int(H / k), int(W / k); g = np.random.default_rng(sem); a = np.zeros((h, w, 3), np.float32); fs = o['_fs']
    for _ in range(q):
        x, y = g.uniform(0, w), g.uniform(0, h); r = R * g.uniform(.12, 1) ** 1.8 + 1.5
        if any(abs(x - (f[0] + f[2] / 2) / k) < f[2] / k * .95 and abs(y - (f[1] + f[3] / 2) / k) < f[3] / k * .95 for f in fs): continue
        borda = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)); d = disco(r, .4); n = d.shape[0] // 2; xi, yi = int(x), int(y)
        y0, y1, x0, x1 = max(0, yi - n), min(h, yi + n + 1), max(0, xi - n), min(w, xi + n + 1); a[y0:y1, x0:x1] += (d[y0 - yi + n:y1 - yi + n, x0 - xi + n:x1 - xi + n] * fo * g.uniform(.3, 1) * min(1, .25 + borda) * (4 / (r + 3)) ** .6)[..., None] * np.float32(c)
    return s + np.maximum(cv2.resize(B(a, .8), (W, H), interpolation=cv2.INTER_CUBIC), 0)


def frente(s, k, pasta, itens):
    """primeiro plano desfocado, com flores/folhas REAIS da propria festa.
    item: [foto, [x0,y0,x1,y1], escala, giro, x, y, desfoque, luz] (coordenadas em 1800, x/y = centro do cacho na foto final)"""
    H, W = s.shape[:2]; h, w = int(H / k), int(W / k); al = np.zeros((h, w), np.float32); cor = np.zeros((h, w, 3), np.float32)
    for foto, (x0, y0, x1, y1), esc, giro, x, y, r, luz, *forma in itens:
        im = ImageOps.exif_transpose(Image.open(f'{pasta}/{foto}')).convert('RGB'); im.thumbnail((1800, 1800)); p = np.asarray(im)[y0:y1, x0:x1].astype(np.float32) / 255
        yc = cv2.cvtColor(p, cv2.COLOR_RGB2YCrCb); a = rampa(yc[..., 1], .54, .60)
        verde = rampa(p[..., 1] - np.maximum(p[..., 0], p[..., 2]), .02, .07); a = np.maximum(a, verde)
        a = cv2.morphologyEx(B(a.astype(np.float32), 1.2), cv2.MORPH_CLOSE, np.ones((9, 9)))
        hh, ww = a.shape; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); d = np.hypot((xx - ww / 2) / (ww / 2), (yy - hh / 2) / (hh / 2)); a = a * (1 - rampa(d, .78, 1.0)) if not forma else (1 - rampa(d, .9, .98)).astype(np.float32)   # 'oval': balao, bola
        M = cv2.getRotationMatrix2D((ww / 2, hh / 2), giro, esc); M[:, 2] += (x - ww / 2, y - hh / 2)
        pr = cv2.warpAffine(p ** 2.2 * a[..., None] * luz, M, (w, h)); aa = cv2.warpAffine(a.astype(np.float32), M, (w, h))
        q = disco(r, .15); q /= q.sum(); pr, aa = B(cv2.filter2D(pr, -1, q), r * .22), B(cv2.filter2D(aa, -1, q), r * .22)
        aa = np.clip(aa * 1.15, 0, 1); pr *= 1.15
        cor = cor * (1 - aa[..., None]) + pr; al = al * (1 - aa) + aa
    u = lambda t: cv2.resize(t, (W, H), interpolation=cv2.INTER_CUBIC)
    return s * (1 - np.clip(u(al), 0, 1))[..., None] + np.maximum(u(cor), 0) * (1 + np.random.default_rng(4).normal(0, .03, (H, W, 1)).astype(np.float32))


def preto_branco(x, m, k, mistura=(.36, .50, .14), pele=.60, ombro=.55, textura=1.8, relevo=1.25, luz=1.06, roupa=1.45, claro=.80, preto=.02, grao=.007, tudo=0):
    """P&B tratado (nao e dessaturar): a pele sai do verde/azul, onde mora a textura (o vermelho deixa o rosto liso);
    a claridade da pele e da roupa e segurada separada do detalhe, e o detalhe volta reforcado.
    pele: a partir de que tom a pele e segurada; ombro: quanto sobra do excesso; textura/roupa: ganho do detalhe; relevo: volume do rosto; luz: clareia a pele depois; claro: teto do branco da roupa"""
    H, W = x.shape[:2]; gf = lambda v, r, e: cv2.ximgproc.guidedFilter(v, v, max(2, int(r * k)), e)
    yc = cv2.cvtColor(x, cv2.COLOR_RGB2YCrCb); p = np.clip(m if m.max() <= 1 else m / 255., 0, 1).astype(np.float32)
    sk = rampa(yc[..., 1], .525, .555) * (1 - rampa(yc[..., 1], .67, .70)) * (1 - rampa(yc[..., 2], .485, .505)) * rampa(yc[..., 0], .12, .22) * p
    sk = np.clip(B(cv2.morphologyEx(sk.astype(np.float32), cv2.MORPH_CLOSE, np.ones((9, 9))), 3 * k), 0, 1)
    if tudo: sk = B(p, 1.5 * k)                                                              # luz colorida na pele engana a mascara: trata a pessoa toda por igual, sem emenda
    g = x @ np.float32(mistura)
    fino = gf(g, 5, 4e-4); base = gf(fino, 26, .012); d1, d2 = g - fino, fino - base        # poro/fio  |  relevo do rosto
    seg = lambda b, t, q: np.where(b > t, t + (b - t) * q, b)
    b = base * (1 - sk) + seg(base, pele, ombro) * sk; b = b * (1 - p * (1 - sk)) + seg(b, claro - .12, .45) * p * (1 - sk)
    c = 1 + ((textura - 1) * sk + (roupa - 1) * (1 - sk)) * p
    d1 = np.sign(d1) * np.maximum(np.abs(d1) - .0025, 0)                                     # o ruido da camera nao e textura
    r = 1 + ((relevo - 1) * sk + (roupa - 1) * (1 - sk)) * p
    y = b * (1 + (luz - 1) * sk) + d2 * r + d1 * np.minimum(c, 1.6)
    y = np.clip((y - preto) / (1 - preto), 0, 1); y = y + .035 * np.sin((y - .5) * 2 * np.pi) * (1 - .6 * sk)
    n = B(np.random.default_rng(5).normal(0, 1, (H, W)).astype(np.float32), .55 * k)
    y = y + n / n.std() * grao * (1 - .6 * sk)
    return y[..., None] * np.float32([1.012, 1., .982])


def visual(im, m, **o):
    o = {**PAD, **o}; H, W = im.shape[:2]; k = max(H, W) / 1800
    s = im.astype(np.float32) / 255; m = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    m = np.clip(m, 0, 1) if not o['inteira'] else np.ones((H, W), np.float32)
    if o['todos'] and not o['inteira']:            # segundo recorte: quem o primeiro deixou de fora entra tambem
        z = lambda a: cv2.resize(a.astype(np.float32), (int(W / k), int(H / k)), interpolation=cv2.INTER_AREA)
        g = z(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)) / 255; p2 = z(pessoas(im, W, H)); m1 = z(m)
        p2 = np.clip(cv2.ximgproc.guidedFilter(g, p2, 8, 1e-4), 0, 1); perto = B(cv2.dilate((m1 > .5).astype(np.float32), np.ones((15, 15))), 4)
        m = np.maximum(m, cv2.resize((rampa(p2, .35, .8) * (1 - perto)).astype(np.float32), (W, H)))
    # 1. ruido: cor bem limpa, luz de leve
    if not o['leve']:
        yc = cv2.cvtColor(s, cv2.COLOR_RGB2YCrCb); Y = yc[..., 0]
        for c in (1, 2): yc[..., c] = cv2.ximgproc.guidedFilter(Y, yc[..., c], int(5 * k), 6e-4)
        Y = cv2.ximgproc.guidedFilter(Y, Y, max(2, int(1.2 * k)), 1.2e-4)
        yc[..., 0] = Y; s = np.clip(cv2.cvtColor(yc, cv2.COLOR_YCrCb2RGB), 0, 1)
    s = s ** 2.2       # luz linear; leve=1: entrada ja e a edicao aprovada, sem novo tratamento de ruido
    # 2. exposicao: rosto maior no ponto certo
    fs = rostos(im, k); lum = lambda a: a @ np.float32([.2126, .7152, .0722])
    L = lum(s); med = [np.median(L[int(y + .25 * h):int(y + .8 * h), int(x + .25 * w):int(x + .75 * w)]) for x, y, w, h in fs]
    ref = float(np.average(med, weights=[f[2] ** 2 for f in fs])) if fs else .2
    if not fs: ref = float(np.exp(np.mean(np.log(L[::8, ::8] + .01)))) * 1.75 + .02
    ga = float(np.clip(o['alvo'] / ref, .7, 3.2)); pp = L[::6, ::6][m[::6, ::6] > .6]
    if len(pp) > 500: ga = min(ga, max(.75, 1.5 / float(np.percentile(pp, 98) + 1e-3)))                     # roupa clara manda no limite
    if o['leve']: ga = float(np.clip(ga, .85, 1.12))
    s *= ga * 2 ** o['ev']
    # 3. fundo: neutraliza a parede, escurece e desfoca sem puxar cor da pessoa
    s = s.astype(np.float32); f = 1 - m; g = lum(s)[..., None]; bg = g + (s - g) * o['fundo_sat']
    fe = o['fundo_ev']
    if o['leve'] and (f > .9).mean() > .05: fe *= float(rampa(np.float32(np.median(L[::6, ::6][f[::6, ::6] > .9]) * ga), .012, .06))    # fundo que ja e escuro nao escurece mais
    bg = bg * 2 ** fe
    if o['teto_fundo'] and (f > .9).mean() > .05:   # parede nunca mais clara que o teto
        md = float(np.median(lum(bg)[::6, ::6][f[::6, ::6] > .9])); bg *= min(1., max(.3, o['teto_fundo'] / (md + 1e-4)))
        lb = lum(bg)[..., None]; bg = bg / np.maximum(lb, 1e-4) * np.where(lb > .35, .35 + .4 * (1 - np.exp(-(lb - .35) / .4)), lb)
    if o['desfoque']:
        # desfoque de LENTE: disco (nao gaussiano), em luz linear, crescendo com a distancia; nada da pessoa vaza para o fundo
        h, w = int(H / k), int(W / k); z = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
        pb = z(bg); pf = cv2.erode((z(f) > .97).astype(np.float32), np.ones((3, 3))); pb = pb * (1 + 1.5 * rampa(lum(pb), .25, .8))[..., None]
        def lens(r):
            q = disco(r, .12); q /= q.sum(); n = cv2.filter2D(pb * pf[..., None], -1, q); d = cv2.filter2D(pf, -1, q)[..., None]
            g = B(pb * pf[..., None], r * 1.6) / (B(pf, r * 1.6)[..., None] + 1e-4); t = np.clip(d / .15, 0, 1); return (n / (d + 1e-4)) * t + g * (1 - t)
        R = o['desfoque'] * 1.7; a1, a2 = lens(max(1.2, R * .5)), lens(R)
        yy = np.repeat(np.linspace(0, 1, h, dtype=np.float32)[:, None], w, 1); pes = rampa(yy, *o['chao']).astype(np.float32)[..., None] if o['chao'] else 0
        bb = a2 * (1 - pes) + a1 * pes; bb = cv2.resize(bb.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        bb = np.maximum(bb, 0); bb += np.random.default_rng(2).normal(0, .012, (H, W)).astype(np.float32)[..., None] * np.sqrt(np.clip(bb, 0, 1))
        bg = np.maximum(bb, 0)
    if o['bokeh'] or o['luzes'] or o['contraluz'] or o['feixes']: bg = lente(bg, s, m, k, o)
    # 4. luz macia nas pessoas: baixa o estouro do flash, abre sombra, relevo suave
    L = np.maximum(lum(s), 1e-4); lg = np.log2(L); base = cv2.ximgproc.guidedFilter(lg, lg, int(28 * k), .25)
    det = lg - base; alvo = np.log2(.27); nb = alvo + (base - alvo) * np.where(base > alvo, o['macio'] * .72, o['macio'])
    s = s * (2 ** (nb + det * 1.0 - lg))[..., None]
    # 5. pele: iguala manchas de tamanho medio, guarda o poro
    s = s.astype(np.float32); sr = np.clip(s, 0, 4) ** (1 / 2.2); yc = cv2.cvtColor(sr, cv2.COLOR_RGB2YCrCb); Y = yc[..., 0]
    a, b = yc[..., 1] - .5, .5 - yc[..., 2]
    ang = np.degrees(np.arctan2(a, b)); cro = np.hypot(a, b)
    pele = rampa(cro, .035, .06) * (1 - rampa(np.abs(ang - 50), 16, 28)) * rampa(Y, .15, .28) * m
    reg = np.zeros((H, W), np.float32)
    for x, y, w, h in fs: cv2.ellipse(reg, (int(x + w / 2), int(y + h * .5)), (int(w * .62), int(h * .72)), 0, 0, 360, 1, -1)
    reg = bl(reg, 8 * k) if fs else reg
    pele = B(pele.astype(np.float32), 1.5 * k) * (.45 + .55 * reg)
    fino, medio = B(Y, 1.1 * k), cv2.ximgproc.guidedFilter(Y, Y, int(9 * k), .0035)
    Y = Y + (medio - fino) * pele * o['pele']
    for x, y, w, h in fs:                                        # rosto um passo acima do corpo
        yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32); d = np.hypot((xx - x - w / 2) / (w * 1.1), (yy - y - h / 2) / (h * 1.1))
        Y = Y * (1 + .07 * cv2.resize(np.exp(-d ** 2 * 1.4), (W, H)) * m)
    rosa = B((rampa(cro, .02, .05) * (1 - rampa(np.abs(ang + 25), 45, 65))).clip(0, 1).astype(np.float32), 1.5 * k)   # tecido rosa/magenta, fora da pele
    Y = Y * (1 - o['denso'] * rosa * m * (1 - rampa(Y, .62, .9)))        # tecido mais profundo, pedraria continua acesa
    yc[..., 0] = Y
    for c in (1, 2): yc[..., c] = .5 + (yc[..., c] - .5) * (1 + .10 * (1 - pele)) * (1 + o['rosa'] * rosa)
    yc[..., 2] += o['magenta'] * rosa * m
    fr = np.maximum(cv2.cvtColor(yc.astype(np.float32), cv2.COLOR_YCrCb2RGB), 0) ** 2.2
    s = fr * m[..., None] + bg * (1 - m[..., None])
    if o['frente']: s = frente(s.astype(np.float32), k, o['pasta'], o['frente'])
    if o['foco']:                                   # luminaria: [x, y, rx, ry, quanto_fica_fora, r, g, b]
        x, y, rx, ry, fora, *c = o['foco']; yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32) / k; d = np.hypot((xx - x) / rx, (yy - y) / ry)
        w = cv2.resize(np.exp(-d ** 2 * .9).astype(np.float32), (W, H))[..., None]; s = s * (fora + (1 - fora) * w) * (1 + (np.float32(c) - 1) * w)
    if o['poeira']: o['_fs'] = fs; s = poeira(s.astype(np.float32), m, k, o)
    # 6. brilho de lente (bem leve) + curva de filme + moldura de luz
    hi = np.maximum(s - .62, 0); s = s + bl(hi, 14 * k) * .35
    x = np.clip(s, 0, None).astype(np.float32) ** (1 / 2.2); x = np.where(x > .72, .72 + .28 * (1 - np.exp(-(x - .72) / .28)), x)
    x = x + .055 * np.sin((np.clip(x, 0, 1) - .5) * 2 * np.pi) * o['contraste']; x = np.maximum(x - .022, 0) / .978
    x *= np.float32([1 + .02 * o['calor'], 1, 1 - .02 * o['calor']])
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32); d = np.hypot((xx - W / 2) / (W * .62), (yy - H * .48) / (H * .68))
    x *= (1 - .16 * cv2.resize(rampa(d, .65, 1.35).astype(np.float32), (W, H)))[..., None]
    x += (x - B(x, .9 * k)) * ((0 if o['leve'] else .45) * m)[..., None]
    cor = x
    if o['pb']:                                     # preto e branco de filme: pele clara, sombra cheia, grao fino
        x = preto_branco(np.clip(x, 0, 1).astype(np.float32), m, k, **(o['pb'] if isinstance(o['pb'], dict) else {}))
        if o['seletiva']:                           # so o buque em cor: [x, y, rx, ry] onde o vermelho/verde/amarelo fica
            a, b, c, d = o['seletiva']; yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32) / k; w = 1 - rampa(np.hypot((xx - a) / c, (yy - b) / d), .88, 1.08); w = cv2.resize(w.astype(np.float32), (W, H))
            q = cv2.cvtColor(np.clip(cor, 0, 1).astype(np.float32), cv2.COLOR_RGB2YCrCb); flor = np.maximum.reduce([rampa(q[..., 1], .625, .675), rampa(cor[..., 1] - cor[..., 0], 0, .05), rampa(.33 - q[..., 2], 0, .05)])   # pele fica em P&B
            w = w * np.clip(B(cv2.morphologyEx(flor.astype(np.float32), cv2.MORPH_CLOSE, np.ones((7, 7))), 1.2 * k), 0, 1)
            x = x * (1 - w[..., None]) + np.clip(cor, 0, 1) * w[..., None]
    x = np.clip(x, 0, 1)
    if o['corte']: a, b, c, d = [int(v * k) for v in o['corte']]; x = x[b:d, a:c]
    return (x * 255 + .5).astype(np.uint8)


def grava(x, ent, sai, q=95):
    src = Image.open(ent); ex = src.info.get('exif'); icc = src.info.get('icc_profile'); out = Image.fromarray(x); kw = dict(quality=q, subsampling=0)
    if ex:
        e = piexif.load(ex); t = out.copy(); t.thumbnail((160, 160)); b = io.BytesIO(); t.save(b, 'JPEG', quality=85); e['thumbnail'] = b.getvalue()
        e['Exif'][40962], e['Exif'][40963] = out.size; e['0th'][274] = 1; kw['exif'] = piexif.dump(e)
    if icc: kw['icc_profile'] = icc
    out.save(sai + '.tmp', 'JPEG', **kw); os.replace(sai + '.tmp', sai)


if __name__ == '__main__':
    e, mm, sd, j, *so = sys.argv[1:]; A = json.load(open(j)); os.makedirs(sd, exist_ok=True)
    for n in so or A:
        o = A.get(n, {}); f = o.get('foto') or n                    # 'foto': arquivo de origem quando a saida tem outro nome
        im = np.asarray(ImageOps.exif_transpose(Image.open(f'{e}/{f}')).convert('RGB'))
        grava(visual(im, np.asarray(Image.open(f'{mm}/{f[:-4]}.png').convert('L')), **{'pasta': e, **o}), f'{e}/{f}', f'{sd}/{n}'); print(n, flush=True)
