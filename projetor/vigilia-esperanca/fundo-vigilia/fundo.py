"""Fundo que fica o culto todo: a tela da Vigilia da Esperanca, com as estrelas passando atras e, de vez em quando, a estrela grande.
Abertura (12 s): a estrela aparece, vira o simbolo da igreja, o simbolo diminui e vai para o lugar dele; o nome acende.
uso: fundo.py quadro <s> <png> ... (s<0: abertura de -12 a 0; s>=0: laco de 96 s) | video <pasta>"""
import sys, os, subprocess, numpy as np, cv2, cena
f32 = np.float32; W, H, FPS, T, DUR = 1920, 1080, 30, 96., 12.; TAU = 2 * np.pi; cv2.setNumThreads(1); AQ = os.path.dirname(os.path.abspath(__file__)); cena.EST = []; yy, xx = np.mgrid[0:H, 0:W].astype(f32)
SU = lambda t, a, b: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(float(np.clip((t - a) / (b - a), 0, 1))); G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
A = cena.ALF.astype(f32); AA = A[..., None]; B = cena.borda(A); LG = cena.logo(); MT = np.maximum(A, LG)[..., None]; MON = cv2.resize(cena.MON[..., 0], (W, H)); _e = np.clip(np.minimum(np.minimum(xx, W - 1 - xx) / 210, np.minimum(yy, H - 1 - yy) / 120), 0, 1); VP = (np.clip(cena.VPT[..., 0], 0, 1) ** .42 * _e * _e * (3 - 2 * _e)).astype(f32)
# ---- estrelas que passam: 3 profundidades, voltas inteiras em T
COR = f32([[.74, .85, 1.12], [.96, .98, 1.05], [1.08, .93, .76]])
def cam(n, tile, r0, r1, b0, k): r = np.random.default_rng(k); return tile, [(r.uniform(0, tile), r.uniform(0, H), r0 + (r1 - r0) * r.random() ** 3, b0 + (1.15 - b0) * r.random() ** 2.5, COR[r.choice(3, p=[.42, .4, .18])], int(r.integers(6, 40)), r.uniform(0, 9)) for _ in range(n)]
CAM = [cam(620, 2112, .62, .95, .30, 1), cam(210, 2880, .95, 1.6, .38, 2), cam(46, 3840, 1.7, 2.7, .62, 3)]
def estrelas(q, t, k=1., forca=1., livre=None):
    """soma as estrelas no quadro pronto (uint8), so onde ha ceu"""
    for c, (tile, E) in enumerate(CAM):
        v = tile / T
        for x, y, r, br, co, tw, ph in E:
            X = (x - v * t) % tile - 40; a = br * forca * (1 + .55 * k) * (.80 + .20 * np.sin(TAU * tw * t / T + ph)); R = int(r * 3 + 2) if c < 2 else 26; ix, iy = int(X), int(y)
            if not (R < ix < W - R - 1 and R < iy < H - R - 1): continue
            m = OCU[iy, ix] * (1 - k + k * VP[iy, ix]) if livre is None else livre[iy, ix] * (1 - k + k * VP[iy, ix])
            if c < 2 and m * a < .012: continue
            d = np.arange(-R, R + 1); gx, gy = d - (X - ix), d - (y - iy); s = np.s_[iy - R:iy + R + 1, ix - R:ix + R + 1]; g = np.exp(-gy * gy / (2 * r * r))[:, None] * np.exp(-gx * gx / (2 * r * r))[None]
            if c == 2: g = g + .38 * (np.exp(-np.abs(gy) / .8)[:, None] * np.exp(-np.abs(gx) / 7.)[None] + np.exp(-np.abs(gy) / 7.)[:, None] * np.exp(-np.abs(gx) / .8)[None]) * np.clip(1 - np.hypot(gx[None], gy[:, None]) / R, 0, 1)
            l = (OCU if livre is None else livre)[s] * (1 - k + k * VP[s]); b = q[s].astype(f32) / 255; q[s] = np.clip((b ** 2.2 + (g * l * a)[..., None] * co) ** (1 / 2.2) * 255 + .5, 0, 255)
    return q
_sm = np.clip(cena.VPT[..., 0], 0, 1); VS = (_sm * _sm * (3 - 2 * _sm) * _e * _e * (3 - 2 * _e)).astype(f32); OCU = ((1 - cv2.dilate(np.maximum(A, LG), np.ones((3, 3)))) * np.clip((MON - .06) / .94, 0, 1)).astype(f32)
def astro(cx, cy, f, largo=1.):
    """a estrela grande: quatro pontas longas e quatro curtas"""
    dx, dy = np.abs(xx - cx), np.abs(yy - cy); r = np.hypot(dx, dy) + 1e-3; e = max(f, .02); p = lambda a, b, L, l: np.clip(1 - a / (L * e), 0, 1) ** 1.6 * np.exp(-(b / (l * e * (np.clip(1 - a / (L * e), 0, 1) ** .8) + .35)) ** 2); d1, d2 = np.abs(dx + dy) / 1.4142, np.abs(dx - dy) / 1.4142; m = np.maximum.reduce([p(dy, dx, 230, 8.5), p(dx, dy, 150, 8.5), p(d1, d2, 74, 7), np.exp(-(r / (17 * e)) ** 2)])
    return ((m * 1.5 + np.exp(-r / (46 * e)) * .75 * min(f, 1.6) + np.exp(-r / (170 * e)) * .16 * min(f, 1.6) * largo + np.exp(-dy / 1.5) * np.exp(-(dx / (520 * e)) ** 1.3) * .45 * min(f, 1.4))[..., None] * f32([1, .87, .64])).astype(f32)
PAS = [(22., 9., (2080, 330), (-140, 760), 150), (68., 9., (-140, 300), (2060, 560), 120)]                                       # passadas da estrela grande: instante, duracao, de, para, curva
def passada(q, t):
    for t0, d, a, b, cv in PAS:
        u = (t - t0) / d
        if 0 < u < 1:
            x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - cv * np.sin(np.pi * u); s = astro(x, y, .86, 0.) * np.clip(1 - np.hypot(xx - x, yy - y) / 420, 0, 1)[..., None] ** 1.5 * 1.35 * (OCU * VS)[..., None] * float(np.sin(np.pi * u) ** .5); i = np.flatnonzero(s.max(2).ravel() > 2e-6); Q = q.reshape(-1, 3); Q[i] = np.clip(cv2.pow(cv2.pow(Q[i].astype(f32) / 255, 2.2) + s.reshape(-1, 3)[i], 1 / 2.2) * 255 + .5, 0, 255)
            hl = np.exp(-(((xx - x) / 260) ** 2 + ((yy - y) / 200) ** 2)) * (.10 * A + .85 * B) * float(np.sin(np.pi * u)); i = np.flatnonzero(hl.ravel() > 1e-4); Q[i] = np.clip(cv2.pow(cv2.pow(Q[i].astype(f32) / 255, 2.2) + hl.ravel()[i][:, None] * f32([1, .87, .60]) * .8, 1 / 2.2) * 255 + .5, 0, 255)      # ela acende a quina das letras por onde passa
    return q
def base(t): o = cena.LOGO + cena.fundo(t) * (1 - MT); o = o * (1 - AA) + cena.letras(t) * AA; o = cena.estrela(o, t, 1., A); return cena.fecha(o + cena.frente(t, A, B))
def laco(t, b=None): q = (base(t % 24) if b is None else b).copy(); return estrelas(passada(q, t), t)
# ---- simbolo em qualquer tamanho/lugar
_l = cv2.imread(AQ + '/../../../assets/logo-ipda-oficial.png', -1); _k = 520 / _l.shape[0]; _l = cv2.resize(_l, (round(_l.shape[1] * _k), 520), interpolation=cv2.INTER_AREA).astype(f32) / 255; _lc = np.dstack([_l[..., 2::-1] ** 2.2 * _l[..., 3:], _l[..., 3]]); ys, xs = np.where(LG > .5); LHF = ys.max() - ys.min() + 1; LYF = (ys.max() + ys.min()) / 2
def simbolo(cy, h): s = h / 520; src = cv2.GaussianBlur(_lc, (0, 0), max(.35 / s - .35, .01)) if s < .9 else _lc; M = f32([[s, 0, 960 - s * (_l.shape[1] - 1) / 2], [0, s, cy - s * 519 / 2]]); return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR)
RL = np.hypot((xx - cena.CX) * .8, yy - cena.CY)
def abertura(s):
    a = s + DUR; t = s % T; tb = s % 24; k = SU(a, 6.6, 11.); vd = SU(a, 6.4, 11.4); lz = SU(a, 7.8, 10.4); cx, cy = 960, 500; est = .10 * SU(a, .2, 1.) + .95 * SU(a, .9, 2.7) + .85 * np.exp(-((a - 3.85) / .40) ** 2) - 1.05 * SU(a, 3.9, 5.1); lg = SU(a, 3.4, 4.); ac = lg * (1 - SU(a, 3.9, 5.5)) * 1.25; mv = SU(a, 6., 8.4)
    hh = 350 + (LHF - 350) * mv; yc = cy + (LYF - cy) * mv; L = simbolo(yc, hh); al = np.clip(L[..., 3:], 0, 1) * lg; o = cena.fundo(tb, lz, max(vd, .001), k) if lz > .001 or vd > .001 else np.zeros((H, W, 3), f32); o = o * (1 - al)
    fr = 60 + 1300 * SU(a, 7.8, 10.8); m = np.clip((fr - RL) / 280, 0, 1) * (a > 7.7); m = (m * m * (3 - 2 * m)).astype(f32); Am = (A * m)[..., None]; o = o * (1 - Am) + cena.letras(tb) * Am; T_ = cena.letras(tb) * Am; q = SU(a, 8.2, 9.4) * (1 - SU(a, 9.6, 11.6)) * .30
    if q > .003: o = o + cv2.resize(G(cv2.resize(T_, (W // 8, H // 8), interpolation=cv2.INTER_AREA), 4), (W, H)) * q
    if al.max() > 0: hal = cv2.resize(G(cv2.resize(L[..., 3], (W // 8, H // 8), interpolation=cv2.INTER_AREA), 9), (W, H)) * lg; g = (.16 * (1 - mv) + 1. * min(ac, 1)); o = o + (hal * g)[..., None] * f32([1, .82, .56]) * (1 - al); cor = L[..., :3] / np.maximum(L[..., 3:], 1e-3); o = o * (1 - al) + (cor * (1 - min(ac, 1)) + f32([1.6, 1.4, 1.05]) * min(ac, 1)) * al
    o = cena.estrela(o, tb, SU(a, 8.6, 10.2), A * m) if a > 8.6 else o
    if est > .01: o = o + astro(cx, cy, est)
    if a > 9.: o = o + cena.frente(tb, A, B) * SU(a, 10.5, 11.5)
    q = cena.fecha(o, SU(a, 11.2, 12.), k); liv = (1 - cv2.dilate(np.maximum(A * m, al[..., 0]), np.ones((3, 3)))) * (1 - SU(a, 6.6, 9.) * (1 - np.clip((MON - .06) / .94, 0, 1))); return estrelas(q, t, k, SU(a, .8, 4.), liv.astype(f32))
def tela(s): return laco(s) if s >= 0 else abertura(s)
def _ff(sai): return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'fast', '-threads', '2', '-crf', '18', '-g', '90', '-video_track_timescale', '15360', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-f', 'mp4', sai], stdin=subprocess.PIPE)
def _bs(a): P, i = a; f = f'{P}/b{i:03d}.png'; os.path.exists(f) or cv2.imwrite(f, base(i / FPS)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])
def _pd(a):
    P, n, ini, fim = a; ff = _ff(f'{P}/{n}.mp4')
    for i in range(ini, fim): ff.stdin.write((laco(i / FPS, cv2.imread(f'{P}/b{i % 720:03d}.png')[..., ::-1]) if ini >= 0 else abertura(i / FPS)).tobytes())
    ff.stdin.close(); ff.wait()
if __name__ == '__main__':
    if sys.argv[1] == 'quadro':
        for s, n in zip(sys.argv[2::2], sys.argv[3::2]): cv2.imwrite(n, tela(float(s))[..., ::-1])
    else:
        from multiprocessing import Pool
        P = sys.argv[2]; os.makedirs(P, exist_ok=True)
        with Pool(4) as po: po.map(_pd, [(P, f'a{k}', -360 + 90 * k, -270 + 90 * k) for k in range(4)], chunksize=1); print('abertura', flush=True); po.map(_bs, [(P, i) for i in range(720)], chunksize=6); print('base', flush=True); po.map(_pd, [(P, f'l{k:02d}', 180 * k, 180 * k + 180) for k in range(16)], chunksize=1)
        for n, pre, q in (('abertura', 'a', 4), ('laco', 'l', 16)): open(f'{P}/{n}.txt', 'w').write(''.join(f"file '{pre}{k if pre == 'a' else format(k, '02d')}.mp4'\n" for k in range(q))); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{P}/{n}.txt', '-c', 'copy', '-movflags', '+faststart', f'{P}/{n}.mp4'], check=True)
        print('FUNDOOK')
