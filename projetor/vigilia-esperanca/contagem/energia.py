"""Abertura v7 (acabamento de motion, estudado quadro a quadro no "Calvario" do Guilherme): energia em camadas (nucleo quente grosso, fio eletrico azul,
brasa por dentro, riscos verticais), raios da estrela, fio que atravessa a palavra, clarao que engole o nome, camera com tranco e borrao, lente (cor separada, grao).
Versao estrela da manha (9 s, 60 qps): uma luz cruza o ceu e para no acento do I, quase some, volta como estrela;
a luz dela escreve o nome pelo contorno, falha, estica e, no impacto, o amanhecer sobe atras do povo. Mascara da borda so no fim.
uso: abertura.py quadro <s> <png> ... | abertura.py video <mp4>"""
import sys, json, subprocess, numpy as np, cv2
sys.argv.insert(1, ''); import cena
W, H, FPS, DUR = 1920, 1080, 60, 9.; f32 = np.float32; cv2.setNumThreads(1); M = cena.M; PAV = np.array([M['cx'], M['tV'] - 26], f32)
S = lambda t, a, b: float(np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1)))
def G(a, s):
    e = max(1, int(s / 3)); return cv2.GaussianBlur(a, (0, 0), s) if e == 1 else cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // e, H // e), interpolation=cv2.INTER_AREA), (0, 0), s / e), (W, H), interpolation=cv2.INTER_LINEAR)
lin = lambda n: (cv2.imread(n)[..., ::-1].astype(f32) / 255) ** 2.2
A = np.clip(cena.ALF, 0, 1); rng = np.random.default_rng(7)
# ---- contornos: cada um comeca no ponto mais perto do pavio e e percorrido pelos dois lados
C = []; big = cv2.resize(A, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
for c in cv2.findContours((big > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0]:
    c = c[:, 0].astype(f32) / 2
    if len(c) < 120: continue
    c = np.roll(c, -int(np.argmin(np.hypot(*(c - PAV).T)) if np.ptp(c[:, 0]) < 600 else np.argmin(c[:, 1])), 0); n = len(c); q = cv2.GaussianBlur(np.tile(c, (3, 1)).reshape(-1, 1, 2), (1, 9), 2.2, borderType=cv2.BORDER_REPLICATE).reshape(-1, 2)[n:2 * n][::3]
    d = float(np.hypot(*(q[0] - PAV))); cima = q[:, 1].mean() < 520; per = np.hypot(*np.diff(q, axis=0).T).sum(); nn = np.roll(q, -2, 0) - np.roll(q, 2, 0); nn = np.c_[-nn[:, 1], nn[:, 0]] / (np.hypot(*nn.T)[:, None] + 1e-6)
    t0 = (2.45 + d / 1050) if cima else (3.35 + d / 1150); C.append(dict(p=q, n=nn, t0=t0, dur=min(.55 + per / 1900, 1.25), ph=rng.uniform(0, 99), per=per))
R = [rng.normal(0, 1, 4096).astype(f32) for _ in range(3)]; R = [cv2.GaussianBlur(np.tile(r, 3).reshape(-1, 1), (1, 41), 6).ravel()[4096:8192] * 3.6 for r in R]
ru = lambda x, k: R[k][(x.astype(int)) % 4096]
QUE, AMB, BRA, VER = f32([1, .60, .22]), f32([1, .38, .09]), f32([1, .93, .74]), f32([.85, .10, .01])
def traco(img, a, b, cor, e): cv2.line(img, (int(a[0] * 16), int(a[1] * 16)), (int(b[0] * 16), int(b[1] * 16)), tuple(float(v) for v in cor), e, cv2.LINE_AA, 4)
# fagulhas: nascem na cabeca do fogo, saltam e sobem
FG = []
for c in C:
    k = int(c['per'] / 34)
    for u in rng.uniform(0, 1, k): j = int(u * len(c['p']) / 2) * (1 if rng.random() < .5 else -1); FG.append((c['t0'] + u * c['dur'], *c['p'][j], rng.normal(0, 130), rng.normal(-120, 110), rng.uniform(.35, .95), rng.uniform(.5, 1.5)))
for _ in range(170): a = rng.uniform(0, 1); FG.append((6.08 + rng.uniform(0, .10), rng.uniform(270, 1660), rng.uniform(300, 840), rng.normal(0, 330), rng.normal(-170, 260), rng.uniform(.6, 1.7), rng.uniform(.5, 1.7)))
FG = np.array(FG, f32)
def fagulhas(t):
    b = np.zeros((H, W, 3), f32); a = t - FG[:, 0]; k = (a > 0) & (a < FG[:, 5]); q, a = FG[k], a[k]
    for (_, x, y, vx, vy, vi, r), a in zip(q, a):
        z = lambda s: (x + vx * (1 - np.exp(-2.2 * s)) / 2.2, y + vy * (1 - np.exp(-2.2 * s)) / 2.2 - 34 * s * s); f = (1 - a / vi) ** 1.4 * r; traco(b, z(max(a - .035, 0)), z(a), (BRA * (1 - a / vi) + QUE * a / vi) * 2.4 * f, 2)
    return b
def disco(r): k = int(r) + 1; y, x = np.mgrid[-k:k + 1, -k:k + 1]; a = np.maximum(np.abs(x) * .866 + np.abs(y) * .5, np.abs(y)); d = np.clip(r - a + .5, 0, 1).astype(f32); d *= .75 + .5 * (a > r * .8); return d / d.sum()

# ---- ruido continuo no tempo (a eletricidade se retorce, nao pisca)
_rn = np.random.default_rng(77)
def _tab(s): z = _rn.normal(0, 1, 8192).astype(f32); z = cv2.GaussianBlur(np.tile(z, 3).reshape(-1, 1), (1, int(s * 8) | 1), s).ravel()[8192:16384]; return z / z.std()
TB = {s: _tab(s) for s in (2.2, 6, 15, 42, 110)}
def ru2(x, tau, s, d=0): k = int(np.floor(tau)); w = tau - k; w = w * w * (3 - 2 * w); T_ = TB[s]; x = x.astype(int); return T_[(x + d * 131 + k * 977) % 8192] * (1 - w) + T_[(x + d * 131 + (k + 1) * 977) % 8192] * w
def fios(b, p, v, esp):
    """polilinha com brilho e grossura variaveis (b: 1 canal)"""
    q = np.round(p * 16).astype(int)
    for i in range(len(p) - 1):
        if v[i] > .02: cv2.line(b, (int(q[i, 0]), int(q[i, 1])), (int(q[i + 1, 0]), int(q[i + 1, 1])), float(v[i]), int(esp[i]) if np.ndim(esp) else esp, cv2.LINE_AA, 4)
def energia(t):
    """tres desenhos do contorno: fino (guia), quente (grosso, em trechos que correm) e eletrico (fio azul que salta para fora)"""
    fino, quente, eletr = (np.zeros((H, W), f32) for _ in range(3)); morre = 1 - S(t, 6.04, 6.3)
    I = 1. - .90 * (S(t, 4.60, 4.68) - S(t, 4.80, 4.90)) - .88 * S(t, 5.52, 5.66); I = max(I, .05) * morre
    for q, c in enumerate(C):
        u = (t - c['t0']) / c['dur']
        if u <= 0: continue
        p, n = c['p'], len(c['p']); m = int(min(1., u) * n / 2); L = c['per'] / n; s = np.arange(n) * L + q * 517
        for sg in (1, -1):
            ix = (sg * np.arange(0, m + 1, 2)) % n
            if len(ix) < 3: continue
            ss = s[ix]; pp, nn = p[ix], c['n'][ix]; ate = (m - np.arange(0, m + 1, 2)) * L; cab_ = np.exp(-ate / 55.) if u < 1.12 else 0 * ate
            fios(fino, pp, I * (.34 + .16 * ru2(ss, t * 5, 42) + cab_ * .8).clip(.08, 1.2), 2)
            z = ru2(ss - sg * t * 260, t * 3.2, 110, 3) * .62 + ru2(ss, t * 6, 42, 5) * .42; g = np.clip((z - .10) * 1.7, 0, 1.25) + cab_ * 1.1                                  # trechos quentes que correm
            d = (ru2(ss, t * 13, 6, 7) * 2.0 + ru2(ss, t * 9, 15, 9) * 3.6)[:, None] * np.clip(g, 0, 1)[:, None]; fios(quente, pp + nn * d, I * g, np.clip(1 + g * 4.2, 1, 6).round())
            z2 = ru2(ss + sg * t * 180, t * 4, 110, 11) * .7 + ru2(ss, t * 7, 42, 13) * .4; ge = np.clip((z2 + .12) * 1.5, 0, 1)
            d2 = (ru2(ss, t * 17, 2.2, 15) * 2.4 + ru2(ss, t * 14, 6, 17) * 5.0 + ru2(ss, t * 10, 15, 19) * 7.5)[:, None] * (.35 + .65 * ge)[:, None]; fios(eletr, pp + nn * (d2 + 2), I * ge * .95, np.where(ge > .75, 2, 1))
    return fino, quente, eletr, I
RAIOS = [(2.16, .46, (690, 300), 1), (2.30, .50, (1165, 300), 2), (3.02, .42, (500, 505), 3), (3.46, .46, (1230, 520), 4), (4.02, .42, (1460, 530), 5), (4.86, .40, (330, 545), 6), (4.92, .40, (1610, 545), 7), (5.74, .40, (905, 300), 8)]
def raios_(t):
    b = np.zeros((H, W), f32); pts = []
    for t0, dur, alvo, sd in RAIOS:
        a = t - t0
        if not 0 < a < dur: continue
        en = S(a, 0, .05) * (1 - S(a, dur * .35, dur)) * (.82 + .18 * np.sin(a * 46 + sd)); o_, al = np.array([cena.CX, cena.CY]), np.array(alvo, float); D_ = al - o_; cp = np.hypot(*D_); n = max(14, int(cp / 9)); w = np.linspace(0, 1, n); per = np.array([-D_[1], D_[0]]) / cp; ar = np.sin(np.pi * w) ** .5 * (1 + min(cp, 700) / 900)
        cres = min(1, a / .07); x = w * cp + sd * 911
        dd = (ru2(x, t * 11, 42, sd) * 17 + ru2(x, t * 15, 15, sd + 4) * 9 + ru2(x, t * 19, 6, sd + 8) * 4.5) * ar; P_ = o_ + w[:, None] * D_ + per * dd[:, None]; m = max(2, int(n * cres)); fios(b, P_[:m], np.full(m, en * 1.15), 3); pts.append((alvo, en * cres))
        for k in range(2):                                                                                                 # galhos
            i0 = int(n * (.32 + .26 * k)); ln = int(n * .30); w2 = np.linspace(0, 1, ln); dr = D_ / cp * .8 + per * (.75 if (k + sd) % 2 else -.75); Q = P_[i0] + w2[:, None] * dr * cp * .26 + per * (ru2(x[:ln] + 300 * k, t * 14, 6, sd + 21) * 7)[:, None] * w2[:, None]
            if i0 < m: fios(b, Q, en * .7 * (1 - w2) ** .8, 1)
    return b, pts
def vert(a, s): e = 4; q = cv2.resize(a, (W, H // e), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), sigmaX=.9, sigmaY=s / e), (W, H), interpolation=cv2.INTER_LINEAR)
OURO, QTE, AZ, AZF, BRASA = f32([1, .60, .20]), f32([1, .92, .76]), f32([.24, .62, 1.0]), f32([.045, .17, 1.0]), f32([1, .085, .10])
MIO = cv2.GaussianBlur(A, (0, 0), 9) * .75 + cv2.GaussianBlur(A, (0, 0), 22) * .4; X1 = np.arange(W)
def raios_radiais(T, n=6, f=.055):
    """light rays: estica a palavra para longe da estrela (borrao radial em passos dobrados)"""
    q = cv2.resize(T, (W // 2, H // 2), interpolation=cv2.INTER_AREA); c_ = (cena.CX / 2, cena.CY / 2)
    for i in range(n): e = 1 + f * 2 ** i / 8; q = q * .52 + cv2.warpAffine(q, f32([[e, 0, c_[0] * (1 - e)], [0, e, c_[1] * (1 - e)]]), (W // 2, H // 2)) * .52
    return cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)
def camera(o, e, dx, dy, rot, ca):
    """uma leitura da camera; ca = separacao de cor da lente"""
    ch = []
    for k in range(3):
        z = e * (1 + ca * (k - 1) * -1); R_ = cv2.getRotationMatrix2D((960, 545), rot, z); R_[0, 2] += dx; R_[1, 2] += dy; ch.append(cv2.warpAffine(o[..., k], R_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
    return np.dstack(ch)
def cam(t):
    """aproxima durante a escrita; no impacto da um tranco, passa do ponto e assenta"""
    a = t - 6.03; e = 1 + .012 * S(t, 2.0, 2.5) + .085 * S(t, 2.4, 6.0)
    if a > 0: e = 1 + .16 * np.exp(-a * 5.2) * np.cos(a * 6.2) * (1 - S(t, 7.6, 8.6))
    tr = np.exp(-a * 5.5) * (a > 0) + .30 * np.exp(-max(t - 4.86, 0) * 7) * (t > 4.86) + .16 * np.exp(-max(t - 2.2, 0) * 7) * (t > 2.2); mao = (1 - S(t, 6.8, 8.2)) * S(t, 1.8, 3)
    dx = 17 * tr * np.sin(t * 61) + 2.6 * mao * np.sin(t * 2.3); dy = 13 * tr * np.sin(t * 73 + 1) + 2.2 * mao * np.sin(t * 1.7 + 2); return e, dx, dy, .42 * tr * np.sin(t * 52 + .5) + .10 * mao * np.sin(t * 1.3)
GRAO = [cv2.GaussianBlur(np.random.default_rng(90 + k).normal(0, 1, (H, W)).astype(f32), (0, 0), .75) for k in range(6)]
yy, xx = np.mgrid[0:H, 0:W].astype(f32); CHAO = np.clip((yy - 868) / 150, 0, 1)[..., None] ** .8; RC = np.hypot(xx - cena.CX, (yy - 560))
LG = cena.logo(); BO = cena.borda(A)
def quadro(t):
    km = S(t, 6.7, 8.5); mx = lambda m: cena.mistura(m, km); tc = (t - DUR) % 24; F = cena.LOGO * S(t, 7.3, 8.1); X = np.zeros((H, W, 3), f32); r_ = 0.; imp = t - 6.03
    if t < 1.2:
        z = lambda s: (cena.CX + 620 * (1 - s) ** 1.6 + 22 * np.sin(s * 7) * (1 - s), -30 + (cena.CY + 30) * s ** 1.25); u = np.clip((t - .30) / .78, 0, 1)
        if 0 < u < 1:
            for i in range(34): a, b = max(u - i * .010, 0), max(u - (i + 1) * .010, 0); traco(X, z(a), z(b), f32([.95, .97, 1]) * 2.6 * (1 - i / 34) ** 2 + AZ * .9 * (1 - i / 34), 5 if i < 4 else 3 if i < 12 else 2)
    if 1.6 < t < 2.2: cv2.circle(X, (int(cena.CX), int(cena.CY)), 3, tuple(float(v) for v in f32([.9, .95, 1]) * 1.3 * S(t, 1.6, 1.75)), -1, cv2.LINE_AA)
    X = X + (G(X, 4) * 1.4 + G(X, 16) * 1.3 + G(X, 48) * .9) if t < 2.2 else X
    if 2.1 < t < 6.4:
        fi, qu, el, I = energia(t); ra, pts = raios_(t)
        if 5.06 < t < 5.56:                                                                                                # a luz estica para o lado e volta
            u = (t - 5.06) / .5; xc = int(np.interp(u, [0, .16, .55, 1], [1720, 700, 860, 1760])); f = np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** .5; j0, j1 = max(xc - 130, 0), xc + 20
            for K, gn in ((fi, 1.), (qu, 1.5), (el, 1.1)): tr = np.minimum(np.quantile(K[:, j0:j1:2], .66, axis=1, keepdims=True), 1.2).astype(f32); K[:, xc:] = np.maximum(K[:, xc:] * (1 - f), cv2.GaussianBlur(tr, (1, 5), .9) * gn * f * np.linspace(1, .5, W - xc)[None].astype(f32))
        N = fi[..., None] * OURO * .85 + qu[..., None] * QTE * 2.3 + el[..., None] * AZ * 1.5
        r = 18 * (S(t, 3.35, 3.62) - S(t, 3.95, 4.3)); r_ = r
        if r > .8: Nd = fi[..., None] * OURO * 1.1 + qu[..., None] * f32([1, .52, .15]) * 1.7 + el[..., None] * f32([.10, .36, 1.]) * 2.4 + (G(qu, 3) * np.clip(ru2(X1 * 1., t * 2, 110, 91), 0, 1)[None])[..., None] * BRASA * 1.6; q = cv2.resize(Nd * 1.35, (W // 2, H // 2), interpolation=cv2.INTER_AREA); D = cv2.resize(cv2.filter2D(np.minimum(q, 3.2), -1, disco(r / 2)), (W, H)) * (1 + r * .16); w = min(1, r / 5); N = N * (1 - w) + D * w * .8
        fo = 1 - .72 * min(1., r_ / 6); X += N * 1.1
        X += ((G(qu, 4) * 1.7)[..., None] * OURO + (G(qu, 15) * 1.6)[..., None] * f32([1, .40, .09]) + (G(qu, 60) * 1.2)[..., None] * f32([1, .36, .10]) + (G(el, 4) * 1.3)[..., None] * AZ + (G(el, 20) * 2.6)[..., None] * AZF + (G(el, 70) * 1.6)[..., None] * AZF) * fo
        esc = np.clip(G((fi > .05).astype(f32), 26) * 5, 0, 1); man = np.clip(.5 + .9 * ru2(X1 * 1.0 + t * 70, t * 1.6, 110, 23), 0, 1)[None] ; X += (MIO * esc * man * I * .30 * fo)[..., None] * BRASA                         # brasa por dentro
        colu = np.clip(.45 + .8 * ru2(X1 * 6., t * 5, 6, 31), 0, 1.6)[None] ** 1.6; vb = np.exp(-((t - 4.99) / .13) ** 2)                                                                     # riscos verticais; em 4,99 s sobem ate a estrela
        X += (vert(el * .9 + qu * .55, 46) * colu * (1.5 + 2.2 * vb) * fo)[..., None] * f32([.14, .40, 1.0])
        if vb > .02: tp = np.argmax((el + qu) > .2, axis=0).astype(f32); tp[tp == 0] = 900; cim = np.repeat(np.max(el + qu * .7, axis=0)[None] * (tp < 890), H, 0); dst = tp[None] - yy; comp = np.clip(170 + 150 * ru2(X1 * 5., t * 3, 6, 71), 60, 460)[None]; alt = np.exp(-np.maximum(dst, 0) / comp - np.maximum(-dst, 0) / 16); X += (cv2.GaussianBlur(cim, (0, 0), sigmaX=1.1, sigmaY=4) * alt * colu * vb * .80)[..., None] * f32([.12, .50, 1.0])
        if ra.max() > 0:
            X += ra[..., None] * f32([.75, .90, 1]) * 2.6 + (G(ra, 4) * 2.4)[..., None] * AZ + (G(ra, 18) * 4.2)[..., None] * AZF + (G(ra, 70) * 4.5)[..., None] * AZF
            for (px, py), en in pts: X += (np.exp(-((xx - px) ** 2 + (yy - py) ** 2) / 500) * en * 1.1 + np.exp(-np.abs(yy - py) / 2.2) * np.exp(-np.abs(xx - px) / 90) * en * .9)[..., None] * f32([.55, .78, 1])
        cz = S(t, 5.60, 5.70) * (1 - S(t, 6.02, 6.10))
        if cz > .01:                                                                                                       # o fio que atravessa a palavra apagada
            ld = np.zeros((H, W), f32); xs = np.arange(180, 1740, 5); cx_ = 180 + 1560 * S(t, 5.60, 5.98); g = np.exp(-np.clip(cx_ - xs, 0, None) / 700.) * (xs < cx_)
            for y0, k in ((672, 1), (366, 9)): yl = y0 + ru2(xs * 1., t * 12, 42, 40 + k) * 15 + ru2(xs * 1., t * 16, 15, 41 + k) * 8 + ru2(xs * 1., t * 18, 6, 42 + k) * 4; fios(ld, np.c_[xs, yl].astype(f32), g * 1.2, 3)
            ld = ld * np.clip(cv2.GaussianBlur(A, (0, 0), 12) * 2.2 - .15, 0, 1); X += (ld[..., None] * QTE * 2.4 + (G(ld, 6) * 2.6)[..., None] * OURO + (G(ld, 24) * 2.6)[..., None] * f32([1, .42, .1])) * cz
    fg = fagulhas(t) * (1 - min(1, r_ / 17)) * ((1 - .92 * A[..., None]) if t > 6.02 else 1); X += fg * 1.3 + G(fg, 3) * 1.3 + G(fg, 12) * 1.0
    a = .032 * S(t, 2.9, 3.6) * (1 - .5 * S(t, 4.4, 4.7)) + .035 * S(t, 5.55, 5.75) + .965 * S(t, 6.0, 6.07); a = min(a, 1.)
    if t < 6: a *= float(np.clip(1 - r_ / 6, 0, 1))
    Am = A if t > 5.4 or t < 2.9 else A * np.clip(G((fi > .05).astype(f32), 14) * 6, 0, 1)          # a letra apagada so existe onde o fogo ja passou
    ll = cena.letras(tc); o = F * (1 - Am[..., None] * a) + ll * Am[..., None] * a if a > 0 else F
    if imp > -.03:                                                                                                          # o clarao engole a palavra, ela volta, e respira mais uma vez
        T = o * A[..., None]; en = float(S(t, 6.0, 6.07) * np.exp(-max(imp - .05, 0) * 10.)); s2 = float(.34 * np.exp(-((t - 6.66) / .11) ** 2) + .16 * np.exp(-((t - 7.08) / .13) ** 2) + .55 * np.exp(-max(imp, 0) * 2.6) * S(t, 6., 6.1)) * (1 - S(t, 7.3, 8.0)); s2 *= 1
        if en + s2 > .004: g9, g34, g110 = G(T, 9), G(T, 34), G(T, 110); o = o * (1 + 2.6 * en + .30 * s2) + g9 * (3.4 * en + .35 * s2 * (1 - A[..., None])) + g34 * (3.6 * en + .75 * s2) * mx(cena.VPT) + g110 * (2.6 * en + .55 * s2) * mx(cena.VINH ** .7)
        rr_ = float(np.exp(-max(imp, 0) * 2.9) * S(t, 6.0, 6.08)) * (1 - S(t, 7.4, 8.0))
        if rr_ > .004: o = o + raios_radiais(T * (.10 + 1.7 * np.clip(BO * 1.6, 0, 1) * (.35 + .9 * np.clip(ru2(X1 * 3., t * 1.5, 15, 81), 0, 2)[None]))[..., None]) * f32([1, .74, .40]) * 1.25 * rr_ * (1 - .85 * A[..., None])
    o = o + X
    ch = (1 - S(t, 6.5, 7.1)) * S(t, 2.3, 3.0)
    if ch > .01:
        v = cv2.resize(cv2.flip(o[90:870], 0), (W, 230), interpolation=cv2.INTER_AREA); Z = np.zeros_like(o); Z[850:] = v; Z = cv2.GaussianBlur(Z, (0, 0), sigmaX=4, sigmaY=30); on = (xx + (ru2(yy[:, 0] * .8 + t * 26, t * 1.2, 15, 61) * 2.6 + ru2(yy[:, 0] * .5 - t * 18, t * .9, 42, 62) * 4.)[:, None] * np.clip((yy - 850) / 160, 0, 1)).astype(f32); Z = cv2.remap(Z, on, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); o = o + Z * CHAO * (.36 * ch) * mx(cena.VPT)
    lz = .34 * S(t, 2.2, 2.7) * (1 - .8 * S(t, 5.5, 5.8)) + 1. * S(t, 6.0, 6.10); lz += 1.6 * np.exp(-max(imp, 0) * 3.4) * S(t, 6.0, 6.10); vd = S(t, 6.12, 8.7)
    if lz > .002:
        m = np.maximum(A * a, LG * S(t, 7.3, 8.1))[..., None]; fu = cena.fundo(tc, lz, vd, km); ef = 1 + .10 * np.exp(-max(imp, 0) * 2.4) * (imp > 0) * (1 - S(t, 7.6, 8.6)) + .03 * S(t, 2.2, 6.) * (imp <= 0)
        if ef > 1.0003: fu = cv2.warpAffine(fu, f32([[ef, 0, cena.CX * (1 - ef)], [0, ef, cena.CY * (1 - ef)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)                 # paralaxe: o ceu tem outra profundidade
        o = o + fu * (1 - m)
    fe = 0 if t < 1.05 else .34 * S(t, 1.05, 1.25) - .31 * S(t, 1.5, 1.72) + .97 * S(t, 2.05, 2.30) + .55 * np.exp(-((t - 2.32) / .12) ** 2) + .95 * np.exp(-((t - 6.14) / .16) ** 2) + .22 * np.exp(-((t - 4.95) / .14) ** 2) - .30 * (S(t, 5.45, 5.75) - S(t, 5.98, 6.08)); o = cena.estrela(o, tc, float(fe), A * a)
    if 0 < imp < .75:                                                                                                       # onda de choque: a luz empurra o ar
        R0 = 60 + 2300 * (1 - np.exp(-imp * 2.2)); f = np.exp(-((RC - R0) / 70) ** 2) * 20 * (1 - imp / .75) ** 1.5; o = cv2.remap(o, (xx - (xx - cena.CX) / (RC + 1) * f).astype(f32), (yy - (yy - 560) / (RC + 1) * f).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    lente = (1 - S(t, 7.4, 8.6)); ca = (.0011 + .0060 * np.exp(-max(imp, 0) * 4) * (imp > 0) + .0022 * np.exp(-((t - 4.95) / .12) ** 2) + .0014 * min(1, r_ / 10)) * lente
    c0, c1 = cam(t), cam(t + .5 / FPS); mv = abs(c1[0] - c0[0]) * 900 + np.hypot(c1[1] - c0[1], c1[2] - c0[2]) + abs(c1[3] - c0[3]) * 14; ns = 1 if mv < .5 else int(np.clip(mv / 1.6 + 2, 3, 9))
    if lente > .002 or mv > .01: o = sum(camera(o, *cam(t + (k / ns) * .5 / FPS), ca) for k in range(ns)) / ns                                              # borrao de movimento (obturador 180 graus)
    if t < 7.9: j_ = .8; m = 1 - S(t, 7.4, 7.9); p_ = o.max(2, keepdims=True); np_ = np.where(p_ > j_, j_ + (1 - j_) * (1 - np.exp(-(p_ - j_) / .5)), p_); s = o * np_ / np.maximum(p_, 1e-4); br = np.clip((p_ - 1.2) / 3.2, 0, .9); bq = np_ * np.where(o[..., 2:] > o[..., :1], f32([.72, .90, 1]), f32([1, .93, .78])); s = s + np.maximum(bq - s, 0) * br; o = o * (1 - m) + s * m
    gr = .020 * lente * S(t, .2, .8)
    if gr > .0005: o = np.clip(o, 0, 1); d_ = o ** (1 / 2.2); g_ = GRAO[int(round(t * FPS)) % 6]; g_ = np.roll(g_, (int(t * 7919) % 97) * 8, 1)[..., None]; o = np.clip(d_ + g_ * gr * (.25 + 1.5 * d_ * (1 - d_)) * (d_ > .012), 0, 1) ** 2.2          # grao, so onde ha luz
    return cena.fecha(o, S(t, 7.3, 8.1), km)
def _b(i): return quadro(i / FPS).tobytes()
if __name__ == '__main__':
    if sys.argv[2] == 'quadro':
        for t, n in zip(sys.argv[3::2], sys.argv[4::2]): cv2.imwrite(n, quadro(float(t))[..., ::-1])
    else:
        from multiprocessing import Pool
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-g', '240', '-video_track_timescale', '15360', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', sys.argv[3]], stdin=subprocess.PIPE)
        with Pool(4) as p:
            for i, b in enumerate(p.imap(_b, range(int(DUR * FPS)), chunksize=4)):
                ff.stdin.write(b)
                if i % 60 == 0: print(i, flush=True)
        ff.stdin.close(); ff.wait(); print('ok')
