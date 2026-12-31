"""Fundo do culto: a estrela chega, vira o simbolo da igreja, e o ceu passa atras (Cruzeiro do Sul, Orion, Escorpiao). Borda some no preto, sem forma.
uso: ceu.py quadro <s> <png> ...  (s < 0: abertura, de -10 a 0; s >= 0: laco de 120 s) | video abertura|laco <mp4>"""
import sys, os, subprocess, numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); W, H, f32, T, DUR = 1920, 1080, np.float32, 120., 10.; TAU = 2 * np.pi; cv2.setNumThreads(1); yy, xx = np.mgrid[0:H, 0:W].astype(f32); CX, CY = 960, 520
SU = lambda t, a, b: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(float(np.clip((t - a) / (b - a), 0, 1)))
def G(a, s): e = max(1, int(s / 3)); return cv2.GaussianBlur(a, (0, 0), s) if e == 1 else cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // e, H // e), interpolation=cv2.INTER_AREA), (0, 0), s / e), (W, H), interpolation=cv2.INTER_LINEAR)
def ru(w, h, s, k, per=True):
    g = max(1, int(s / 3)); a = np.random.default_rng(k).normal(0, 1, (h // g + 2, w // g)).astype(f32); a = np.hstack([a] * 3) if per else a; a = cv2.GaussianBlur(a, (0, 0), s / g); n = w // g; a = a[:, n:2 * n] if per else a; a = np.hstack([a, a[:, :1]]) if per else a; z = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC); return (z - z.mean()) / z.std()
# ---- mascara: opacidade cresce da borda ao centro, irregular
_n1 = np.clip(ru(W, H, 170, 31, False), -2, 2) / 2; _n2 = np.clip(ru(W, H, 62, 32, False), -2, 2) / 2; _d = (np.abs((xx - 960) / 940) ** 2.3 + np.abs((yy - 530) / 520) ** 2.3) ** (1 / 2.3) * (1 + .13 * _n1 + .06 * _n2); _u = np.clip((1 - _d) / .80, 0, 1)
_fim = np.clip(np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / 46, 0, 1); MASC = ((_u * _u * (3 - 2 * _u)) ** 1.6 * _fim * _fim * (3 - 2 * _fim)).astype(f32)[..., None]; PTO = (np.clip(_u * 2.0, 0, 1) ** 1.5 * _fim * _fim)[..., None].astype(f32)
# ---- via lactea: faixa larga que atravessa em laco (tile de 3840, metade da resolucao)
TW = 3840; _w, _h = TW // 2, H // 2; _x, _y = np.meshgrid(np.arange(_w), np.arange(_h)); _c = _h * .50 + 95 * np.sin(TAU * _x / _w + .6); _f = np.exp(-((_y - _c) / 150.) ** 2); _q = ru(_w, _h, 62, 5) * .55 + ru(_w, _h, 24, 6) * .35 + ru(_w, _h, 9, 7) * .20; _p = ru(_w, _h, 34, 8) * .6 + ru(_w, _h, 13, 9) * .4; VIA = _f * np.clip(.50 + .34 * _q, 0, 1.6) * (1 - .78 * np.exp(-((_y - _c - 12) / 46.) ** 2) * np.clip(.55 + .55 * _p, 0, 1)); FRI = np.clip(.5 + .3 * ru(_w, _h, 130, 10), 0, 1)
NEB = (VIA[..., None] * (f32([.080, .112, .290]) * FRI[..., None] + f32([.235, .115, .120]) * (1 - FRI[..., None])) + (.010 + .010 * np.clip(FRI, 0, 1))[..., None] * f32([.35, .55, 1.4])).astype(f32); NEB = np.hstack([NEB, NEB[:, :W // 2 + 4]])
# ---- estrelas: 3 profundidades; cada camada da um numero inteiro de voltas em T
rg = np.random.default_rng(12); COR = f32([[.72, .83, 1.15], [.95, .97, 1.05], [1.1, .92, .72], [1.15, .78, .52]])
def camada(n, tile, voltas, rmin, rmax, k): r = np.random.default_rng(k); return dict(tile=tile, v=voltas * tile / T, e=[(r.uniform(0, tile), r.uniform(0, H), rmin + (rmax - rmin) * r.random() ** 4, .22 + .9 * r.random() ** 3, COR[r.choice(4, p=[.34, .38, .18, .10])], r.integers(6, 40), r.uniform(0, 9)) for _ in range(n)])
CAM = [camada(1500, 2160, 1, .55, .9, 1), camada(300, 2880, 1, .8, 1.5, 2), camada(46, 3600, 1, 1.3, 2.3, 3)]
# ---- constelacoes (posicoes reais aproximadas); andam com a camada propria
CON = dict(
 cruzeiro=(760, 330, 1.0, [(0, 190, 3.6), (-20, -190, 3.1), (-118, 12, 3.3), (104, -46, 2.7), (52, 62, 1.8)], [(0, 1), (2, 3)]),
 orion=(2080, 590, .92, [(-105, -190, 3.4), (95, -170, 2.8), (-32, -8, 2.7), (4, -26, 2.8), (40, -46, 2.6), (-85, 175, 2.6), (120, 160, 3.7), (10, -262, 1.8)], [(0, 1), (0, 2), (2, 3), (3, 4), (4, 1), (2, 5), (4, 6), (0, 7), (7, 1)]),
 escorpiao=(3260, 520, .95, [(-150, -170, 2.6), (-172, -100, 2.4), (-160, -30, 2.3), (-78, -78, 3.6), (-44, -30, 2.2), (-14, 70, 2.3), (2, 140, 2.0), (44, 190, 2.2), (120, 200, 2.3), (172, 150, 2.2), (150, 98, 3.0), (118, 90, 2.4)], [(0, 1), (1, 2), (1, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11)]))
CV = TW / T
def ponto(b, x, y, r, c):
    k = int(r * 3.2 + 2); i, j = int(round(y)), int(round(x)); i0, i1, j0, j1 = max(i - k, 0), min(i + k + 1, H), max(j - k, 0), min(j + k + 1, W)
    if i1 <= i0 or j1 <= j0: return
    v, u = np.arange(i0, i1) - y, np.arange(j0, j1) - x; g = np.exp(-v * v / (2 * r * r))[:, None] * np.exp(-u * u / (2 * r * r))[None]; b[i0:i1, j0:j1] += g[..., None].astype(f32) * c
def halo(b, x, y, r, c):
    k = int(r); i, j = int(round(y)), int(round(x)); i0, i1, j0, j1 = max(i - k, 0), min(i + k + 1, H), max(j - k, 0), min(j + k + 1, W)
    if i1 <= i0 or j1 <= j0: return
    v, u = np.mgrid[i0:i1, j0:j1].astype(f32); u -= x; v -= y; q = np.hypot(u, v); w = np.clip(1 - q / r, 0, 1) ** 2; g = w * (np.exp(-q / (r * .13)) * .55 + .7 * np.exp(-np.abs(v) / .9) * np.exp(-np.abs(u) / (r * .30)) + .7 * np.exp(-np.abs(u) / .9) * np.exp(-np.abs(v) / (r * .30))); b[i0:i1, j0:j1] += g[..., None] * c
# ---- estrela que passa: (instante, x0, y0, x1, y1, duracao)
CAD = [(17., 1500, 90, 700, 330, 1.5), (52., 330, 160, 1180, 420, 1.7), (88., 1650, 250, 760, 610, 1.6)]
def cadente(b, u, x0, y0, x1, y1, f=1.):
    n = 46; c = .30
    for i in range(n):
        a, z = u - c * i / n, u - c * (i + 1) / n
        if z < 0 or a > 1: continue
        a = min(a, 1); s = (1 - i / n) ** 2.2 * f * np.sin(np.pi * np.clip(u / (1 + c), 0, 1)) ** .5; P = lambda q: (int((x0 + (x1 - x0) * q) * 16), int((y0 + (y1 - y0) * q - 26 * np.sin(np.pi * q)) * 16)); cv2.line(b, P(a), P(z), tuple(float(v) for v in f32([1, .97, .90]) * 1.7 * s), 3 if i < 6 else 2 if i < 18 else 1, cv2.LINE_AA, 4)
def ceu(t, k=1., linhas=1.):
    """k = 1: mascara inteira"""
    mx = lambda m: 1 - (1 - m) * k; dx = (t * CV / 2) % _w; i = int(dx); n = cv2.warpAffine(NEB[:, i:i + W // 2 + 3], f32([[1, 0, -(dx - i)], [0, 1, 0]]), (W // 2, _h)); o = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR) * mx(MASC); b = np.zeros((H, W, 3), f32)
    for L in CAM:
        for x, y, r, br, c, tw, ph in L['e']:
            X = (x - L['v'] * t) % L['tile'] - 30
            if X < W + 10: ponto(b, X, y, r, c * br * (.80 + .20 * np.sin(TAU * tw * t / T + ph)))
    for x0, y0, e, P, A in CON.values():
        X = (x0 - CV * t + 300) % TW - 300; V = SU(X, 60, 430) * (1 - SU(X, 1450, 1830)) * linhas; Q = [(X + a * e, y0 + c * e, r) for a, c, r in P]
        if X > W + 260: continue
        if V > .01:
            ln = np.zeros((H, W), f32)
            for i, (a, z) in enumerate(A): u = np.clip(V * 1.6 - i * .05, 0, 1); a, z = np.array(Q[a][:2]), np.array(Q[z][:2]); d = z - a; m = a + d * .5; q0, q1 = m - d * .5 * u * .88, m + d * .5 * u * .88; cv2.line(ln, tuple(int(v * 16) for v in q0), tuple(int(v * 16) for v in q1), 1., 2, cv2.LINE_AA, 4)
            b += (ln * .42 * V)[..., None] * f32([.80, .88, 1.1])
        for i, (x, y, r) in enumerate(Q): c = f32([1.05, 1.0, .95]) if i % 3 else f32([.85, .95, 1.15]); s = 1 + .10 * np.sin(TAU * (9 + i) * t / T + i); ponto(b, x, y, r * .78, c * 1.35 * s); halo(b, x, y, r * 13, c * .55 * s)
    if linhas > .5:
        for t0, *q, d in CAD:
            u = (t - t0) / d
            if 0 < u < 1.3: cadente(b, u, *q)
    return o, b * mx(PTO)
# ---- simbolo da igreja
_l = cv2.imread(AQ + '/../../../assets/logo-ipda-oficial.png', -1); LH = 336; _k = LH / _l.shape[0]; _l = cv2.resize(_l, (round(_l.shape[1] * _k), LH), interpolation=cv2.INTER_AREA).astype(f32) / 255; LX, LY = CX - _l.shape[1] // 2, CY - LH // 2
LM = np.zeros((H, W), f32); LC = np.zeros((H, W, 3), f32); LM[LY:LY + LH, LX:LX + _l.shape[1]] = _l[..., 3]; LC[LY:LY + LH, LX:LX + _l.shape[1]] = _l[..., 2::-1] ** 2.2; HAL = np.clip(G(LM, 60) * .55 + G(LM, 130) * .75, 0, 1) * np.clip(1 - np.hypot((xx - CX) / 760, (yy - CY) / 470), 0, 1) ** 1.2; BOR = np.clip(G(LM, 5) * 1.6 - LM, 0, 1); SOM = np.clip(G(LM, 34) * 1.3, 0, 1); RL = np.hypot(xx - CX, yy - CY)
def astro(f, giro=0.):
    """a estrela da vigilia (quatro pontas longas, quatro curtas)"""
    dx, dy = np.abs(xx - CX), np.abs(yy - CY); r = np.hypot(dx, dy) + 1e-3; e = max(f, .02); p = lambda a, b, L, l: np.clip(1 - a / (L * e), 0, 1) ** 1.6 * np.exp(-(b / (l * e * (np.clip(1 - a / (L * e), 0, 1) ** .8) + .35)) ** 2); d1, d2 = np.abs(dx + dy) / 1.4142, np.abs(dx - dy) / 1.4142; m = np.maximum.reduce([p(dy, dx, 230, 8.5), p(dx, dy, 150, 8.5), p(d1, d2, 74, 7), np.exp(-(r / (17 * e)) ** 2)])
    return (m * 1.5 + np.exp(-r / (46 * e)) * .75 * min(f, 1.6) + np.exp(-r / (170 * e)) * .16 * min(f, 1.6) + np.exp(-dy / (1.5)) * np.exp(-(dx / (520 * e)) ** 1.3) * .45 * min(f, 1.4))[..., None] * f32([1, .87, .64])
_dz = np.random.default_rng(3).uniform(-.5, .5, (H, W, 1)).astype(f32)
def fecha(o): p = o.max(2, keepdims=True); q = np.where(p > .85, .85 + .15 * (1 - np.exp(-(p - .85) / .5)), p); o = o * q / np.maximum(p, 1e-4); o = o + np.maximum(q * f32([1, .95, .84]) - o, 0) * np.clip((p - 1.) / 2.5, 0, .9); v = np.clip(o, 0, 1) ** (1 / 2.2) * 255; return np.clip(v + _dz * (v > .6) + .5, 0, 255).astype(np.uint8)
def compor(t, k=1., lg=1., vida=1., est=0., linhas=1., aceso=0.):
    o, b = ceu(t % T, k, linhas); o = (o * (1 - .55 * SOM * lg)[..., None] + b * (1 - .85 * SOM * lg)[..., None]) * vida; pas = sum(np.exp(-((t - (t0 + d * .8)) / 1.1) ** 2) for t0, *_, d in CAD) if linhas > .5 else 0; ar = .5 + .5 * np.sin(TAU * 10 * t / T)
    if lg > 0:
        gl = lg * (.17 + .035 * ar + .16 * pas) + aceso * .9; o = o + (HAL * gl * .55)[..., None] * f32([1, .80, .52]) + (BOR * (gl * .75))[..., None] * f32([1, .88, .66]); al = (LM * lg)[..., None]; o = o * (1 - al) + (LC * (1 - min(aceso, 1)) + f32([1.6, 1.4, 1.05]) * min(aceso, 1)) * al
    if est > .01: o = o + astro(est)
    return fecha(o)
def tela(s):
    if s >= 0: return compor(s)
    a = s + DUR; est = .10 * SU(a, .3, 1.2) + 1.0 * SU(a, 1.0, 3.2) + .85 * np.exp(-((a - 4.55) / .42) ** 2) - 1.10 * SU(a, 4.6, 6.0); lg = SU(a, 4.1, 4.75); aceso = lg * (1 - SU(a, 4.6, 6.6)) * 1.25; return compor(s, SU(a, 5.4, 9.2), lg, SU(a, 1.4, 5.), max(est, 0), SU(a, 6.5, 9.5), aceso)
def _b(s): return tela(s).tobytes()
if __name__ == '__main__':
    if sys.argv[1] == 'quadro':
        for s, n in zip(sys.argv[2::2], sys.argv[3::2]): cv2.imwrite(n, tela(float(s))[..., ::-1])
    else:
        from multiprocessing import Pool
        ts = [-DUR + (i) / 60 for i in range(600)] if sys.argv[2] == 'abertura' else [i / 60 for i in range(int(T * 60))]
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-g', '240', '-video_track_timescale', '15360', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', sys.argv[3]], stdin=subprocess.PIPE)
        with Pool(4) as p:
            for i, b in enumerate(p.imap(_b, ts, chunksize=4)):
                ff.stdin.write(b)
                if i % 600 == 0: print(i, flush=True)
        ff.stdin.close(); ff.wait(); print('ok')
