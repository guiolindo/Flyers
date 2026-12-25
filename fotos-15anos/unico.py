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
LUZ = dict(R=(1., .04, .14), G=(.06, 1., .16), B=(.26, .13, 1.), M=(.62, .07, 1.), A=(.08, 1., .40), K=(1., .05, .45))
def subtrai(r, pts):
    """tira a LUZ colorida, nao pinta por cima: cada pixel = s * cor de base + t * luz do laser; sai so a parte t. Labio, sombra e textura ficam os da foto.
    R G B M = luz vermelha, verde, azul, magenta: [x, y, raio, modo, xref, yref]; sem referencia a base e neutra (cabelo branco, flor, tenis). P = ponto ou risco forte: refaz so os pixels coloridos"""
    H, W = r.shape[:2]; f0 = r.copy()
    for x, y, d, modo, *ref in pts:
        cx, cy, R = x * W, y * H, d * W; g = 1.5 * R + 6; x0, x1, y0, y1 = [int(q) for q in (max(0, cx - g), min(W, cx + g), max(0, cy - g), min(H, cy + g))]; c = r[y0:y1, x0:x1]; yy, xx = np.mgrid[y0:y1, x0:x1]; dist = np.hypot(xx - cx, yy - cy) / R
        if modo == 'E':                                                                      # olho vermelho de flash: so a pupila perde o vermelho e escurece; o brilho do olho fica
            l = lab(c); an = (dist > 1.1) & (dist < 1.5); d0 = l[..., 1] - np.median(l[..., 1][an]); mx = max(float(np.percentile(d0[dist < .9], 98)), 6.)      # so o que e bem mais vermelho que a pele em volta
            w = G((r_(d0, .22 * mx, .6 * mx) * (1 - r_(dist, .8, 1.1))).astype(np.float32), max(.8, R / 9)); dentro = w > .4; br = np.percentile(l[..., 0][dentro], [88, 98]) if dentro.sum() > 20 else (90, 95)
            l[..., 1:] *= (1 - .9 * w)[..., None]; l[..., 0] *= 1 - .5 * w * (1 - r_(l[..., 0], br[0], br[1] + 1)); o = cv2.cvtColor(l.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1) * 255
        elif modo == 'P':
            l = lab(c); an = (dist > 1.05) & (dist < 1.45); med = [np.median(l[..., i][an]) for i in range(3)]; q = np.hypot(l[..., 1] - med[1], l[..., 2] - med[2]); m = (((l[..., 1] < -9) | (l[..., 1] > np.where(l[..., 0] < 32, 9, 30))) & (q > 10) & (dist < 1)).astype(np.uint8); k = max(3, int(W / 900)) | 1
            m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3 * k, 3 * k), np.uint8)); ct, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(m, ct, -1, 1, -1); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1,) * 2))
            n = cv2.inpaint(c, m, 4, cv2.INPAINT_TELEA).astype(np.float32);
            if ref: px, py = int(ref[0] * W), int(ref[1] * H); n[:] = np.median(f0[py - 8:py + 8, px - 8:px + 8].reshape(-1, 3), 0)      # tecido liso: preenche com a cor dele, sem puxar o que esta ao lado
            gr = c.astype(np.float32) - G(c.astype(np.float32), 2); sd = float(gr[an].std()); n += G(np.random.default_rng(1).normal(0, 1, c.shape[:2]).astype(np.float32), .8)[..., None] * sd * 1.6; w = G(m.astype(np.float32), max(1, k / 2))[..., None]; w = np.maximum(w, m[..., None].astype(np.float32)); o = c * (1 - w) + n * w
        else:
            p = (c.astype(np.float32) / 255) ** 2.2; L = np.float32(LUZ[modo])
            if ref: px, py, pr = int(ref[0] * W), int(ref[1] * H), max(4, int(.006 * W)); b = np.median((f0[max(0, py - pr):py + pr, max(0, px - pr):px + pr].reshape(-1, 3).astype(np.float32) / 255) ** 2.2, 0)
            else: b = np.float32([1., .97, .93])
            b = b / b.max(); a11, a12, a22 = float(b @ b), float(b @ L), float(L @ L); u, v = p @ b, p @ L; t = np.maximum((a11 * v - a12 * u) / (a11 * a22 - a12 * a12), 0); t = np.minimum(t, np.min(p / np.maximum(L, .2), -1) * 6 + 0 * t); t = G(t.astype(np.float32), max(.6, W / 4500)); lim = .012 * float(p.max()); t = np.maximum(t - lim, 0); bl = G(p.astype(np.float32), max(.8, W / 2500)) + 1e-4
            if modo in 'RK': rr = 2.6 if not ref else 1.08 * b[0] / max(b[1], .05); t = t * r_(bl[..., 0] / bl[..., 1], rr, rr * 1.35)                 # pele normal nao entra na conta do vermelho
            if modo in 'BM': t = t * r_(bl[..., 2] / bl[..., 1], .85, 1.15)
            if modo in 'GA': t = t * r_(bl[..., 1] / (.5 * (bl[..., 0] + bl[..., 2])), .98, 1.15); t = np.minimum(t, np.maximum(p[..., 1] - .92 * np.minimum(p[..., 0], p[..., 2]), 0))
            mk = 1 - r_(dist, .75, 1.4); q = np.maximum(p - (t * mk)[..., None] * L, p.min(-1, keepdims=True) * .55); q = q + (t * mk * .22)[..., None] * b; o = q.clip(0, 1) ** (1 / 2.2) * 255; o = np.where((mk > 0)[..., None], o, c)
        r[y0:y1, x0:x1] = (o + .5).clip(0, 255).astype(np.uint8)
    return r
def laser(r, pts):
    """x, y em fracao da largura/altura, raio em fracao da largura. 'p' = ponto pequeno (reconstroi); 'c' = mancha de luz na pele (so tira a cor)"""
    H, W = r.shape[:2]
    for x, y, d, modo, *lim in pts:
        cx, cy, R = x * W, y * H, d * W; x0, x1, y0, y1 = [int(q) for q in (max(0, cx - 3 * R), min(W, cx + 3 * R), max(0, cy - 3 * R), min(H, cy + 3 * R))]; c = r[y0:y1, x0:x1].copy()
        yy, xx = np.mgrid[y0:y1, x0:x1]; dist = np.hypot(xx - cx, yy - cy) / R; mk = (1 - r_(dist, .7, 1.25)).astype(np.float32)[..., None]
        if modo == 'p':
            f = max(1, int(R / 6)); q = cv2.resize(c, None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA); mq = cv2.resize((dist < 1.15).astype(np.uint8), q.shape[1::-1], interpolation=cv2.INTER_NEAREST)
            n = cv2.resize(cv2.inpaint(q, mq, 3, cv2.INPAINT_TELEA), c.shape[1::-1], interpolation=cv2.INTER_CUBIC).astype(np.float32) + np.random.default_rng(1).normal(0, 1.6, c.shape[:2])[..., None]
        else:
            l = lab(c); an = (dist > 1.3) & (dist < 2.2) & (l[..., 0] > 35) & (l[..., 1] > 6) & (l[..., 2] > 6); ref = [np.median(l[..., i][an]) for i in (1, 2)] if an.sum() > 50 else (16., 20.)
            if modo in ('t', 'v', 'l', 'q'):                                                                  # copia so a cor de um ponto limpo (lim = x, y) da mesma roupa/pele; luz e textura ficam
                px, py, pr = int(lim[0] * W), int(lim[1] * H), max(4, int(.006 * W)); rf = np.median(lab(r[max(0, py - pr):py + pr, max(0, px - pr):px + pr]).reshape(-1, 3), 0)
                fx = np.clip(l[..., 0] / max(rf[0], 1), .35, 1.15)[..., None]; al = rf[1:] * fx; df = np.hypot(*np.moveaxis(l[..., 1:] - al, -1, 0)); dv = dict(t=r_(df, 3, 9), v=r_(al[..., 0] - l[..., 1], 1.5, 5), l=r_(al[..., 1] - l[..., 2], 3, 9), q=r_(l[..., 2] - al[..., 1], 3, 9))[modo]; ex = G((dv * r_(l[..., 0], 14, 28)).astype(np.float32), max(1, R / 16))[..., None]; l[..., 1:] += (al - l[..., 1:]) * .9 * ex
            elif modo == 'w':                                                                  # parede: cor e brilho iguais aos da parede em volta, textura mantida
                an = (dist > 1.35) & (dist < 2.1); rf = [float(np.median(l[..., i][an])) for i in range(3)]; b0 = G(l[..., 0], max(2, R / 9)); l[..., 0] += np.minimum(rf[0] * 1.04 - b0, 0) * .95; l[..., 1] = rf[1] + (l[..., 1] - G(l[..., 1], max(2, R / 9))) * .2; l[..., 2] = rf[2] + (l[..., 2] - G(l[..., 2], max(2, R / 9))) * .2
            elif modo in 'nb': es = (1 - r_(l[..., 0], 24, 42)) if modo == 'n' else np.ones_like(l[..., 0]); l[..., 1:] *= (1 - .88 * es)[..., None]; l[..., 0] *= 1 - .18 * es                                 # luz colorida em roupa escura
            else: ex = G(r_(np.hypot(l[..., 1] - ref[0], .6 * (l[..., 2] - ref[1])) * ((l[..., 1] > ref[0]) | (modo == 's')), 2, 8).astype(np.float32), R / 14)[..., None]; l[..., 1:] += (np.float32(ref) - l[..., 1:]) * .96 * ex; lo = cv2.medianBlur(l[..., 0].clip(0, 100).astype(np.uint8), max(5, int(R / 2)) | 1 if R < 250 else 125).astype(np.float32); l[..., 0] += np.minimum(lo - l[..., 0], 0) * (.7 if modo == 'c' else 0) * ex[..., 0]        # 's' = so a cor, para rosto
            n = cv2.cvtColor(l, cv2.COLOR_LAB2RGB).clip(0, 1) * 255
        r[y0:y1, x0:x1] = (c * (1 - mk) + n * mk).clip(0, 255).astype(np.uint8)
    return r
def ambiente(o, ev=None, alvo=47., teto=94.):
    """foto de decoracao/lugar sem gente: revelacao limpa direto da original, sem nada da edicao antiga"""
    L = lab(cv2.resize(o, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA))[..., 0]; y = lambda q: ((q + 16) / 116) ** 3
    if ev is None: ev = float(np.clip(min(np.log2(y(alvo) / y(max(float(np.percentile(L, 55)), 4.))) * .7, np.log2(y(teto) / y(float(np.percentile(L, 98)))) + .15), -.3, 1.2))
    x = (o.astype(np.float32) / 255) ** 2.2 * 2 ** ev; j = .6; x = np.where(x > j, j + (1 - j) * (1 - np.exp(-(x - j) / (1 - j))), x).clip(0, 1) ** (1 / 2.2); A = lab(x * 255); k = max(o.shape[:2]) / 1800
    y0 = A[..., 0] / 100; A[..., 0] += (cv2.ximgproc.guidedFilter(y0, y0, max(2, int(1.4 * k)), 1.5e-4) * 100 - A[..., 0]) * .55
    for i in (1, 2): A[..., i] = cv2.ximgproc.guidedFilter(y0, A[..., i], max(2, int(4 * k)), 4e-4) * 1.08
    mu = float(A[..., 0].mean()); A[..., 0] = np.where(A[..., 0] < mu, mu * (np.maximum(A[..., 0], 0) / mu) ** 1.06, A[..., 0])
    h, w = o.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); A[..., 0] *= 1 - .13 * r_(np.hypot((xx / w - .5) * 2, (yy / h - .5) * 2), .7, 1.45)
    return (cv2.cvtColor(A.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1) * 255 + .5).astype(np.uint8), ('amb', round(ev, 2))
def foco(o, m, c, npy, bi=None):
    """quem e o assunto, marcado foto por foto: foco = contorno(s) largos em volta das pessoas certas; mais = o que elas seguram; tira = quem aparece no meio e nao e"""
    h, w = m.shape; pol = lambda ps: G(np.maximum.reduce([cv2.fillPoly(np.zeros((h, w), np.uint8), [np.int32(np.float32(p) * [w, h])], 1) for p in ps]).astype(np.float32), 2)      # um de cada vez: juntos, o cruzamento de dois contornos virava buraco
    if not c.get('auto', 1): return m
    p = cv2.resize(np.load(npy)[..., 1].astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); gu = cv2.resize(o, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    p = r_(cv2.ximgproc.guidedFilter(gu, p, 10, 1e-4), .35, .62)
    if 'foco' in c: m = np.maximum(p, m) * pol(c['foco'])
    else:                                                                                  # pedaco solto de convidado sai; buraco dentro da pessoa (rosto, tronco) entra
        n, l, st, _ = cv2.connectedComponentsWithStats((m > .5).astype(np.uint8)); mx = st[1:, 4].max() if n > 1 else 0
        for i in range(1, n):
            if st[i, 4] < c.get('min', .12) * mx: m = m * (1 - cv2.dilate((l == i).astype(np.float32), np.ones((25, 25))))
        k = int(.045 * w) | 1; f = cv2.morphologyEx(cv2.resize((m > .5).astype(np.uint8), None, fx=.25, fy=.25), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, k // 2 | 1),) * 2)); m = np.maximum(m, p * G(cv2.resize(f, (w, h)).astype(np.float32), 4))
    if bi is not None and c.get('bi', 1):                                                                    # contorno fino (recorte.py): cabelo e vaos certos; a escolha de QUEM e o foco continua sendo a de cima
        q = lambda f: np.ones((max(3, int(f * w)) | 1,) * 2, np.uint8); mb = (m > .5).astype(np.uint8); reg = pol(c['foco']) if 'foco' in c else G(cv2.dilate(mb, q(.02)).astype(np.float32), 3)
        f0 = ((m > .5) & (bi < .4)).astype(np.uint8); el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(5, int(c.get('furo', .05) * w)) | 1,) * 2); ab = cv2.morphologyEx(f0, cv2.MORPH_OPEN, el); _, lb = cv2.connectedComponents(f0); vivos = np.unique(lb[ab > 0]); fal = (np.isin(lb, vivos[vivos > 0]) & (cv2.dilate(ab, el) > 0)).astype(np.uint8); m = np.maximum(bi * reg, G(fal.astype(np.float32), 1) * m)
    if 'gente' in c: m = np.maximum(m, p * pol(c['gente']))                                  # pessoa que faltou: so a pessoa, nunca a parede em volta
    if 'mais' in c: m = np.maximum(m, pol(c['mais']))
    if 'tira' in c: m = m * (1 - pol(c['tira']))
    if 'volta' in c: m = np.maximum(m, (bi if bi is not None else p) * pol(c['volta']))                # pessoa do foco que ficou debaixo de um 'tira'
    if c.get('encolhe'): m = cv2.erode(m.astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * c['encolhe'] + 1,) * 2))      # parede clara atras: recua o contorno para nao sobrar linha clara
    return m.astype(np.float32)
def balanco(o, m, branco=None, temp=0., tint=0., pm=None):
    """balanco de branco de cada foto. branco = [x, y, forca] num ponto que e branco de verdade; sem ponto, a referencia e a pele do rosto (roupa clara colorida enganava a conta e manchava)"""
    q = lab(cv2.resize(o, m.shape[::-1], interpolation=cv2.INTER_AREA)); h, w = m.shape
    if branco: x, y, f = branco; R = max(3, int(.01 * w)); a = q[max(0, int(y * h) - R):int(y * h) + R, max(0, int(x * w) - R):int(x * w) + R].reshape(-1, 3); d = np.median(a, 0)[1:] * f
    else:
        d = np.zeros(2); z = (pm[..., 1] > .6) & (m > .5) & (q[..., 0] > 32) & (q[..., 0] < 82) if pm is not None else np.zeros((h, w), bool)
        if z.sum() > 2.5e-4 * z.size:
            a_, b_ = np.median(q[z], 0)[1:]; hu = np.degrees(np.arctan2(b_, a_)); al = np.clip(hu, 44, 66); c_ = np.hypot(a_, b_)
            if c_ > 6 and -10 < hu < 110: d = np.clip([a_ - c_ * np.cos(np.radians(al)), b_ - c_ * np.sin(np.radians(al))], -3, 3)
    d = np.float32([d[0] - tint, d[1] - temp])
    if np.abs(d).max() < .4: return o, (0., 0.)
    A = lab(o); A[..., 1:] -= d * r_(A[..., 0], 3, 45)[..., None]; return (cv2.cvtColor(A, cv2.COLOR_LAB2RGB).clip(0, 1) * 255 + .5).astype(np.uint8), (round(float(-d[0]), 1), round(float(-d[1]), 1))
def nevoa(o, m, forca=None):
    """fumaca da pista: tira o veu por igual na foto (canal escuro), sem recorte. A forca sai de quanto o preto das pessoas esta lavado"""
    h, w = m.shape; p = cv2.resize(o, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; Q = lab(p * 255); pr = 0.
    for gy in range(6):                                                                    # procura o veu onde ha cabelo ou roupa escura: ali o preto teria de ser preto
        for gx in range(6):
            c = (slice(gy * h // 6, (gy + 1) * h // 6), slice(gx * w // 6, (gx + 1) * w // 6)); z = m[c] > .8; q = Q[c][z]
            if z.sum() > .012 * h * w / 4 and np.median(q[:, 0]) < 34 and np.median(np.hypot(q[:, 1], q[:, 2])) < 11: pr = max(pr, float(np.percentile(q[:, 0], 8)))
    if forca is None: forca = float(np.clip((pr - 11) / 30, 0, .28))      # mais que isso endurece a pele e marca o tecido; caso extremo vai a mao
    if forca < .05: return o, 0., pr
    k = np.ones((max(9, int(.022 * w)) | 1,) * 2, np.uint8); veu = np.dstack([cv2.erode(G(p[..., i], 2), k) for i in range(3)]); veu = np.minimum(veu, veu.min(2, keepdims=True) * 1.35)      # fumaca e quase cinza: cor forte nao e fumaca
    veu = np.dstack([cv2.ximgproc.guidedFilter(p, veu[..., i], int(.05 * w), 1e-3) for i in range(3)]).clip(0, .6)
    V = cv2.resize((veu * forca).astype(np.float32), o.shape[1::-1], interpolation=cv2.INTER_LINEAR); x = (o.astype(np.float32) / 255 - V) / (1 - V.max(2, keepdims=True) * .9); return (x.clip(0, 1) * 255 + .5).astype(np.uint8), round(forca, 2), pr
def passe(o, v, m, pm, luz=.55, ev=None, alvo=57., vestido=1., parede=1., fundo=.34, veu=None, branco=None, temp=0., tint=0., curva=None, cor=1., frente=None, rosto=62., dela=True):
    o, fz, prt = nevoa(o, m, veu); fundo = fundo * (1 - .5 * fz)
    o, wb = balanco(o, m, branco, temp, tint, pm); claro0 = lab(o)[..., 0]; o, ev = expoe(o, pm, m, alvo, ev)
    H, W = o.shape[:2]; k = max(H, W) / 1800; q = 1 / max(1, k); w, h = int(W * q), int(H * q); pq = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); up = lambda a: cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    A = lab(o); aceso = r_(claro0, 93, 98.5); a, b = lab(pq(o)), lab(pq(v)); guia = pq(o).astype(np.float32) / 255
    D = np.dstack([G(b[..., i], 5) - G(a[..., i], 5) for i in range(3)]).astype(np.float32); D = np.dstack([cv2.ximgproc.guidedFilter(guia, D[..., i], 14, 2e-3) for i in range(3)])     # so a direcao da luz/cor, presa nas bordas da original
    hu = np.degrees(np.arctan2(b[..., 2], b[..., 1])); cr = np.hypot(b[..., 1], b[..., 2]); pele = G(np.clip(np.maximum(pm[..., 0], pm[..., 1]), 0, 1), 2); ves = G((r_(cr, 18, 30) * (1 - r_(np.abs(hu + 8), 24, 36)) * m * (1 - pele)).astype(np.float32), 3)
    # ruido de ISO: cor limpa, luz so de leve
    y = A[..., 0] / 100; g1 = cv2.ximgproc.guidedFilter(y, y, max(2, int(1.4 * k)), 1.5e-4) * 100; A[..., 0] += (g1 - A[..., 0]) * .55
    for i in (1, 2): A[..., i] = cv2.ximgproc.guidedFilter(y, A[..., i], max(2, int(4 * k)), 4e-4)
    dl = luz * D[..., 0]; pes = np.clip(np.maximum(m, pele), 0, 1).astype(np.float32); w0 = (1 - G(pes, 3)) ** 2 + 1e-3; largo = G((dl * w0).astype(np.float32), 110) / np.maximum(G(w0, 110), 1e-3); mb = (m > .5).astype(np.float32); k0 = np.clip((m - .15) / .8, 0, 1).astype(np.float32); yy_, xx_ = np.mgrid[0:h, 0:w].astype(np.float32); sm = max(float(mb.sum()), 1.); cx, cy = float((xx_ * mb).sum() / sm), float((yy_ * mb).sum() / sm); rx, ry = [max(.22 * w, 2.4 * float(np.sqrt((((c_ - c0_) ** 2) * mb).sum() / sm))) for c_, c0_ in ((xx_, cx), (yy_, cy))]; oval = np.exp(-.5 * (((xx_ - cx) / rx) ** 2 + ((yy_ - cy) / ry) ** 2)).astype(np.float32); ref = G((a[..., 0] * w0).astype(np.float32), 110) / np.maximum(G(w0, 110), 1e-3); pr = np.clip(a[..., 0] / np.maximum(ref, 1), 0, 1); largo = np.where(largo < 0, largo * pr * (1 - .75 * G(np.maximum(pele, 0).astype(np.float32), 6)), largo); dl = dl * k0 + largo * (1 - k0)   # fora da pessoa principal: campo largo, sem contorno
    dl = np.where(dl < 0, dl * parede * (1 + .45 * (1 - .5 * oval)), dl * .6); dl = np.where(dl < 0, dl * r_(a[..., 0], 2, 26), dl); ho = np.degrees(np.arctan2(a[..., 2], a[..., 1])); co = np.hypot(a[..., 1], a[..., 2]); rosa = G((r_(co, 7, 14) * (1 - r_(np.abs(ho + 5), 26, 40)) * (1 - .8 * r_(co, 26, 44)) * m * (1 - pele)).astype(np.float32), 1.5); sc = np.zeros_like(pele); dc = D[..., 1:] * sc[..., None]; ha = np.degrees(np.arctan2(a[..., 2], a[..., 1])); am = r_(ha, 72, 86) * (1 - r_(ha, 108, 122)) * (1 - pele) * (1 - .8 * G(m.astype(np.float32), 6)); dc = dc - a[..., 1:] * (.28 * G(am.astype(np.float32), 5))[..., None]
    if dela: dc = dc + a[..., 1:] * (.24 * vestido * rosa)[..., None]
    longe = ((1 - k0) * (1 - .35 * oval)).astype(np.float32)   # o que esta atras recua por igual ate a borda da pessoa; so uma oval bem larga, que nao segue o corpo, alivia o centro
    kF = k0 if k <= 1.01 else np.clip(cv2.ximgproc.guidedFilter(o.astype(np.float32) / 255, up(k0), max(3, int(3 * k)), 1e-5), 0, 1); lF = kF * 0 + (1 - kF) * (1 - .35 * up(oval))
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
    if curva is None: fa = np.percentile(L, 98) - np.percentile(L, 3); curva = float(np.clip((78 - fa) / 160, 0, .14))                                  # foto sem forca ganha curva; foto ja contrastada, nada
    if curva: t = A[..., 0] / 100; A[..., 0] = 100 * (t + curva * (t * t * (3 - 2 * t) - t) * r_(t, .02, .2))
    if cor != 1.: A[..., 1:] *= cor
    pf = (pm[..., 1] > .5) & (m > .5); lf = float(np.median(cv2.resize(A[..., 0].astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)[pf])) if pf.sum() > 1.2e-4 * pf.size else None
    if frente is None: yy = lambda q: ((q + 16) / 116) ** 3; frente = float(np.clip(np.log2(yy(rosto) / yy(lf)) * .85, 0, .7)) if lf else .25      # luz propria da frente, ate o rosto ficar claro
    if frente:
        wf = kF * frente; Y = A[..., 0]; li = np.where(Y > 8, ((Y + 16) / 116) ** 3, Y / 903.3) * 2 ** (wf * r_(Y, 1, 14) * (1 - .8 * r_(Y, 52, 80))); j = .55; li = np.where(li > j, j + (1 - j) * (1 - np.exp(-(li - j) / (1 - j))), li); N = np.where(li > .008856, 116 * np.cbrt(li) - 16, 903.3 * li); A[..., 0] = np.where(wf > 0, np.maximum(N, Y) * r_(Y, 0, 1) + Y * (1 - r_(Y, 0, 1)), Y); A[..., 1:] *= (np.clip(A[..., 0] / np.maximum(Y, 4), 1, 1.35) ** .7)[..., None]
    cr = np.hypot(A[..., 1], A[..., 2]); cs = np.where(cr > 23, 23 + (cr - 23) * .5, cr); A[..., 1:] *= (1 - up(pele) * (1 - cs / np.maximum(cr, 1)))[..., None]                       # pele de verdade: nem laranja, nem neon
    fundo = max(.12, fundo - .14 * frente); fw = fundo * lF * (1 - r_(A[..., 0], 84, 96)); Y = A[..., 0]; Y = Y + (G(Y, 9 * k) - Y) * .45 * fw; A[..., 0] = Y * (1 - fw * (.35 + .65 * r_(Y, 4, 34))); A[..., 1:] *= (1 - .75 * fw)[..., None]; A[..., 1] += 1.1 * fw * r_(A[..., 0], 6, 30)
    la = aceso * (1 - kF); A[..., 0] += (claro0 * .985 - A[..., 0]) * la; A[..., 1:] *= (1 - .5 * la)[..., None]                       # neon e lampada: brancos como na camera
    pt = 1 - lF; cr = np.hypot(A[..., 1], A[..., 2]); A[..., 1:] *= (1 + .10 * pt * (1 - r_(cr, 26, 55)))[..., None]; A[..., 2] += 1.8 * r_(A[..., 0], 30, 75) * (.4 + .6 * pt); A[..., 0] += 2.2 * pt * r_(A[..., 0], 18, 45) * (1 - r_(A[..., 0], 62, 85))
    return (cv2.cvtColor(A.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1) * 255 + .5).astype(np.uint8), (round(float(x), 2), round(float(c), 2), round(float(p), 3), round(f, 2), round(fc, 2), ev, 'wb', *wb, 'curva', round(curva, 2), 'veu', fz, round(prt), 'frente', round(frente, 2), 'rosto', lf and round(lf))
if __name__ == '__main__':
    e, va, mm, pp, sd, lado, *so = sys.argv[1:]; os.makedirs(sd, exist_ok=True); lado = int(lado)
    import json; AJ = json.load(open('unico.json')) if os.path.exists('unico.json') else {}
    AMB = set(open('clima-fora.txt').read().split())
    BI = os.environ.get('BI', '/tmp/claude-0/s/400216165702/scratchpad/bi')
    for n in so:
        o, v = abre(f'{e}/{n}'), abre(f'{va}/{n}'); h, w = v.shape[:2]; OH, OW = o.shape[:2]; x, y = corte(n, o, v); m = cv2.resize(np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L')), o.shape[1::-1])[y:y + h, x:x + w]; pm = cv2.resize(cv2.imread(f'{pp}/{n[:-4]}.png'), (w, h)); o = o[y:y + h, x:x + w]
        if lado: t = lado / max(h, w); q = (int(w * t), int(h * t)); o, v = [cv2.resize(i, q, interpolation=cv2.INTER_AREA) for i in (o, v)]
        cfg = AJ.get(n[:-4], {}); aj = dict(cfg.get('ajuste', {}))
        if not (n.startswith('DSCN') or 6985 <= int(n[4:8]) <= 7199): aj.setdefault('veu', 0.); aj.setdefault('fundo', .20)      # fumaca so existiu na pista
        if n in AMB: r, inf = ambiente(o, **aj)
        else: H, W = o.shape[:2]; k = max(1, max(H, W) / 1800); q_ = 1 / k; z = (int(W * q_), int(H * q_)); fb = f'{BI}/{n[:-4]}.png'; bi = cv2.resize(cv2.resize(cv2.imread(fb, 0), (OW, OH))[y:y + h, x:x + w], z, interpolation=cv2.INTER_AREA).astype(np.float32) / 255 if os.path.exists(fb) else None; mf = foco(o, cv2.resize(m, z).astype(np.float32) / 255, cfg, f'{os.path.dirname(pp)}/cena/{n[:-4]}.npy', bi); os.makedirs(f'{sd}/m', exist_ok=True); cv2.imwrite(f'{sd}/m/{n[:-4]}.png', (cv2.resize(mf, None, fx=.3, fy=.3) * 255).astype(np.uint8)); r, inf = passe(o, v, mf, cv2.resize(pm, z).astype(np.float32) / 255, **aj)
        r = subtrai(r, [q for q in cfg.get('laser', []) if q[3] in 'RGBMAPEK']); r = laser(r, [q for q in cfg.get('laser', []) if q[3] not in 'RGBMAPEK'])
        for q in (95, 93, 91, 89):
            grava(r, f'{e}/{n}', f'{sd}/{n}', q)
            if os.path.getsize(f'{sd}/{n}') < 7.25e6: break
        print(n, *inf, flush=True)
