"""Contagem para 2027 (mesma cena da estrela): pecas e telas.   uso: pecas.py quadro <segundos que faltam> <png> [...]   (negativo = depois da virada)"""
import sys, numpy as np, cv2, cena
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080; f32 = np.float32; cv2.setNumThreads(1); CX, CY = cena.CX, cena.CY; yy, xx = np.mgrid[0:H, 0:W].astype(f32)
SU = lambda t, a, b: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(float(np.clip((t - a) / (b - a), 0, 1)))
def G(a, s): e = max(1, int(s / 3)); return cv2.GaussianBlur(a, (0, 0), s) if e == 1 else cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // e, H // e), interpolation=cv2.INTER_AREA), (0, 0), s / e), (W, H), interpolation=cv2.INTER_LINEAR)
def fonte(n, tam):
    f = ImageFont.truetype(dict(A='Anton-Regular.ttf', P='PlayfairDisplay-Italic.ttf')[n], tam)
    if n == 'P': f.set_variation_by_axes([900])
    return f
_c = {}
def letra(n, ch, h, sx=1.):
    """mascara de uma letra com altura de maiuscula h; devolve (mascara, base dentro dela)"""
    k = (n, ch, round(h, 1), sx)
    if k not in _c:
        T = 900; f = fonte(n, T); b = f.getbbox('H', anchor='ls'); cap = -b[1]; x0, y0, x1, y1 = f.getbbox(ch, anchor='ls'); im = Image.new('L', (x1 - x0 + 8, y1 - y0 + 8)); ImageDraw.Draw(im).text((4 - x0, 4 - y0), ch, font=f, fill=255, anchor='ls'); s = h / cap
        a = cv2.resize(np.asarray(im).astype(f32) / 255, (max(1, round(im.width * s * sx)), max(1, round(im.height * s))), interpolation=cv2.INTER_AREA); _c[k] = (a, (4 - y0) * s)
    return _c[k]
def cola(M_, a, x, y):
    x, y = int(round(x)), int(round(y)); i0, j0 = max(0, y), max(0, x); i1, j1 = min(H, y + a.shape[0]), min(W, x + a.shape[1])
    if i1 > i0 and j1 > j0: M_[i0:i1, j0:j1] = np.maximum(M_[i0:i1, j0:j1], a[i0 - y:i1 - y, j0 - x:j1 - x])
def linha(L, h, base, gap, cx=960., larg=None):
    """L: (fonte, letra, altura relativa, desce, ajuste, estica); centraliza em cx"""
    for _ in range(3):
        x, P = 0., []
        for n, ch, r, dy, k, sx in L:
            x += k * h
            if ch == ' ': x += .24 * h; continue
            a, b = letra(n, ch, h * r, sx); P.append((a, x, base + dy * h - b)); x += a.shape[1] + gap * h
        tot = x - gap * h
        if larg is None or abs(tot - larg) < 2: break
        h *= larg / tot
    m = np.zeros((H, W), f32)
    for a, x, y in P: cola(m, a, cx - tot / 2 + x, y)
    return m, h
# ---- materiais (os mesmos do letreiro)
_r = np.random.default_rng(11); _n = lambda s: (lambda z: z / z.std())(cv2.GaussianBlur(_r.normal(0, 1, (H, W)).astype(f32), (0, 0), s)); GRAO = _n(.6)
PAP = 1 - .20 * np.clip(np.clip(_n(26) * .5 + _n(7) * .45 + _n(2) * .5 - .75, 0, 1.6) * np.clip(.35 + _n(.7) * .6, 0, 1), 0, 1) + GRAO * .012
def material(m, tipo, y0=0, y1=1, forca=1.):
    if tipo == 'ouro': v = np.clip((yy - y0) / (y1 - y0), 0, 1); p = [0, .22, .5, .6, .78, 1]; cor = np.dstack([np.interp(v, p, c) for c in ([255, 252, 228, 236, 254, 232], [214, 180, 132, 142, 188, 136], [112, 62, 22, 32, 74, 26])]).astype(f32) / 255 * (1 + GRAO * .035)[..., None]
    else: cor = np.broadcast_to(f32([255, 241, 220]) / 255, (H, W, 3))
    hb = cv2.GaussianBlur(m, (0, 0), 2.2); gx, gy = cv2.Sobel(hb, 5, 1, 0), cv2.Sobel(hb, 5, 0, 1); lx, ly = CX - xx, CY - yy; d = np.hypot(lx, ly) + 1; q = -(gx * lx + gy * ly) / d
    o = cor * (.97 * PAP)[..., None] * (1 - .34 * np.clip(-q, 0, 1))[..., None] + (np.clip(q, 0, None) * (.35 + .75 * np.exp(-d / 700)) * .62)[..., None] * f32([1, .79, .47]); return np.clip(o, 0, 1.15) ** 2.2 * forca
def por(o, m, tipo, y0=0, y1=1, forca=1., brilho=0.):
    c = material(m, tipo, y0, y1, forca); M_ = m[..., None]; o = o * (1 - M_) + c * M_
    if brilho > .002: T = c * M_; o = o + (G(T, 12) * .5 * (1 - M_) + G(T, 40) * .7) * brilho
    return o
# ---- estrelinhas do dois-pontos
def estrelinha(x, y, R, q): return cena._poly([[x + (R if i % 2 == 0 else q) * np.sin(i * np.pi / 4), y - (R * 1.25 if i % 4 == 0 else R * .85 if i % 2 == 0 else q) * np.cos(i * np.pi / 4)] for i in range(8)])
HD, BD = 372, 742; CEL = max(letra('A', str(d), HD, 1.06)[0].shape[1] for d in range(10)); GAP = 16; PX = 112
def relogio_digital(mm, ss):
    x = 960 - (4 * CEL + 2 * GAP + PX) / 2; m = np.zeros((H, W), f32)
    for i, d in enumerate(f'{mm:02d}{ss:02d}'):
        a, b = letra('A', d, HD, 1.06); cola(m, a, x + (CEL - a.shape[1]) / 2, BD - b); x += CEL + (GAP if i in (0, 2) else PX if i == 1 else 0)
    return m
FALTAM, _ = linha([('P', 'F', 1.18, .06, 0, .92), ('A', 'A', 1, 0, -.02, 1.06), ('A', 'L', 1, 0, 0, 1.06), ('A', 'T', 1, 0, 0, 1.06), ('P', 'a', 1.52, .02, .02, .9), ('A', 'M', 1, 0, .02, 1.06)], 74, 322, .07)
PARA, _ = linha([('A', c, 1, 0, 0, 1.06) for c in 'PARA 2027'], 46, 846, .16)
# ---- mostrador: a estrela e o 12
RR, CYR = 374, CY + 374
def pol(r, g): a = np.deg2rad(g); return 960 + r * np.sin(a), CYR - r * np.cos(a)
NUMS = np.zeros((H, W), f32)
for k in range(1, 12):
    t_, _h = linha([('A', c, 1, 0, 0, 1.06) for c in str(k)], 36, 0 + 540, .06); x, y = pol(RR - 54, k * 30); NUMS = np.maximum(NUMS, cv2.warpAffine(t_, f32([[1, 0, x - 960], [0, 1, y + 18 - 540]]), (W, H)))
ANG = np.degrees(np.arctan2(xx - 960, CYR - yy)) % 360; RAD = np.hypot(xx - 960, yy - CYR)
def tracos(ini, fim_):
    m = np.zeros((H, W), f32)
    for k in range(ini, fim_):
        if k % 60 == 0: continue
        g = k * 6; big = k % 5 == 0; a, b = pol(RR - (28 if big else 14), g), pol(RR, g); cv2.line(m, tuple(int(v * 16) for v in a), tuple(int(v * 16) for v in b), 1., 7 if big else 3, cv2.LINE_AA, 4)
    return m
T_TODOS = tracos(0, 60)
def mostrador(o, s):
    """s = segundos que faltam (10 a 0): ponteiro de 50 a 60, com rastro de luz"""
    g = (60 - s) * 6.; o = por(o, T_TODOS * .42, 'creme'); acesos = tracos(0, int(60 - s) + 1); o = por(o, acesos, 'ouro', 100, 900, 1.1, .5); o = por(o, NUMS * .80, 'creme')
    dg = (g - ANG) % 360; ar = np.exp(-((RAD - RR - 13) / 1.7) ** 2) * (dg < 360 - 1e-3) * (ANG <= g); fr = np.exp(-dg / 46.) * (ANG <= g); o = o + (ar * (.22 + 1.5 * fr))[..., None] * f32([1, .68, .28]) + (G(ar * fr, 9) * 2.2)[..., None] * f32([1, .48, .12]) + (np.exp(-dg / 13.) * (ANG <= g) * np.clip((RAD - 215) / 150, 0, 1) * (RAD < RR + 10) * .16)[..., None] * f32([1, .60, .24])
    p = np.zeros((H, W), f32); u = np.array(pol(1, g)) - (960, CYR); n = np.array([-u[1], u[0]]); c = np.array([960, CYR]); P = [c + u * 248 - n * 2.2, c + u * 248 + n * 2.2, c + u * (RR + 6) + n * 5.5, c + u * (RR + 30), c + u * (RR + 6) - n * 5.5]; cv2.fillPoly(p, [np.int32(np.round(np.array(P) * 16))], 1., cv2.LINE_AA, 4)
    return por(o, p, 'creme', forca=1.2, brilho=1.0)
def numero(d, esc=1.):
    m, _ = linha([('A', c, 1, 0, 0, 1.06) for c in str(d)], 402 * esc, CYR + 201 * esc, .04); return m
# ---- virada
HA, BA = 384, 822; CA = max(letra('A', d, HA, 1.12)[0].shape[1] for d in '0267')
def ano(u):
    """u: 0 = 2026, 1 = 2027; o ultimo algarismo gira como contador"""
    x = 960 - (4 * CA + 3 * 18) / 2; m = np.zeros((H, W), f32)
    for d in '202': a, b = letra('A', d, HA, 1.12); cola(m, a, x + (CA - a.shape[1]) / 2, BA - b); x += CA + 18
    r = np.zeros((H, W), f32); passo = HA + 86
    for d, dy in (('6', -u * passo), ('7', (1 - u) * passo)): a, b = letra('A', d, HA, 1.12); cola(r, a, x + (CA - a.shape[1]) / 2, BA - b + dy)
    jan = np.clip((yy - (BA - HA - 26)) / 34, 0, 1) * np.clip((BA + 26 - yy) / 34, 0, 1); return np.maximum(m, r * jan)
FELIZ, _ = linha([('P', 'F', 1.20, .07, 0, .92), ('A', 'E', 1, 0, -.03, 1.06), ('A', 'L', 1, 0, 0, 1.06), ('A', 'I', 1, 0, 0, 1.06), ('A', 'Z', 1, 0, 0, 1.06), ('A', ' ', 1, 0, 0, 1), ('P', 'a', 1.52, .02, .04, .9), ('A', 'N', 1, 0, .02, 1.06), ('A', 'O', 1, 0, 0, 1.06), ('A', ' ', 1, 0, 0, 1), ('A', 'N', 1, 0, .04, 1.06), ('A', 'O', 1, 0, 0, 1.06), ('A', 'V', 1, 0, 0, 1.06), ('A', 'O', 1, 0, 0, 1.06)], 128, 360, .055)
_rg = np.random.default_rng(31); OUT = [(_rg.uniform(120, 1800), _rg.uniform(-80, 60), _rg.uniform(60, 130), _rg.uniform(20, 60), _rg.uniform(.6, 2.2), _rg.uniform(0, 9), _rg.uniform(2.2, 5.2), _rg.uniform(.4, 1)) for _ in range(150)]
def poeira_ouro(t):
    """folhinhas de ouro caindo devagar (no lugar de fogos)"""
    b = np.zeros((H, W, 3), f32)
    for x, y0, v, am, w, ph, r, br in OUT:
        y = y0 + v * (t % 14.) ; X_ = x + am * np.sin(w * t + ph); gi = abs(np.sin(w * 2.1 * t + ph)); cv2.ellipse(b, (int(X_ * 16), int(y * 16)), (int(r * 16), int(r * (.18 + .7 * gi) * 16)), float(np.degrees(ph + w * t * .6) % 360), 0, 360, tuple(float(q) for q in f32([1, .62, .20]) * br * (.25 + 1.3 * gi ** 3)), -1, cv2.LINE_AA, 4)
    return (b + G(b, 4) * .6) * cena.VPT ** .5
LO = cena.LOGO; LA = cena.logo()[..., None]
def tela(falta):
    t = (-falta) % 24; prog = np.clip(1 - falta / 600, 0, 1); o = np.zeros((H, W, 3), f32); fe = 1.
    if falta > 0: vida = .04 + .62 * prog ** 1.25
    else: vida = .66 + .34 * SU(-falta, .3, 5) + .55 * SU(-falta, .2, 3.5)
    o = o + cena.fundo(t, .80 + .2 * prog, float(vida)) * (1 - LA); o = o * (1 - LA) + LO
    if falta > 10:
        s = int(np.ceil(falta)); o = por(o, FALTAM, 'creme'); o = por(o, relogio_digital(s // 60, s % 60), 'ouro', BD - HD, BD); o = por(o, PARA, 'creme'); br = .55 + .45 * np.cos(np.pi * (falta % 1)) ** 2
        for y in (BD - HD * .70, BD - HD * .28): e = estrelinha(960, y, 34, 7.5); o = por(o, e, 'creme', forca=1.1, brilho=1.2 * br)
    elif falta > 0:
        n = int(np.ceil(falta)); f = n - falta; o = mostrador(o, falta); o = por(o, numero(n, 1 + .05 * (1 - SU(f, 0, .5))) * SU(f, -.02, .16) * (1 - SU(f, .84, 1.)), 'ouro', CYR - 201, CYR + 201, 1.05, .35)
    else:
        a = -falta; u = SU(a, .7, 2.6); o = por(o, ano(u), 'ouro', BA - HA, BA, 1.05, .30 + .5 * np.exp(-((a - 2.6) / .7) ** 2)); k = SU(a, 2.8, 4.6)
        if k > .01: o = por(o, FELIZ * k, 'creme', brilho=.15)
        o = o + poeira_ouro(a) * SU(a, 1.6, 4.) * (1 - LA); fe = 1 + .22 * np.exp(-((a - .5) / .8) ** 2)
    o = cena.estrela(o, t, fe); return cena.fecha(o)
if __name__ == '__main__':
    for s, n in zip(sys.argv[2::2], sys.argv[3::2]): cv2.imwrite(n, tela(float(s))[..., ::-1])
