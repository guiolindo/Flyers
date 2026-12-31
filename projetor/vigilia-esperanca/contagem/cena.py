"""Cena da versao ESTRELA DA MANHA (periodica em T=24 s): ceu azul com estrelas, amanhecer subindo atras do povo de maos levantadas, nevoa, raios,
clarao e a estrela no lugar do acento do I. Letreiro: letras.png (gerado por ../v5/letreiro.py sem-vela)."""
import os, json, numpy as np, cv2
D = os.path.dirname(os.path.abspath(__file__)); AC = D + '/../../../assets/packs/'; W, H, T = 1920, 1080, 24.; w_, h_ = W // 2, H // 2; f32 = np.float32; TAU = 2 * np.pi
M = json.load(open(D + '/m.json')); CX, CY = M['cx'], M['tV'] - 98
le = lambda p, g=0: cv2.imdecode(np.fromfile(AC + p, np.uint8), g)
S = lambda t, a, b: float(np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1)))
yy, xx = np.mgrid[0:h_, 0:w_].astype(f32); X2, Y2 = xx * 2, yy * 2; DC = np.hypot(X2 - CX, (Y2 - CY)); s_ = lambda t, n, a=0.: np.sin(TAU * n * t / T + a)
# igreja: silhuetas com maos levantadas, em duotom quente, so na parte de baixo e nas laterais
ig = le('Acervo pessoal/Pessoas em igrejas/igreja-louvando-a-deus-_1_.jpg').astype(f32) / 255; ig = ig[int(ig.shape[0] * .10):int(ig.shape[0] * .86)]; ig = cv2.resize(ig, (w_ + 40, int((w_ + 40) * ig.shape[0] / ig.shape[1])), interpolation=cv2.INTER_AREA); ig = cv2.GaussianBlur(ig, (0, 0), 1.1); ig = np.clip((ig - .12) / .62, 0, 1) ** 2.1
IG = np.zeros((h_, w_ + 40), f32); k = min(h_, ig.shape[0]); IG[h_ - k:] = ig[-k:]
mI = np.clip((Y2 - 520) / 330, 0, 1) ** 1.3 * (.62 + .38 * np.clip(np.abs(X2 - 960) / 900, 0, 1))
# nevoa: duas camadas que atravessam a tela em laco (espelhadas para emendar)
def nev(n): a = le(f'Fumaça, névoa e poeira/Resource Boy - Fog Textures/{n}.jpg').astype(f32) / 255; a = cv2.GaussianBlur(cv2.resize(a, (w_, int(h_ * 1.1))), (0, 0), 2)[-h_:]; return np.hstack([a, a[:, ::-1]])
N1, N2 = nev('03'), nev('04')
# clarao fotografico (acervo), centrado na chama
fl = le('Acervo pessoal/Background/authentic-anamorphic-lens-flare-with-ring-ghost-effect.jpg', 1)[..., ::-1].astype(f32) / 255; fl = np.clip(fl - .055, 0, 1) ** 1.7; hf, wf = fl.shape[:2]; g_ = np.max(fl, 2); fy, fx = np.unravel_index(np.argmax(cv2.GaussianBlur(g_, (0, 0), 14)), g_.shape); fl *= (np.clip(np.minimum(np.arange(wf), np.arange(wf)[::-1]) / 260, 0, 1)[None, :, None] * np.clip(np.minimum(np.arange(hf), np.arange(hf)[::-1]) / 200, 0, 1)[:, None, None])
def clarao(e, rot): A = cv2.getRotationMatrix2D((float(fx), float(fy)), rot, e); A[:, 2] += [CX / 2 - fx, CY / 2 - fy]; return cv2.warpAffine(fl, A, (w_, h_), flags=cv2.INTER_LINEAR)
risco = np.exp(-(np.abs(Y2 - CY) / 3.2) ** 1.1) * np.exp(-(np.abs(X2 - CX) / 620) ** 1.5)
# velas fora de foco: um povo com vela na mao; maiores e mais apagadas perto da camera, longe do centro para nao brigar com a leitura
r = np.random.default_rng(21); VEL = []
for _ in range(3000):
    y = 862 + 172 * r.random() ** .85; x = r.uniform(70, 1850); lado = abs(x - 960) / 960; p = (y - 862) / 172; alt = 5.5 + 15 * p ** 1.6 * r.uniform(.75, 1.25)      # mais perto da camera: maior e mais desfocada
    if (abs(x - 960) < 125 and y > 850) or (1400 < x < 1560 and y < 935) or (320 < x < 600 and y < 900): continue
    if all(np.hypot((x - v[0]) * .8, y - v[1]) > 15 + (alt + v[2]) * 1.55 for v in VEL): VEL.append((x, y, alt, r.uniform(.5, 1) * (1 - .35 * p), r.integers(3, 9), r.integers(11, 27), r.uniform(0, 9)))
    if len(VEL) >= 86: break
def chaminha(a):
    """chama de vela fora de foco: gota alta, miolo quente, halo ambar"""
    a = a / 2; k = int(a * 5 + 4); y, x = np.mgrid[-k:k + 1, -k:k + 1].astype(f32); lg = a * .52 * (1 - .42 * np.clip(-y / (a * 2.2), -.5, 1)); g = np.exp(-(x / lg) ** 2 - (np.abs(y) / (a * 1.15)) ** 2.4); m = np.exp(-(x / (lg * .55)) ** 2 - ((y - a * .22) / (a * .62)) ** 2); h = np.exp(-(np.hypot(x, y) / (a * 1.9)) ** 1.5)
    return g[..., None] * f32([1, .50, .10]) * .95 + m[..., None] * f32([.8, .72, .42]) + h[..., None] * f32([1, .36, .05]) * .17, k
def disco(ra): k = int(ra / 2 + 3); y, x = np.mgrid[-k:k + 1, -k:k + 1]; q = np.hypot(x, y); a = np.clip((ra / 2 - q) / max(ra * .16, .7) + .5, 0, 1); return a.astype(f32)[..., None], k
DIS = [chaminha(v[2]) for v in VEL]; AMB = f32([1, .43, .085])
# fagulhas: sobem devagar, em tres profundidades
FA = [(r.uniform(0, W), r.uniform(0, 1), r.integers(1, 3), r.uniform(-90, 90), 1.1 + 3.4 * r.random() ** 3, r.uniform(.35, 1), r.uniform(0, 9), r.integers(5, 17)) for _ in range(120)]
def grao(ra): s = max(ra * .42, .62); y, x = np.mgrid[-7:8, -7:8].astype(f32); return np.exp(-(x * x + y * y) / (2 * s * s))[..., None] + .10 * np.exp(-(x * x + y * y) / 14)[..., None], 7
GR = [grao(f[4]) for f in FA]
def spr(lista):
    b = np.zeros((h_ + 80, w_ + 80, 3), f32)
    for x, y, sp, k, c in lista:
        i, j = int(round(y / 2)) + 40, int(round(x / 2)) + 40
        if k <= i < h_ + 80 - k and k <= j < w_ + 80 - k: b[i - k:i + k + 1, j - k:j + k + 1] += sp * c
    return b[40:-40, 40:-40]
def raios(t):
    a = np.arctan2(Y2 - CY, X2 - CX); q = (.5 + .5 * np.sin(11 * a + TAU * t / T)) * (.5 + .5 * np.sin(17 * a - TAU * 2 * t / T + 1.3)) + .6 * (.5 + .5 * np.sin(7 * a - TAU * t / T + 4)) * (.5 + .5 * np.sin(23 * a + TAU * t / T)); return q ** 1.6 * np.exp(-DC / 520) * np.clip((DC - 40) / 160, 0, 1)
def mistura(m, k): return 1 - (1 - m) * k            # k = 0: sem mascara (animacao da abertura); k = 1: mascara inteira (cena final)
_r2 = np.random.default_rng(5); EST = [(_r2.uniform(40, 1880), _r2.uniform(25, 700), _r2.random() ** 3, _r2.integers(3, 15), _r2.uniform(0, 9)) for _ in range(190)]
EST = [e for e in EST if np.hypot(e[0] - CX, e[1] - CY) > 90]; GE = [grao(1.3 + 2.0 * e[2]) for e in EST]
def _nuv(n, esc, k0): a = le(f'Fumaça, névoa e poeira/Resource Boy - Fog Textures/{n}.jpg').astype(f32) / 255; a = cv2.resize(a, (w_, int(h_ * esc))); a = np.vstack([np.zeros((max(0, h_ - a.shape[0]), w_), f32), a])[-h_:]; a = cv2.GaussianBlur(a, (0, 0), sigmaX=5, sigmaY=1.6); a = np.clip((a - k0) / .42, 0, 1.2); return np.hstack([a, a[:, ::-1]])
NUV1, NUV2 = _nuv('04', .72, .05), _nuv('03', .60, .05)
_xr = np.arange(w_) * 2.; _hr = np.random.default_rng(14); RID = 922 - 26 * np.sin(_xr / 610 + .9) - 15 * np.sin(_xr / 233 + 2.) - 6 * np.sin(_xr / 97 + 4) - cv2.GaussianBlur(_hr.normal(0, 1, (1, w_)).astype(f32), (0, 0), 7)[0] * 9; RID = RID[None].astype(f32)
MON = (1 - .94 / (1 + np.exp(np.clip(-(Y2 - RID) / 1.6, -50, 50))))[..., None].astype(f32)                    # montes em silhueta
def fundo(t, luz=1., vida=1., k=1.):
    """luz: forca da estrela (clarao, raios); vida: 0 noite, 1 amanhecer; k: mascara da borda"""
    osc = 1 + .035 * s_(t, 5, .4) + .02 * s_(t, 11, 1); o, pt, cr = (np.zeros((h_, w_, 3), f32) for _ in range(3)); dx = 20 + 14 * s_(t, 1); sh = int(t / T * 2 * w_); nu = np.roll(NUV1, -sh, 1)[:, :w_] * .75 + np.roll(NUV2, -(2 * w_ - sh) % (2 * w_), 1)[:, :w_] * .45; sil = np.clip(.26 + nu * 1.15, 0, 1.25)[..., None]       # nuvens do amanhecer (sem pessoas: pedido do Guilherme)
    ceu = np.clip((Y2 - 360) / 560, 0, 1)[..., None]; cr += f32([.010, .026, .085]) * 2.2 * (1 - ceu) * (.34 * min(luz, 1) + .66 * vida)
    if vida > 0:
        y0 = 905 + 190 * (1 - vida); am = np.exp(-((Y2 - y0) / (175 - 60 * (1 - vida))) ** 2)[..., None] * (.35 + .65 * np.exp(-((X2 - 960) / 640) ** 2))[..., None] * (1 + .05 * s_(t, 2)); cr += (am * f32([1, .32, .06]) * 2.6 + am ** 3 * f32([1, .58, .22]) * 1.5) * sil * vida      # a claridade nasce de baixo
        cr += (np.exp(-np.abs(Y2 - RID) / 9.) * np.exp(-((X2 - 960) / 520) ** 2) * (Y2 < RID + 2) * vida ** 1.5 * .55)[..., None] * f32([1, .62, .28])                                        # fio de luz no alto dos montes
    p = int(t / T * 2 * w_) % (2 * w_); n1 = np.roll(N1, -p, 1)[:, :w_]; n2 = np.roll(N2, p, 1)[:, :w_]; pert = np.exp(-(DC / 760) ** 1.5)
    o += ((n1 * .30 + n2 * .24) * (.07 * vida + .52 * pert * luz) * .30)[..., None] * f32([.80, .66, .62]); o += (raios(t) * .062 * luz * osc)[..., None] * f32([1, .72, .46])
    o += clarao(.60 * (1 + .02 * s_(t, 5)), 0.) * .17 * luz * osc * f32([1, .84, .66]); o += (risco * .30 * luz * osc)[..., None] * f32([1, .76, .46])
    cr *= MON; o *= .35 + .65 * MON
    ap = .45 * min(luz, 1) + .55 * vida; pt += spr([(x, y, *GE[n_], f32([.80, .90, 1.05]) * (.30 + 1.1 * b) * ap * (.72 + .28 * s_(t, tw, ph))) for n_, (x, y, b, tw, ph) in enumerate(EST)])
    if vida > 0:
        L = []
        for n_, (x, u, n, dx_, ra, br, ph, tw) in enumerate(FA[:70]): v = (u + n * t / T) % 1; L.append((x + dx_ * v + 16 * np.sin(v * 9 + ph), 1110 - 1140 * v, *GR[n_], f32([1, .60, .22]) * br * .7 * vida * np.sin(np.pi * v) ** .6 * (.75 + .45 * s_(t, tw, ph)) * np.clip(v * 1.2 < .75, 0, 1)))
        pt += spr(L)
    g = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
    return g(o) * (VINH * 4.6 * k + (1 - k)) + g(cr) * mistura(VINH ** .80 * 1.25, k) + g(pt) * mistura(VPT, k)
YF, XF = np.mgrid[0:H, 0:W].astype(f32); DIAG = XF + (YF - 540) * .42
QUI = [(1262, 508, 5.2), (228, 526, 9.6), (1690, 800, 13.2), (603, 490, 17.0), (1240, 274, 20.6)]                    # cintilos: ponto e instante no laco
def cint(b, x, y, f, R=74):
    j0, j1, i0, i1 = int(x - R), int(x + R), int(y - R), int(y + R); u, v = np.abs(XF[i0:i1, j0:j1] - x), np.abs(YF[i0:i1, j0:j1] - y); b[i0:i1, j0:j1] += ((np.exp(-u / 17) * np.exp(-(v / 1.5) ** 1.3) + np.exp(-v / 17) * np.exp(-(u / 1.5) ** 1.3) + 1.1 * np.exp(-(u * u + v * v) / 30) + .12 * np.exp(-(u * u + v * v) / 460)) * f)[..., None] * f32([1, .86, .58])
def frente(t, A, borda):
    """luz que passa nas letras (duas vezes por laco) e cintilos"""
    o = np.zeros((H, W, 3), f32)
    for t0 in (3.4, 15.4):
        u = (t - t0) / 1.9
        if 0 < u < 1: q = np.exp(-((DIAG - (60 + 1850 * u)) / 58) ** 2) * np.sin(np.pi * u) ** .5; o += ((q * (.26 * A + .9 * borda)))[..., None] * f32([1, .86, .56])
    for x, y, t0 in QUI:
        u = (t - t0) / .95
        if 0 < u < 1: cint(o, x, y, np.sin(np.pi * u) ** 2 * 1.5)
    return o
def borda(A): e = cv2.erode(A, np.ones((5, 5), np.uint8)); return cv2.GaussianBlur(np.clip(A - e, 0, 1), (0, 0), .7)
def logo():
    """recorte real da logo da igreja na tela (para o fundo nao passar por cima dela)"""
    a = cv2.imread(D + '/../../../assets/logo-ipda-oficial.png', -1)[..., 3].astype(f32) / 255; k = min(140 / a.shape[1], 130 / a.shape[0]); a = cv2.resize(a, (round(a.shape[1] * k), round(a.shape[0] * k)), interpolation=cv2.INTER_AREA); L = np.zeros((H, W), f32); y, x = round(918 + 65 - a.shape[0] / 2), round(960 - a.shape[1] / 2); L[y:y + a.shape[0], x:x + a.shape[1]] = a; return L

# borda morta (ideia do Guilherme): tudo chega a preto absoluto antes da beirada, para ninguem ver onde a projecao termina
def _r(d, a, b): u = np.clip((d - a) / (b - a), 0, 1); return u * u * u * (u * (6 * u - 15) + 10)
def _ru(g, s, k): z = cv2.resize(cv2.GaussianBlur(np.random.default_rng(k).normal(0, 1, (H // g + 2, W // g + 2)).astype(f32), (0, 0), s), (W, H), interpolation=cv2.INTER_CUBIC); return z / z.std()
_n1, _n2 = np.clip(_ru(24, 7, 31), -2, 2) / 2, np.clip(_ru(16, 3.4, 32) * .75 + _ru(8, 2.6, 33) * .4, -2, 2) / 2                              # ondulacao larga (forma) e fumaca (textura)
_ax, _ay = np.abs(XF - 959.5) / 960, np.abs(YF - 539.5) / 540; _fim = (1 - _r(_ax, .80, .98)) * (1 - _r(_ay, .80, .975))                          # garantia: zero na beirada
def _mancha(cx, cy, rx, ry, forma, fumo):
    """opacidade como no Photoshop (em luz de tela, nao linear): 0 na borda, cresce sempre ate o centro. A forma acaba sozinha antes da beirada."""
    d = (np.abs((XF - cx) / rx) ** 2.3 + np.abs((YF - cy) / ry) ** 2.3) ** (1 / 2.3) * (1 + forma * _n1 + forma * .45 * _n2); u = np.clip(1 - d, 0, 1); m = u * u * (3 - 2 * u); k = np.clip(4 * m * (1 - m), 0, 1)
    return (np.clip(m * (1 + fumo * _n2 * k), 0, 1) ** 2.2).astype(f32)[..., None]
VINH = _mancha(960, 545, 850, 480, .17, .45)          # nevoa, igreja, raios, clarao
VPT = np.clip(_mancha(960, 560, 905, 505, .10, 0) * 5, 0, 1) ** .55       # velas e fagulhas: sao pontos, cada um so vai apagando
CHAMA = np.exp(-(((XF - CX) / 105) ** 2 + ((YF - CY + 6) / 118) ** 2) ** 1.35).astype(f32)[..., None]
BORDA = _fim.astype(f32)[..., None]
_L = logo()[..., None]; CEU = np.maximum(np.maximum(VINH ** .55, CHAMA), _L); _dz = np.random.default_rng(3).uniform(-.5, .5, (H, W, 1)).astype(f32)
def fecha(o, lg=1., k=1.): b = np.maximum(mistura(BORDA, S(k, .93, 1.)), _L * lg); q = np.clip(o * b, 0, 1) ** (1 / 2.2) * 255; return np.clip(q + _dz * (q > .6) + .5, 0, 255).astype(np.uint8)   # pontilhado minimo contra faixas no degrade

# ---- a estrela: quatro pontas longas, quatro curtas, miolo branco
def _poly(p): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.round(np.array(p) * 16))], 255, cv2.LINE_AA, 4); return m.astype(f32) / 255
def _p4(R, q, a0=0): return [[CX + (R[i // 2] if i % 2 == 0 else q) * np.sin(a0 + i * np.pi / 4), CY - (R[i // 2] if i % 2 == 0 else q) * np.cos(a0 + i * np.pi / 4)] for i in range(8)]
_st = np.maximum(_poly(_p4((104, 66, 84, 66), 9.5)), _poly(_p4((38,) * 4, 9, np.pi / 4))); _rr = np.hypot(XF - CX, YF - CY); _q = np.exp(-(_rr / 95) ** 2)[..., None]; _g = lambda s: cv2.GaussianBlur(_st, (0, 0), s)
_SOL = f32([1, .97, .88]) * 1.1 * _q + f32([1, .74, .34]) * (1 - _q); _HA = (_g(5) * .9 + _g(16) * 1.1 + _g(46) * 1.5)[..., None] * f32([1, .74, .40]) + (np.exp(-np.abs(YF - CY) / 1.6) * np.exp(-(np.abs(XF - CX) / 140) ** 1.3) * .8 + np.exp(-np.abs(XF - CX) / 1.4) * np.exp(-(np.abs(YF - CY) / 118) ** 2) * .5)[..., None] * f32([1, .86, .62]); _MI = (np.exp(-(_rr / 13) ** 2) * 1.2)[..., None]
def estrela(o, t, f=1., A=None):
    """poe a estrela em o; f = tamanho/forca (0 a ~1.4)"""
    if f < .01: return o
    e = f * (1 + .030 * s_(t, 7) + .020 * s_(t, 17, 1.)); M_ = f32([[e, 0, CX * (1 - e)], [0, e, CY * (1 - e)]]); w = lambda a: cv2.warpAffine(a, M_, (W, H)); v = min(1., f * 1.6) * (1 + .07 * s_(t, 9, 2.) + .05 * s_(t, 23)); m = w(_st)[..., None] * min(1., f * 3); h = w(_HA)
    if A is not None: h = h * (1 - .82 * A[..., None])
    return (o + h * v) * (1 - m) + w(_SOL) * m + w(_MI)[..., None] * v
_LT = cv2.imread(D + '/letras.png', -1); ALF = _LT[..., 3].astype(f32) / 255; _LET = (_LT[..., 2::-1].astype(f32) / 255) ** 2.2; _pr = np.exp(-(_rr / 560) ** 1.4)[..., None]
_lg = cv2.imread(D + '/../../../assets/logo-ipda-oficial.png', -1); _k = min(140 / _lg.shape[1], 130 / _lg.shape[0]); _lg = cv2.resize(_lg, (round(_lg.shape[1] * _k), round(_lg.shape[0] * _k)), interpolation=cv2.INTER_AREA); LOGO = np.zeros((H, W, 3), f32); _y, _x = round(983 - _lg.shape[0] / 2), round(960 - _lg.shape[1] / 2); LOGO[_y:_y + _lg.shape[0], _x:_x + _lg.shape[1]] = (_lg[..., 2::-1].astype(f32) / 255) ** 2.2; LOGO *= logo()[..., None]
def letras(t): return _LET * (1 + _pr * (.10 + .05 * s_(t, 7, .4) + .03 * s_(t, 17, 1)))
