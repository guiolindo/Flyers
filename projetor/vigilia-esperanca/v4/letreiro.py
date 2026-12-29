"""Letreiro desenhado "Vigilia da ESPERANCA": letras moldadas num encaixe (a linha de cima mora no vale da de baixo), o acento do I e a chama,
e a cedilha do C se estica e sublinha a palavra.   uso: letreiro.py -> letras.png, letras_luz.png, m.json"""
import numpy as np, cv2, json
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
W, H, SS = 1920, 1080, 2; f32 = np.float32; F = TTFont('Anton-Regular.ttf'); GS, CM = F.getGlyphSet(), F.getBestCmap()
def glifo(ch):
    """contornos do caractere em polilinha, normalizados: x 0..1, y 0 (base) .. 1 (topo da maiuscula)"""
    p = DecomposingRecordingPen(GS); GS[CM[ord(ch)]].draw(p); R, c = [], []
    for op, a in p.value:
        if op == 'moveTo': c = [a[0]]
        elif op == 'lineTo': q = np.linspace(c[-1], a[0], 14)[1:]; c += [tuple(v) for v in q]
        elif op == 'qCurveTo':
            pts = list(a); on = c[-1]
            for i, k in enumerate(pts[:-1]):
                e = pts[-1] if i == len(pts) - 2 else ((k[0] + pts[i + 1][0]) / 2, (k[1] + pts[i + 1][1]) / 2); t = np.linspace(0, 1, 13)[1:, None]; c += [tuple(v) for v in (1 - t) ** 2 * np.array(on) + 2 * t * (1 - t) * np.array(k) + t * t * np.array(e)]; on = e
        elif op == 'curveTo': t = np.linspace(0, 1, 16)[1:, None]; P = [np.array(c[-1])] + [np.array(k) for k in a]; c += [tuple(v) for v in (1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t * t * (1 - t) * P[2] + t ** 3 * P[3]]
        elif op == 'closePath': q = np.linspace(c[-1], c[0], 14)[1:]; R.append(np.array(c + [tuple(v) for v in q], float))
    Z = np.concatenate(R); x0, x1 = Z[:, 0].min(), Z[:, 0].max(); cap = CAP; return [np.c_[(r[:, 0] - x0) / (x1 - x0), r[:, 1] / cap] for r in R], (x1 - x0) / cap
g = DecomposingRecordingPen(GS); GS[CM[ord('H')]].draw(g); CAP = max(v[1] for o, a in g.value for v in a)
def enche(R):
    m = np.zeros((H * SS, W * SS), np.uint8); cv2.fillPoly(m, [np.int32(np.round(r * SS * 16)) for r in R], 255, cv2.LINE_AA, 4); return m
S = lambda x: x * x * (3 - 2 * x)
# ---- envelopes
X0, X1, BASE = 232, 1688, 774
def u(x): return (x - 960) / ((X1 - X0) / 2)
def topo(x): return 522 - 128 * np.abs(u(x)) ** 2.1                                       # vale: pontas altas, meio baixo
def base(x): return BASE + 0 * x
def linha(txt, x0, x1, ft, fb, gap, peso):
    """distribui as letras: largura propria x peso(altura local); devolve [(ch, x, w, contornos)]"""
    G_ = {c: glifo(c) for c in set(txt) if c != ' '}; xs, ws = x0, None
    for _ in range(12):                                                                    # largura depende da altura no lugar: itera
        pos, x, lar = [], x0, []
        for i, c in enumerate(txt):
            w = (ws[i] if ws else 100); lar.append(w); pos.append(x); x += w + (0 if c == ' ' else gap)
        nat = [(.30 * (fb(960) - ft(960)) if c == ' ' else G_[c][1] * (fb(p + w / 2) - ft(p + w / 2)) ** peso * 260 ** (1 - peso)) for c, p, w in zip(txt, pos, lar)]; util = x1 - x0 - gap * (len([c for c in txt if c != ' ']) - 1); k = util / sum(nat); ws = [n * k for n in nat]
    out, x = [], x0
    for c, w in zip(txt, ws):
        if c != ' ':
            R = []
            for r in G_[c][0]:
                X = x + r[:, 0] * w; t, b = ft(X), fb(X); R.append(np.c_[X, b + (t - b) * r[:, 1]])
            out.append((c, x, w, R)); x += w + gap
        else: x += w
    return out
E_ = linha('ESPERANCA', X0, X1, topo, base, 7, .62)
v0, v1 = 452, 1468
vb = lambda x: topo(x) - 28
vt = lambda x: 296 + 26 * (np.abs((x - 960) / 452)) ** 2 * 0 - 8 * (1 - ((x - 960) / 452) ** 2)
V_ = linha('VIGILIA DA', v0, v1, vt, vb, 12, .55)
L = np.zeros((H * SS, W * SS), np.uint8); corte = lambda m, r: cv2.dilate(m, cv2.getStructuringElement(2, (2 * r + 1,) * 2))
for c, x, w, R in E_: m = enche(R); L = np.maximum(np.minimum(L, 255 - corte(m, 5)), m)
CI = V_[3]; VM = np.zeros_like(L)
for i, (c, x, w, R) in enumerate(V_):
    if i != 3: VM = np.maximum(VM, enche(R))
cx, cw = CI[1] + CI[2] / 2, CI[2]; tv = float(vt(cx)); xs = np.linspace(cx - cw / 2, cx + cw / 2, 40); conc = tv + 2 + 6 * (1 - ((xs - cx) / (cw / 2)) ** 2)   # topo concavo da vela
VELA = enche([np.r_[np.c_[xs, conc], np.c_[xs[::-1], vb(xs[::-1])]]]); VM = np.maximum(VM, VELA)
# ---- a cedilha do C se estica e vira o traco que sublinha a palavra (um gesto so, no mesmo ouro)
C = E_[7]; ax = C[1] + C[2] * .50; ct = np.array([[ax - 2, BASE - 14], [ax - 2, BASE + 12], [ax + 26, BASE + 25], [ax + 46, BASE + 47], [ax + 22, BASE + 70], [ax - 60, BASE + 71], [ax - 260, BASE + 58], [ax - 560, BASE + 46], [ax - 880, BASE + 47], [X0 + 4, BASE + 62]], float); Q = []
for i in range(len(ct) - 1):
    a, b, c, d = ct[max(0, i - 1)], ct[i], ct[i + 1], ct[min(len(ct) - 1, i + 2)]; ta, tb, tc, td = 0, *np.cumsum([max(np.hypot(*(q - p)), 1e-3) ** .5 for p, q in ((a, b), (b, c), (c, d))])      # Catmull-Rom centripeta: sem laco
    if i == 0: a = b - (c - b)
    if i == len(ct) - 2: d = c + (c - b)
    ta, tb, tc, td = 0, *np.cumsum([np.hypot(*(q - p)) ** .5 for p, q in ((a, b), (b, c), (c, d))]); s = np.linspace(tb, tc, 60, endpoint=False)[:, None]
    A1, A2, A3 = (tb - s) / tb * a + s / tb * b, (tc - s) / (tc - tb) * b + (s - tb) / (tc - tb) * c, (td - s) / (td - tc) * c + (s - tc) / (td - tc) * d; B1, B2 = (tc - s) / tc * A1 + s / tc * A2, (td - s) / (td - tb) * A2 + (s - tb) / (td - tb) * A3; Q.append((tc - s) / (tc - tb) * B1 + (s - tb) / (tc - tb) * B2)
Q = np.concatenate(Q); ds = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; s = np.arange(0, ds[-1], .4); Q = np.c_[np.interp(s, ds, Q[:, 0]), np.interp(s, ds, Q[:, 1])]; ds = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; g_ = np.interp(ds, [0, 26, 60, 95, 150, 420, ds[-1]], [15, 13, 14, 16, 12.5, 8, .9])
CE = np.zeros_like(L)
for p, r in zip(Q, g_): cv2.circle(CE, tuple(int(v * SS * 16) for v in p), int(r * SS * 16), 255, -1, cv2.LINE_AA, 4)
Lc = np.maximum(L, CE); A = CO = np.zeros_like(L)
peq = lambda m: cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(f32) / 255
mE, mV, mA, mC, mI = peq(Lc), peq(VM), peq(A), peq(CO), peq(VELA); T = np.clip(np.maximum.reduce([mE, mV, mA, mC]), 0, 1)
# ---- cor: ouro com luz vinda da chama; quina clara do lado da luz, quina escura do lado oposto, filete gravado por dentro
GRA = cv2.GaussianBlur(np.random.default_rng(4).normal(0, 1, (H, W)).astype(f32), (0, 0), sigmaX=16, sigmaY=.7); GRA = GRA / GRA.std() * .035 + cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (H, W)).astype(f32), (0, 0), .8) * .03
yy, xx = np.mgrid[0:H, 0:W].astype(f32); fx, fy = cx, tv - 80
def dist(m): return cv2.distanceTransform((cv2.resize(m, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC) > .5).astype(np.uint8), 2, 5)[::2, ::2] / 2
def relevo(m, b): d = dist(m); h = np.clip(d / b, 0, 1); h = cv2.GaussianBlur(np.sqrt(1 - (1 - h) ** 2).astype(f32), (0, 0), .9); return d, -cv2.Sobel(h, 5, 1, 0) / 8 * b, -cv2.Sobel(h, 5, 0, 1) / 8 * b
lx, ly = fx - xx, fy - yy; ln = np.hypot(lx, ly) + 1; prox = np.exp(-(ln / 760) ** 1.3)
def pinta(m, perto, longe, b, k, al=640.):
    """so luz: a cor vai do claro (perto da chama) ao ambar fundo (longe); a quina virada para a chama ganha um fio aceso, a de tras escurece"""
    d, nx, ny = relevo(m, b); q = (nx * lx + ny * ly) / ln; f = np.exp(-(ln / (al * (.86 + .14 * k))) ** 1.55)[..., None]; c = f32(perto) * f + f32(longe) * (1 - f)
    return c * (1 + np.clip(q, 0, 1) * (.35 + 1.5 * prox * k))[..., None] * (1 - .42 * np.clip(-q, 0, 1))[..., None]
def tudo(k):
    o = np.zeros((H, W, 3), f32); cE = pinta(mE, [1.12, .70, .16], [.66, .190, .010], 3.2, k, 600.); cV = pinta(mV, [1.05, .98, .84], [.93, .74, .48], 3, k); cA = pinta(mA, [1., .95, .8], [.96, .80, .55], 3, k, 900.); cC = pinta(mC, [1., .9, .7], [.96, .80, .55], 2, k, 900.)
    w = np.exp(-np.clip(yy - tv, 0, None) / 46); cV = np.where((mI > .01)[..., None], cV * (1 - .75 * w[..., None]) + (w * .75)[..., None] * f32([1.25, .55, .13]), cV)                                      # cera acesa por dentro
    for m, c in ((mE, cE), (mC, cC), (mA, cA), (mV, cV)): o = o * (1 - m[..., None]) + c * m[..., None]
    return np.clip(o, 0, 1) ** (1 / 2.2)
def salva(n, k): o = tudo(k); o = np.where(T[..., None] > .004, o / np.maximum(T[..., None], .004) ** (1 / 2.2), 0); cv2.imwrite(n, np.dstack([(np.clip(o, 0, 1)[..., ::-1] * 255), T * 255]).round().astype(np.uint8))
if __name__ == '__main__': salva('letras.png', .75); salva('letras_luz.png', 1.6); json.dump(dict(cx=cx, tV=tv, bV=float(vb(cx)), bE=BASE), open('m.json', 'w')); print(cx, tv)
