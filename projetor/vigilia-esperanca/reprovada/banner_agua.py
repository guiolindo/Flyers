"""Projetor animado "Vigilia da Esperanca" (31/12/2026, 22h). Conceito: a virada como luz nascendo na noite.
A palavra ESPERANCA nasce da agua junto com o sol (layout proprio: o Guilherme pediu para NAO copiar o flyer).
Noite sobre a agua, fogos dourados simulados (velocidade, arrasto e gravidade) que refletem na agua e acendem o metal do titulo, amanhecer no horizonte.
Tudo e funcao do tempo: o loop (T s) fecha sem emenda e a abertura (9 s) termina exatamente no quadro 0 do loop.
Vai projetado em PAREDE BRANCA com luz no salao: preto vira cinza, entao letra e fogo tem de ser claros e grossos (conferir com "parede").
uso: banner.py parede <png> <png_simulado> | quadro <t> <png> | video intro|loop <mp4>      (t negativo = abertura)"""
import os, sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); RZ = os.path.dirname(os.path.dirname(AQ)); W, H, FPS, T, ABRE, HZ = 1920, 1080, 30, 48., 9., 652
cv2.setNumThreads(1); f32 = np.float32; yy, xx = np.mgrid[0:H, 0:W].astype(f32)
r_ = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def G(a, s):
    if s < 7: return cv2.GaussianBlur(a, (0, 0), s)
    e = int(s / 3.2); h, w = a.shape[:2]; return cv2.resize(cv2.GaussianBlur(cv2.resize(a, (w // e, h // e), interpolation=cv2.INTER_AREA), (0, 0), s / e), (w, h), interpolation=cv2.INTER_CUBIC)
OURO, CLARO, AMBAR, CHAMP = f32([1, .62, .20]), f32([1, .86, .60]), f32([1, .46, .10]), f32([1, .78, .50])
FOGOS = False                                  # Guilherme (27/12): fogos chamam atencao demais no projetor durante o culto
# ---------------------------------------------------------------- letras
F = lambda n, t: ImageFont.truetype(f'{AQ}/fontes/{n}.ttf', t); SS = 2
def peso(f, w): f.set_variation_by_axes([w]); return f
def linha(partes, cx, base, track=0, x0=None):
    """partes: [(texto, fonte, dy)] em 2x; devolve mascara W x H"""
    im = Image.new('L', (W * SS, H * SS)); d = ImageDraw.Draw(im); L = sum(sum(d.textlength(c, font=f) + track * SS for c in t) for t, f, _ in partes) - track * SS; x = (x0 * SS if x0 is not None else cx * SS - L / 2); X = []
    for t, f, dy in partes:
        for c in t: d.text((x, (base + dy) * SS), c, font=f, fill=255, anchor='ls'); X.append(x / SS); x += d.textlength(c, font=f) + track * SS
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(f32) / 255, X, x / SS
def titulo():
    c = peso(F('Cinzel', 246 * SS), 900); im = Image.new('L', (W * SS, H * SS)); d = ImageDraw.Draw(im); kern = {1: 2, 2: 4, 5: -14, 6: 0, 7: 2, 8: -16}; tr = 9; P = 'ESPERANÇA'; L = sum(d.textlength(k, font=c) / SS + tr + kern.get(i, 0) for i, k in enumerate(P)) - tr; x = 960 - L / 2; X = []
    for i, k in enumerate(P): x += kern.get(i, 0); d.text((x * SS, (HZ + 5) * SS), k, font=c, fill=255, anchor='ls'); X.append(x); x += d.textlength(k, font=c) / SS + tr
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(f32) / 255, X, x
TIT, TX, TF = titulo(); print('titulo', [round(i) for i in TX], round(TF), file=sys.stderr) if __name__ == '__main__' else 0
SCR, SX, SF = linha([('VIGÍLIA DA', peso(F('Cinzel', 104 * SS), 900), 0)], 960, 402, 16); ARC = np.zeros_like(SCR); SUB = np.zeros_like(SCR)
mo = lambda s, w: peso(ImageFont.truetype('/root/.local/share/fonts/Montserrat[wght].ttf', s * SS), w)
INFO = [linha(p, 960, 884, 5)[0] for p in ([('31 DE DEZEMBRO  ·  22H', mo(54, 800), 0)], [('PRELETOR  ', mo(40, 700), 0), ('PB. CARLOS ALEXANDRE', mo(54, 800), 0)], [('DIRIGENTE  ', mo(40, 700), 0), ('PR. JOSÉ MARCOS', mo(54, 800), 0)])]
lg = Image.open(f'{RZ}/assets/logo-ipda-oficial.png').convert('RGBA'); lh = 142; lg = np.asarray(lg.resize((round(lg.width * lh / lg.height), lh), Image.LANCZOS)).astype(f32) / 255; LX, LY = 960 - lg.shape[1] // 2, 914
def relevo(m, b):
    d = cv2.distanceTransform((m > .5).astype(np.uint8), 2, 5); h = np.sqrt(np.clip(1 - (1 - np.clip(d / b, 0, 1)) ** 2, 0, 1)).astype(f32); h = cv2.GaussianBlur(h, (0, 0), 1.3) * b * .55; nx, ny = -cv2.Sobel(h, 5, 1, 0) / 8 * 2, -cv2.Sobel(h, 5, 0, 1) / 8 * 2; l = np.sqrt(nx ** 2 + ny ** 2 + 1); return nx / l, ny / l, 1 / l
MET = np.maximum(np.maximum(TIT, SCR), ARC); ys, ye = 298, HZ + 76; q = np.s_[ys:ye]; n1, n2 = relevo(TIT, 13), relevo(np.maximum(SCR, ARC), 4); sel = (np.maximum(SCR, ARC) > TIT)[..., None]; NRM = np.where(sel, np.dstack(n2), np.dstack(n1)).astype(f32)[q]
RAMP = np.array([[0, .10, .035, .004], [.22, .36, .15, .022], [.38, 1.0, .60, .13], [.50, 1.45, .98, .30], [.68, 1.7, 1.38, .70], [.80, .95, .58, .15], [1, .55, .26, .04]], f32); mt = np.random.default_rng(3).normal(0, 1, (ye - ys, W)).astype(f32); GRAO = cv2.GaussianBlur(mt, (0, 0), 1.) * .035 + cv2.GaussianBlur(cv2.resize(mt, (W, ye - ys)), (0, 0), sigmaX=60, sigmaY=.8) * .25
SB1, SB2 = .80 * np.clip(G(TIT, 9) * 2.4, 0, 1), .72 * np.clip(G(SCR, 26) * 3.4, 0, 1)
def sombra(t): return np.clip(1 - SB1 * (1. if t >= 0 else float(r_(t, -3.7, -2.9))) - SB2 * (1. if t >= 0 else float(r_(t, -3.8, -2.6))), .07, 1)[..., None]
def metal(t, flashes):
    """ouro: reflexo do ceu (rampa) + duas luzes passando + clarao dos fogos vindo do lado certo"""
    nx, ny, nz = NRM[..., 0], NRM[..., 1], NRM[..., 2]; X, Y = xx[q], yy[q]; v = .475 - .46 * ny + .10 * nx + GRAO + .05 * np.sin(X / 210 + 2 * np.pi * t / 16) - .13 * np.sin((Y - 478) / 175 * np.pi * 1.15) * (Y > 438)
    c = np.dstack([np.interp(v, RAMP[:, 0], RAMP[:, i]) for i in (1, 2, 3)]).astype(f32)
    for per, off, w, f in ((24, 6., 170, .9),):
        s = ((t - off) % per) / 5.; s = -.25 + 1.5 * s
        if s < 1.3: d = (X + .45 * (Y - 558) - s * W) / w; c += (np.exp(-(d - 1.6 * nx) ** 2) * f * (.35 + .65 * nz))[..., None] * CLARO
    c += (np.exp(-((X - 960) / 560) ** 2) * np.clip(-nz * 0 + (1 - nz) * 2.2, 0, 1) * .55)[..., None] * CLARO        # sol atras: a quina das letras do meio acende
    for bx, by, f, col in flashes:
        dx, dy = bx - X, by - Y; l = np.sqrt(dx * dx + dy * dy + 260 ** 2); c += (np.clip((nx * dx + ny * dy + nz * 260) / l, 0, 1) ** 2 * f * .5 * np.exp(-l / 900))[..., None] * col
    return np.where(sel[q], c * 0 + f32([1.5, 1.38, 1.12]) * (.86 + .14 * nz[..., None]), c)
# ---------------------------------------------------------------- fogos
g = np.random.default_rng(2027)
def esfera(n, g): z = g.uniform(-1, 1, n); a = g.uniform(0, 2 * np.pi, n); r = np.sqrt(1 - z * z); return np.c_[r * np.cos(a), r * np.sin(a)].astype(f32)
def fogo(t0, x, y, tipo, esc, cor, sem):
    g = np.random.default_rng(sem); n = {'chorao': 170, 'peonia': 210, 'anel': 90}[tipo]; d = esfera(n, g) if tipo != 'anel' else np.c_[np.cos(a := np.linspace(0, 2 * np.pi, n)), np.sin(a) * .42].astype(f32); d *= g.normal(1, .06 if tipo != 'chorao' else .11, (n, 1))
    return dict(t0=t0, x=x, y=y, tipo=tipo, d=d, v=esc * {'chorao': 520, 'peonia': 640, 'anel': 520}[tipo], k={'chorao': 1.55, 'peonia': 2.1, 'anel': 2.2}[tipo], g={'chorao': 78, 'peonia': 46, 'anel': 40}[tipo], vida={'chorao': 4.3, 'peonia': 2.6, 'anel': 2.4}[tipo] * g.uniform(.9, 1.08), cor=f32(cor), ph=g.uniform(0, 6.28, n), dx=g.uniform(-60, 60), vi=g.uniform(.75, 1.12, n).astype(f32))
SOBE = 1.25
def agenda():
    E, i = [], 0
    #        estouro, x, y, tipo, escala
    S = [(2.2, 380, 230, 'chorao', 1.), (3.6, 1560, 170, 'peonia', .85), (6.2, 1640, 270, 'chorao', 1.), (9.0, 300, 170, 'peonia', .8), (10.1, 640, 120, 'anel', .6), (12.6, 1420, 150, 'chorao', .95), (15.4, 330, 260, 'chorao', 1.1), (17.2, 1650, 190, 'peonia', .9), (18., 1300, 110, 'peonia', .55),
         (21., 270, 220, 'chorao', .95), (21.9, 1680, 230, 'chorao', 1.), (22.8, 600, 140, 'peonia', .75), (23.6, 1330, 130, 'peonia', .75), (24.6, 960, 190, 'chorao', 1.05), (28.6, 1580, 250, 'anel', .8), (30.4, 420, 190, 'peonia', .9), (32.8, 1500, 180, 'chorao', 1.05), (35.6, 330, 250, 'chorao', 1.), (37., 760, 120, 'peonia', .55), (39.2, 1640, 230, 'peonia', .95), (45.6, 1540, 210, 'chorao', .95), (46.8, 360, 190, 'peonia', .85)]
    for t, x, y, k, e in S: i += 1; E.append(fogo(t, x, y, k, e, [OURO, CLARO, CHAMP, AMBAR * .9 + CLARO * .1][(i * 7) % 4], 100 + i))
    return E
AG = agenda(); HEROI = fogo(-7.3, 960, 250, 'chorao', 1.5, CHAMP, 9); HEROI['d'] = esfera(330, np.random.default_rng(5)); HEROI['ph'] = np.random.default_rng(6).uniform(0, 6.28, 330); HEROI['vi'] = np.ones(330, f32); HEROI['vida'] = 5.; HEROI['dx'] = 0
def ativos(t):
    if not FOGOS: return
    for e in AG:
        a = t - e['t0'] if t < 0 else (t - e['t0'] + SOBE) % T - SOBE
        if t < 0: a = t + T - e['t0']; a = a if e['t0'] - T - SOBE > -4.6 else 99
        if -SOBE < a < e['vida']: yield e, a
    if t < 0 and -SOBE < t - HEROI['t0'] < HEROI['vida']: yield HEROI, t - HEROI['t0']
def ponta(buf, x, y, c):
    k = (x > 0) & (x < W - 2) & (y > 0) & (y < H - 2); x, y, c = x[k], y[k], c[k]; i, j = x.astype(int), y.astype(int); u, v = x - i, y - j
    for a, b, w in ((0, 0, (1 - u) * (1 - v)), (1, 0, u * (1 - v)), (0, 1, (1 - u) * v), (1, 1, u * v)):
        id_ = (j + b) * W + i + a
        for q in range(3): buf[..., q] += np.bincount(id_, w * c[:, q], W * H).reshape(H, W)
def fogos(t):
    b = np.zeros((H, W, 3), np.float64); fl = []
    for e, a in ativos(t):
        if a < 0:                                                                                      # subindo: rastro que falha
            u = np.linspace(0, 1, 150); s = (a + SOBE) / SOBE - u * .30; k = s > 0; s = s[k]; p = 1 - (1 - s) ** 2; y = HZ - 6 - (HZ - 6 - e['y']) * p; x = e['x'] + e['dx'] * (1 - p); br = (1 - u[k]) ** 2 * (.35 + .65 * np.abs(np.sin(u[k] * 37 + a * 60))) * (1 - r_(a, -.18, 0) * .8); ponta(b, x, y, br[:, None] * CLARO * .9); continue
        S = {'chorao': 96, 'peonia': 46, 'anel': 40}[e['tipo']]; dt = {'chorao': .012, 'peonia': .0062, 'anel': .007}[e['tipo']]; dt = dt * float(np.clip(.22 + a * .9, .22, 1)); ts = a - np.arange(S) * dt; ts = ts[ts > 0]
        if not len(ts): continue
        z = (1 - np.exp(-e['k'] * ts)) / e['k']; gy = e['g'] * (ts - z) / 1.; X = e['x'] + e['d'][:, :1] * e['v'] * z; Y = e['y'] + e['d'][:, 1:] * e['v'] * z + gy
        vd = e['vida'] * e['vi'][:, None]; f = (1 - r_(ts, .35, 1.) * 0) * (1 - r_(ts / vd, .45, 1.)); cint = 1 if e['tipo'] != 'chorao' else .55 + .45 * np.sin(e['ph'][:, None] + ts * 23) ; tail = np.exp(-np.arange(len(ts)) / (S * .36)); I = f * cint * tail * (1.5 * np.exp(-a * 1.3) + .52)
        q = r_(ts / vd, .0, .6)[..., None]; C = e['cor'] * (1 - .55 * q) + AMBAR * .55 * q; C = C + (np.exp(-ts * 7))[..., None] * f32([.6, .7, .8]); C = np.broadcast_to(C, I.shape + (3,)); ponta(b, X.ravel(), Y.ravel(), (I[..., None] * C).reshape(-1, 3).astype(f32)); fl.append((e['x'], e['y'], float(np.exp(-a * 2.6) * r_(a, -.02, .05) * (e['v'] / 520)), e['cor']))
    b = b.astype(f32); b = b * .5 + G(b, 1.5) * 4.6 + G(b, 5) * 2.4 + G(b, 24) * 1.7; return b, fl
# ---------------------------------------------------------------- ceu, horizonte, agua
ga = np.random.default_rng(12); NE = 230; EX, EY = ga.uniform(0, W, NE).astype(f32), (ga.uniform(0, 1, NE) ** 1.25 * (HZ - 70)).astype(f32); EB, EP, EV = ga.uniform(0, 1, NE) ** 5 * 1.6 + .10, ga.uniform(0, 6.28, NE), ga.integers(5, 26, NE)
xs = np.arange(W); mor = lambda a, b, c, s: (a + b * np.sin(xs / 310 + s) + c * np.sin(xs / 127 + s * 2.1) + 3 * np.sin(xs / 41 + s)).astype(f32); M1, M2 = mor(34, 15, 7, 1.2), mor(16, 7, 5, 4.)
SERRA1, SERRA2 = r_(yy, (HZ - M1) - 1.2, (HZ - M1) + 1.2) * (yy < HZ), r_(yy, (HZ - M2) - 1.2, (HZ - M2) + 1.2) * (yy < HZ)
NC = 190; CX = np.concatenate([ga.normal(300, 210, NC // 2), ga.normal(1610, 230, NC // 2)]).clip(3, W - 4).astype(f32); CY = (HZ - 2 - ga.uniform(0, .75, NC) * M2[CX.astype(int)]).astype(f32); CB = ga.uniform(.15, 1., NC) ** 2; CP = ga.uniform(0, 6.28, NC); CC = np.where(ga.uniform(0, 1, NC)[:, None] < .8, CHAMP, f32([.8, .9, 1]))
ANG = np.arctan2(HZ + 30 - yy, xx - 960); DIST = np.hypot((xx - 960) / 1.5, HZ - yy)
NP = 80; PX, PY, PV, PR, PF = ga.uniform(0, W, NP), ga.uniform(0, HZ + 200, NP), ga.integers(1, 3, NP), ga.uniform(.5, 1, NP) ** 2 * 3.4, ga.uniform(0, 6.28, NP)
def ceu(t, ab):
    w = 2 * np.pi / T; s = np.zeros((H, W, 3), f32); h = (HZ - yy) / HZ; s += (np.clip(1 - h, 0, 1) ** 1.5 * .085)[..., None] * f32([.10, .26, 1.]); resp = 1 + .10 * np.sin(w * 3 * t) + .05 * np.sin(w * 7 * t)
    s += (np.exp(-(((xx - 960) / 980) ** 2 + ((HZ - yy) / 120) ** 2)) * .50 * resp * ab)[..., None] * OURO + (np.exp(-(((xx - 960) / 430) ** 2 + ((HZ - yy) / 60) ** 2)) * 1.05 * resp * ab)[..., None] * f32([1, .72, .38]) + (np.exp(-(((xx - 960) / 1500) ** 2 + ((HZ - yy) / 250) ** 2)) * .035 * ab)[..., None] * AMBAR
    ra = .5 + .25 * np.sin(ANG * 17 + w * 2 * t) + .25 * np.sin(ANG * 29 - w * 3 * t + 1); s += (np.clip(ra, 0, 1) ** 2.2 * np.exp(-DIST / 360) * .32 * ab)[..., None] * f32([1, .60, .27])                 # raios do amanhecer
    b = np.zeros((H, W, 3), np.float64); br = EB * (.62 + .38 * np.sin(EP + w * EV * t)) * np.clip((HZ - EY) / 330, 0, 1); ponta(b, EX, EY, (br[:, None] * f32([.95, .96, 1])).astype(f32)); s += (G(b.astype(f32), 1.2) * 4.2); return s
def poeira(t):
    w = 2 * np.pi / T; b = np.zeros((H, W, 3), np.float64); y = (PY - t / T * PV * (HZ + 260)) % (HZ + 260) - 40; x = (PX + 26 * np.sin(w * 3 * t + PF)) % W; f = np.clip(y / 160, 0, 1) * (.45 + .55 * np.sin(w * 6 * t + PF * 3)) ; ponta(b, x, y, (np.clip(f, 0, 1) * PR)[:, None] * CHAMP * 1.3); b = b.astype(f32); return G(b, 1.9) * 7 + G(b, 7) * 9
CDX = TX[7] + 100; wy = np.clip(yy[HZ:] - HZ, 0, None); wx = xx[HZ:]
def agua(s, t):
    w = 2 * np.pi / T; p = 1 / (1 + wy / 34); a = np.sin(wx * .020 * (p + .25) * 2.2 + wy * .33 * (p + .12) * 2.4 + w * 22 * t) + .7 * np.sin(-wx * .034 * (p + .2) * 2 + wy * .52 * (p + .12) * 2 - w * 31 * t + 2) + .5 * np.sin(wx * .011 + wy * .9 * (p + .1) * 1.6 + w * 43 * t + 4)
    ds = np.hypot(wx - CDX, (wy - 52) * 3.1); a = a + 2.4 * np.sin(ds * .105 - w * 40 * t) * np.exp(-ds / 95) * r_(ds, 16, 40) * (1. if t >= 0 else float(r_(t, -3.1, -2.3)))                 # a cedilha toca a agua: aneis
    mx = wx + a * (1.2 + wy * .036); my = HZ - 2 - wy * (1.18 + wy * .0014) + a * (.9 + wy * .050); r = cv2.remap(s, mx.astype(f32), np.clip(my, 0, HZ - 1).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); r = cv2.GaussianBlur(r, (0, 0), sigmaX=2.2, sigmaY=1.1); br = np.clip(.62 + .30 * a, .12, 1.5) * (.68 * np.exp(-wy / 120) + .02); return r * br[..., None] * f32([.96, .95, 1.02])
LUGAR = np.clip(1 - .72 * np.exp(-((xx - 960) / 560) ** 4 - ((yy - 878) / 46) ** 4) - .55 * np.exp(-((xx - 960) / 150) ** 4 - ((yy - (LY + lh / 2)) / 90) ** 4), .2, 1)[HZ:, :, None]
def quadro(t):
    SOMBRA = sombra(t); ab = 1. if t >= 0 else .06 + .94 * float(r_(t, -6.6, -2.2)); en = 1. if t >= 0 else float(r_(t, -9, -7.8)); s = ceu(t, ab); fg, fl = fogos(t)
    cl = sum(f * r_(1 - np.hypot(xx - x, yy - y) / 900, 0, 1)[..., None] * c for x, y, f, c in fl) if fl else 0; s = s + cl * .030                                     # clarao na nevoa
    s = s * (1 - SERRA1[..., None] * .96) + (SERRA1 * .0035 * ab)[..., None] * CHAMP; fz = fg * (1 - SERRA1[..., None]) * (.25 + .75 * SOMBRA) ; s = s * SOMBRA + fz; s = s * (1 - SERRA2[..., None] * .97)
    b = np.zeros((H, W, 3), np.float64); w = 2 * np.pi / T; ponta(b, CX, CY, (0 * CB * (.8 + .2 * np.sin(CP + w * 20 * t)))[:, None] * CC * 1.7); b = b.astype(f32); s += G(b, .9) * 2 + G(b, 5) * 1.6
    # titulo
    X, Y = xx[q], yy[q]; m = metal(t, fl); at, asc, aar = TIT[q], SCR[q], ARC[q]; ga_ = 0
    if t < 0:                                                                                          # o titulo nasce da agua como o sol; depois "VIGILIA DA" acende letra a letra
        sobe = int(round(262 * (1 - float(r_(t, -6.3, -2.9)) ** .85))); tt = np.zeros_like(TIT[q]); n_ = HZ - ys; tt[sobe:n_] = TIT[ys:HZ][:n_ - sobe] if sobe < n_ else 0; mm = m.copy(); mm[sobe:n_] = m[:n_ - sobe] if sobe < n_ else 0
        ced = float(r_(t, -3.1, -2.7)); tt[n_:] = TIT[HZ:ye] * ced; br = np.exp(-(HZ - Y) / 60) * np.exp(-max(t + 3.2, 0) * 1.6) * r_(t, -6.4, -5.6); at = tt; m = np.where(Y[..., None] > 413, mm, m) + br[..., None] * CLARO * 1.3
        px = SX[0] - 40 + (t + 3.9) / 1.5 * (SF - SX[0] + 160); asc = asc * r_(px - X, 0, 90); m = m + (np.exp(-((px - X - 50) / 46) ** 2) * (asc > 0))[..., None] * CLARO * 1.8
    al = np.maximum(np.maximum(at, asc), aar)[..., None]; tl = np.zeros((H, W, 3), f32); tl[q] = m * al; halo = G(tl, 70) * .13; s = s + halo * (1 - .0); A = np.zeros((H, W, 1), f32); A[q] = al; so_t = A * (yy > 428)[..., None]; refl = G(s * (1 - .55 * so_t) + tl * .17 * (yy > 428)[..., None], 2.5); s = s * (1 - A) + tl
    po = poeira(t) * en * SOMBRA ** 1.5; s += po; refl += po
    wa = agua(refl, t); s[HZ:] = wa * LUGAR; s[HZ - 1:HZ + 2] += (np.exp(-((xx[HZ - 1:HZ + 2] - 960) / 620) ** 2) * .30 * ab)[..., None] * CHAMP * (1 - A[HZ - 1:HZ + 2])
    s[HZ:ye] = s[HZ:ye] * (1 - A[HZ:ye]) + tl[HZ:ye]
    u = t % 16 if t >= 0 else 0.; vis = [1 - r_(u, 7.2, 7.8) + r_(u, 15.4, 16.), r_(u, 7.8, 8.4) * (1 - r_(u, 11.2, 11.8)), r_(u, 11.8, 12.4) * (1 - r_(u, 14.8, 15.4))]; vI = 1. if t >= 0 else float(r_(t, -2.3, -1.3))
    for i, v in zip(INFO, vis):
        v = float(v) * vI
        if v > .002: s = s * (1 - i[..., None] * v) + (i * v)[..., None] * f32([1.6, 1.55, 1.42])
    vL = 1. if t >= 0 else float(r_(t, -1.9, -.8)); reg = s[LY:LY + lh, LX:LX + lg.shape[1]]; a = lg[..., 3:] * vL; reg[:] = reg * (1 - a) + (lg[..., :3] ** 2.2) * a * 1.5
    s = s * en; s = np.where(s > .6, .6 + .4 * (1 - np.exp(-(s - .6) / .55)), s); o = np.clip(s, 0, 1) ** (1 / 2.2); lu = (o * f32([.25, .60, .15])).sum(2, keepdims=True); c = np.clip(lu + (o - lu) * 1.30, 0, 1); c = c + .42 * (c * c * (3 - 2 * c) - c); fx = np.zeros((H, W, 1), f32); fx[LY:LY + lh, LX:LX + lg.shape[1]] = lg[..., 3:] * vL; o = c * (1 - fx) + o * fx; o = o + np.random.default_rng(int(t * 1000) & 0xffff).normal(0, .0042, (H, W, 1)).astype(f32); return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)
def _q(t): return quadro(t).tobytes()
if __name__ == '__main__':
    if sys.argv[1] == 'parede':                                          # simula: preto do projetor + luz do salao na parede branca, e perda de foco
        a = (np.asarray(Image.open(sys.argv[2]).convert('RGB')) / 255.) ** 2.2; a = cv2.GaussianBlur(a, (0, 0), 1.6); a = (a * .72 + .13 * f32([1, .97, .92])); Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(sys.argv[3])
    elif sys.argv[1] == 'quadro':
        for t, p in zip(sys.argv[2::2], sys.argv[3::2]): Image.fromarray(quadro(float(t))).save(p)
    else:
        from multiprocessing import Pool
        qual, sai = sys.argv[2:4]; n = int((ABRE if qual == 'intro' else T) * FPS); ts = [(-ABRE + i / FPS) if qual == 'intro' else i / FPS for i in range(n)]
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', sai], stdin=subprocess.PIPE)
        with Pool(4) as pool:
            for i, b in enumerate(pool.imap(_q, ts, chunksize=4)):
                p.stdin.write(b)
                if i % 60 == 0: print(i, n, flush=True)
        p.stdin.close(); p.wait(); print('ok', sai)
