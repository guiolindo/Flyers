"""Abertura da Vigilia da Esperanca, versao estrela da manha (9 s, 60 qps): uma luz cruza o ceu e para no acento do I, quase some, volta como estrela;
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
    k = int(c['per'] / 42)
    for u in rng.uniform(0, 1, k): j = int(u * len(c['p']) / 2) * (1 if rng.random() < .5 else -1); FG.append((c['t0'] + u * c['dur'], *c['p'][j], rng.normal(0, 130), rng.normal(-120, 110), rng.uniform(.35, .95), rng.uniform(.5, 1.5)))
for _ in range(90): a = rng.uniform(0, 1); FG.append((6.08 + rng.uniform(0, .10), rng.uniform(270, 1660), rng.uniform(300, 840), rng.normal(0, 330), rng.normal(-170, 260), rng.uniform(.6, 1.7), rng.uniform(.5, 1.7)))
FG = np.array(FG, f32)
def fagulhas(t):
    b = np.zeros((H, W, 3), f32); a = t - FG[:, 0]; k = (a > 0) & (a < FG[:, 5]); q, a = FG[k], a[k]
    for (_, x, y, vx, vy, vi, r), a in zip(q, a):
        z = lambda s: (x + vx * (1 - np.exp(-2.2 * s)) / 2.2, y + vy * (1 - np.exp(-2.2 * s)) / 2.2 - 34 * s * s); f = (1 - a / vi) ** 1.4 * r; traco(b, z(max(a - .035, 0)), z(a), (BRA * (1 - a / vi) + QUE * a / vi) * 2.4 * f, 2)
    return b
def neon(t):
    """contorno em fogo: linha viva, com cabeca branca, e uma segunda linha que treme como labareda"""
    b = np.zeros((H, W, 3), f32); morre = 1 - S(t, 6.1, 6.75); quem = []
    # intensidade geral: acende, falha duas vezes, cai no escuro antes do impacto
    I = 1. - .93 * (S(t, 4.62, 4.68) - S(t, 4.78, 4.84)) - .72 * (S(t, 5.42, 5.52)) - .24 * S(t, 5.62, 5.8); I = max(I, .035) * morre
    for c in C:
        u = (t - c['t0']) / c['dur']
        if u <= 0: continue
        p, n = c['p'], len(c['p']); h = min(1., u) * (1 - .15 * max(0, 1 - u)); m = int(h * n / 2); s = np.arange(n) * c['per'] / n
        fl = .62 + .38 * ru(s * .9 + c['ph'] * 40 - t * 420, 0) * .5 + .30 * ru(s * .35 + t * 160, 1); fl = np.clip(fl, .10, 1.5); amp = 5.5 * (1 - .5 * S(t, 4.4, 5.2)); off = ru(s * .8 + t * 300, 2) * amp; q2 = p + c['n'] * off[:, None] + f32([0, -1.5])
        for sinal in (1, -1):
            for i in range(0, m, 3):
                j, k = (sinal * i) % n, (sinal * min(i + 3, m)) % n; cab = np.exp(-(m - i) * c['per'] / n / 60.) if u < 1.15 else 0; v = I * float(fl[j]); traco(b, p[j], p[k], (QUE * .95 + f32([1, .74, .34]) * 1.5 * cab) * v, 3)
                if fl[(j * 7) % n] > .62: traco(b, q2[j], q2[k], (AMB * 1.3 + QUE * .8 * cab) * v, 2)
    return b, I
def disco(r): k = int(r) + 1; y, x = np.mgrid[-k:k + 1, -k:k + 1]; a = np.maximum(np.abs(x) * .866 + np.abs(y) * .5, np.abs(y)); d = np.clip(r - a + .5, 0, 1).astype(f32); d *= .75 + .5 * (a > r * .8); return d / d.sum()
yy, xx = np.mgrid[0:H, 0:W].astype(f32); CHAO = np.clip((yy - 868) / 150, 0, 1)[..., None] ** .8
BO = cena.borda(A); LG = cena.logo()
def quadro(t):
    km = S(t, 6.7, 8.5); mx = lambda m: cena.mistura(m, km)          # a mascara da borda so entra quando a cena final assenta (Guilherme: 'na animacao nao precisa')
    j = int(round(t * FPS)); tc = (t - DUR) % 24; F = cena.LOGO * S(t, 7.3, 8.1); X = np.zeros((H, W, 3), f32)
    r_ = 0.
    if t < 1.2:                                                                                                          # a brasa cai ate o pavio
        z = lambda s: (cena.CX + 620 * (1 - s) ** 1.6 + 22 * np.sin(s * 7) * (1 - s), -30 + (cena.CY + 30) * s ** 1.25); u = np.clip((t - .30) / .78, 0, 1)
        if 0 < u < 1:
            for i in range(26): a, b = max(u - i * .011, 0), max(u - (i + 1) * .011, 0); traco(X, z(a), z(b), f32([.95, .97, 1]) * 2.4 * (1 - i / 26) ** 2 + QUE * .5 * (1 - i / 26), 4 if i < 5 else 2)
    if 1.6 < t < 2.2: cv2.circle(X, (int(cena.CX), int(cena.CY)), 3, tuple(float(v) for v in f32([.9, .95, 1]) * 1.3 * S(t, 1.6, 1.75)), -1, cv2.LINE_AA)            # quase apagou: so o pavio em brasa
    if t > 2.4 and t < 6.8:
        N, I = neon(t)
        if 5.0 < t < 5.5:                                                                                                    # a luz estica para o lado e volta
            u = (t - 5.0) / .5; xc = int(np.interp(u, [0, .16, .55, 1], [1720, 700, 860, 1760])); f = np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** .5; j0, j1 = max(xc - 130, 0), xc + 20; tira = np.minimum(np.quantile(N[:, j0:j1:2], .62, axis=1, keepdims=True), 1.2).astype(f32); N[:, xc:] = np.maximum(N[:, xc:] * (1 - f), cv2.GaussianBlur(tira, (1, 5), .9) * 1.5 * f * np.linspace(1, .55, W - xc)[None, :, None].astype(f32))
        r = 17 * (S(t, 3.35, 3.62) - S(t, 3.95, 4.3))                                                                            # perde o foco e volta
        X += N; r_ = r
        if r > .8: q = cv2.resize(X * 2.2, (W // 2, H // 2), interpolation=cv2.INTER_AREA); D = cv2.resize(cv2.filter2D(np.minimum(q, 3), -1, disco(r / 2)), (W, H)) * (1 + r * .16); w = min(1, r / 5); X = X * (1 - w) + D * w * .8
    X += fagulhas(t) * (1 - r_ / 17) * ((1 - .92 * A[..., None]) if t > 6.02 else 1); fo = min(1., r_ / 6); X = X * 1.25 + (G(X, 3) * 1.3 + G(X, 11) * 1.0 + G(X, 42) * .75) * (1 - .72 * fo)
    # letra: um cinza quase invisivel no escuro, e o impacto
    a = .035 * S(t, 5.55, 5.85) + .965 * S(t, 6.02, 6.12); o = F
    if a > 0: o = F * (1 - A[..., None] * a) + cena.letras(tc) * A[..., None] * a
    if t > 6.0:
        k = float(np.exp(-max(t - 6.12, 0) * 3.4) * S(t, 6.0, 6.12) + .42 * np.exp(-((t - 6.62) / .085) ** 2) + .16 * np.exp(-((t - 7.02) / .1) ** 2)) * (1 - S(t, 7.3, 8.0))
        if k > .002: T = o * A[..., None]; o = o * (1 + .35 * k) + (G(T, 9) * .35 * (1 - A[..., None]) + G(T, 34) * .75 * mx(cena.VPT) + G(T, 110) * .55 * mx(cena.VINH ** .7)) * k
    o = o + X
    ch = (1 - S(t, 6.35, 6.95)) * S(t, 2.3, 3.2)                                                                               # luz no chao, so durante a escrita
    if ch > .01: v = cv2.resize(cv2.flip(o[90:870], 0), (W, 230), interpolation=cv2.INTER_AREA); Z = np.zeros_like(o); Z[850:] = v; Z = cv2.GaussianBlur(Z, (0, 0), sigmaX=5, sigmaY=30); o = o + Z * CHAO * (.32 * ch) * mx(cena.VPT)
    # a cena: durante a escrita so a luz da chama; no impacto o clarao estoura e a chama acende as outras velas, do centro para os lados
    lz = .30 * S(t, 2.2, 2.7) * (1 - .8 * S(t, 5.5, 5.9)) + 1. * S(t, 6.0, 6.12); lz += 1.0 * np.exp(-max(t - 6.12, 0) * 3.2) * S(t, 6.0, 6.12); vd = S(t, 6.15, 8.7)
    if lz > .002: m = np.maximum(A * a, LG * S(t, 7.3, 8.1))[..., None]; o = o + cena.fundo(tc, lz, vd, km) * (1 - m)
    fe = 0 if t < 1.05 else .34 * S(t, 1.05, 1.25) - .31 * S(t, 1.5, 1.72) + .97 * S(t, 2.05, 2.35) + .40 * np.exp(-((t - 2.38) / .13) ** 2) + .55 * np.exp(-((t - 6.18) / .17) ** 2) - .25 * (S(t, 5.45, 5.8) - S(t, 6.0, 6.1)); o = cena.estrela(o, tc, float(fe), A * a)
    e = 1 + .075 * S(t, 2.3, 6.0) - .075 * (1 - (1 - np.clip((t - 6.02) / .75, 0, 1)) ** 4)                                              # camera chega perto; no impacto, assenta
    if e > 1.0004: o = cv2.warpAffine(o, f32([[e, 0, 960 * (1 - e)], [0, e, 545 * (1 - e)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if t < 7.9: j_ = .8; m = 1 - S(t, 7.4, 7.9); p_ = o.max(2, keepdims=True); np_ = np.where(p_ > j_, j_ + (1 - j_) * (1 - np.exp(-(p_ - j_) / .5)), p_); s = o * np_ / np.maximum(p_, 1e-4); br = np.clip((p_ - 1.2) / 4, 0, .55); s = s + np.maximum(np_ * f32([1, .80, .40]) - s, 0) * br; o = o * (1 - m) + s * m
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
