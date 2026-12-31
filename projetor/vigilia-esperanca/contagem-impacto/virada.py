"""Os 10 segundos finais e a virada (aqui o foco e a tela): numero gigante, uma batida de luz por segundo, energia crescendo, 2026 -> 2027.
uso: virada.py quadro <falta> <png> ... | previa <mp4>   (falta negativo = depois da meia-noite)"""
import sys, subprocess, numpy as np, cv2
ARG = sys.argv[1:]; sys.argv = sys.argv[:1]
import pecas as p, cena, energia as en
W, H, f32 = 1920, 1080, np.float32; CX, CY = cena.CX, cena.CY; G, SU, xx, yy = p.G, p.SU, p.xx, p.yy; S = en.S; R = 430.; CC = CY + R
RAD = np.hypot(xx - CX, yy - CC); ANG = np.degrees(np.arctan2(xx - CX, CC - yy)) % 360; OURO, QTE, LAR = f32([1, .64, .24]), f32([1, .92, .74]), f32([1, .42, .10])
pol = lambda r, g: (CX + r * np.sin(np.deg2rad(g)), CC - r * np.cos(np.deg2rad(g)))
def tr(ini, fim, w=(5, 11)):
    m = np.zeros((H, W), f32)
    for k in range(ini, fim):
        if k % 60 == 0 and fim < 60: continue
        b = k % 5 == 0; a, c = pol(R - (40 if b else 22), k * 6), pol(R - 4, k * 6); cv2.line(m, tuple(int(v * 16) for v in a), tuple(int(v * 16) for v in c), 1., w[1] if b else w[0], cv2.LINE_AA, 4)
    return m
TT = tr(0, 60); CIR = np.exp(-((RAD - R - 9) / 2.4) ** 2)
NUM = {}; CON = {}
for d in range(1, 11):
    h = 540 if d == 10 else 640; m, _ = p.linha([('A', c, 1, 0, 0, 1.06) for c in str(d)], h, CC + h / 2, .035); NUM[d] = (m, h)
    L = []
    for c in cv2.findContours((cv2.resize(m, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC) > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0]:
        c = c[:, 0].astype(f32) / 2
        if len(c) > 100: n = len(c); q = cv2.GaussianBlur(np.tile(c, (3, 1)).reshape(-1, 1, 2), (1, 9), 2.2).reshape(-1, 2)[n:2 * n][::4]; v = np.roll(q, -2, 0) - np.roll(q, 2, 0); L.append((q, np.c_[-v[:, 1], v[:, 0]] / (np.hypot(*v.T)[:, None] + 1e-6)))
    CON[d] = L
NUMS = np.zeros((H, W), f32)
for k in range(1, 13): tn, _ = p.linha([('A', c, 1, 0, 0, 1.06) for c in str(k)], 34, 540, .06); X_, Y_ = pol(R - 76, k * 30); NUMS = np.maximum(NUMS, cv2.warpAffine(tn, f32([[1, 0, X_ - 960], [0, 1, Y_ + 17 - 540]]), (W, H)))
def anel(r, l): return np.exp(-(np.abs(RAD - r) / l) ** 4).astype(f32)
def dentes(r0, r1, n, giro, frac):
    a = ((ANG - giro) % (360. / n)) * n / 360.; bw = np.clip((frac / 2 - np.abs(a - .5)) * (2 * np.pi * RAD / n) + .5, 0, 1); return (bw * np.clip(RAD - r0 + .5, 0, 1) * np.clip(r1 - RAD + .5, 0, 1)).astype(f32)
def maquina(r, pu, q):
    """aneis do relogio: bisel polido, coroa dentada que da um tranco por segundo, aro fino de 240 marcas em sentido contrario, arcos de luz"""
    f = np.ceil(r) - r; passo = (10 - np.ceil(r)) + en.S(f, 0, .16) + .10 * np.sin(np.pi * np.clip(f / .3, 0, 1)) * np.exp(-f * 6); g1, g2 = passo * 6., -passo * 9. - (10 - r) * 1.5
    corpo = np.maximum(anel(R + 9, 7), anel(R + 78, 3)); dt = dentes(R + 84, R + 104, 60, g1, .52); fin = dentes(R + 34, R + 52, 240, g2, .22) * .8; arc = anel(R + 128, 2.2) * ((((ANG - g2 * 1.4) % 120) < 74)); arc2 = anel(R + 150, 1.2) * ((((ANG + g1 * 2.) % 90) < 40)); return corpo, dt, fin, np.maximum(arc, arc2 * .7)
def _sinal(d):
    m = NUM[d][0]; r = []
    for pt, nn in CON[d]: q = np.clip((pt + nn * 6).round().astype(int), 0, [W - 1, H - 1]); r.append(-1. if np.median(m[q[:, 1], q[:, 0]]) > .5 else 1.)
    return r
SINAL = {d: _sinal(d) for d in NUM}                    # lado de fora de cada contorno
def radial(T, cx, cy, n=8, f=.022):
    q = cv2.resize(T, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    for i in range(n): e = 1 + f * 2 ** i / 8; q = q * .52 + cv2.warpAffine(q, f32([[e, 0, cx / 2 * (1 - e)], [0, e, cy / 2 * (1 - e)]]), (W // 2, H // 2)) * .52
    return cv2.resize(cv2.GaussianBlur(q, (0, 0), 5), (W, H), interpolation=cv2.INTER_LINEAR)
_g = np.random.default_rng(3); FA = [(_g.uniform(0, 2 * np.pi), _g.uniform(260, 1250), _g.uniform(.45, 1), _g.uniform(1.5, 3.6), _g.uniform(150, 330)) for _ in range(760)]
def faiscas(f, qtd, vel=1., dur=1., cy=None):
    """fagulhas que saem do numero a cada batida"""
    b = np.zeros((H, W, 3), f32); cy = CC if cy is None else cy
    for a, v, vi, r, r0 in FA[:qtd]:
        if f > vi * dur: continue
        z = lambda s: (CX + (r0 + v * vel * (1 - np.exp(-2.6 * s)) / 2.6) * np.cos(a) * 1.15, cy + (r0 + v * vel * (1 - np.exp(-2.6 * s)) / 2.6) * np.sin(a) * .85 + 90 * s * s); en.traco(b, z(max(f - .03, 0)), z(f), (QTE * (1 - f / vi / dur) + LAR * f / vi / dur) * 2.4 * (1 - f / vi / dur) ** 1.2 * r / 2.0, 1 if r < 2.9 else 2)
    return b
def lente(o, t, puls, forca):
    e = 1 + .030 * puls * forca; dx, dy = 11 * puls * forca * np.sin(t * 61), 9 * puls * forca * np.sin(t * 73 + 1); return en.camera(o, e, dx, dy, .35 * puls * forca * np.sin(t * 52), .0012 + .0042 * puls * forca)
def tom(o, m=1.):
    pk = o.max(2, keepdims=True); np_ = np.where(pk > .8, .8 + .2 * (1 - np.exp(-(pk - .8) / .5)), pk); s = o * np_ / np.maximum(pk, 1e-4); s = s + np.maximum(np_ * f32([1, .90, .66]) - s, 0) * np.clip((pk - .85) / 1.5, 0, .92); return o * (1 - m) + s * m
def dez(r):
    p.TEMPO = -r * .10 - .55 * float(np.exp(-(np.ceil(r) - r) * 3.2))
    """r = segundos que faltam, 10 a 0"""
    n = int(np.ceil(r)); f = n - r; q = (10 - r) / 10; t = (-r) % 24; pu = float(np.exp(-f * 4.6) * S(f, 0, .045)); g = (60 - r) * 6.; ent = SU(10 - r, 0, .5)
    z = 1 + .035 * pu + .10 * q; o = cv2.warpAffine(cena.fundo(t, .75 + .5 * q + .9 * pu, .60 + .40 * q, float(1 - ent)), f32([[z, 0, CX * (1 - z)], [0, z, CC * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE) * (.26 + .20 * q + .16 * pu)
    ad = np.abs((ANG - g + 180) % 360 - 180); dg = (g - ANG) % 360                                                          # o ponteiro e uma lamina de luz que varre a tela
    lam = np.exp(-(np.deg2rad(ad) * RAD / (5 + RAD * .012)) ** 2) * (ad < 60) * np.clip((RAD - 90) / 200, 0, 1); ras = np.exp(-dg / (16 + 10 * q)) * (dg < 200) * np.clip((RAD - 120) / 260, 0, 1) * np.exp(-RAD / 1500)
    o = o + (lam * (.9 + .9 * pu))[..., None] * QTE + (ras * (.20 + .24 * q + .2 * pu))[..., None] * f32([1, .56, .20])
    esc_ = np.clip((R + 175 - RAD) / 60, 0, 1) * np.clip((RAD - 40) / 200 + .25, 0, 1); o = o * (1 - .52 * esc_ * np.clip((RAD - R + 95) / 30, 0, 1))[..., None] * (1 - .30 * np.clip((R - RAD) / 30, 0, 1))[..., None]                 # fundo escuro atras do relogio
    co, dt, fin, arc = maquina(r, pu, q); o = p.por(o, np.clip(co, 0, 1), 'ouro', 0, 1, .95); o = p.por(o, dt * .92, 'ouro', 0, 1, .80); o = o * (1 - fin[..., None] * .8) + fin[..., None] * f32([.62, .50, .36]); o = o + arc[..., None] * f32([1, .62, .24]) * (.75 + 1.6 * pu) + (G(arc, 8) * .7)[..., None] * LAR * (.6 + pu)
    o = p.por(o, NUMS * .9, 'creme'); o = p.por(o, TT * .50, 'creme'); o = p.por(o, tr(0, int(60 - r) + 1), 'ouro', 100, 990, 1.1, .25 + .5 * pu); ac = np.exp(-((RAD - R - 20) / 2.0) ** 2) * np.where(ANG <= g, .45 + 1.9 * np.exp(-dg / 50.), .0); o = o + ac[..., None] * OURO + (G((ac * (ANG <= g)).astype(f32), 14) * 1.7)[..., None] * LAR
    R0 = 180 + 1500 * (1 - np.exp(-f * 2.2)); o = o + (np.exp(-((RAD - R0) / (6 + 20 * f)) ** 2) * (1 - f) ** 2 * (.55 + .75 * q))[..., None] * f32([1, .70, .36])                                            # onda de luz a cada batida
    m, h = NUM[n]; esc = 1 + .42 * (1 - S(f, 0, .17)) ** 2 - .045 * f; al = S(f, 0, .05) * (1 - S(f, .93, 1.) * (n > 1)); M_ = f32([[esc, 0, CX * (1 - esc)], [0, esc, CC * (1 - esc)]]); mm = cv2.warpAffine(m, M_, (W, H)); c = p.material(mm, 'ouro', CC - h / 2, CC + h / 2, 1.05); mm = mm * al; a = mm[..., None]; T = c * a
    sm = np.clip(G(mm, 20) * 1.5, 0, 1); o = o * (1 - .72 * sm * (1 - .5 * pu))[..., None]; o = o * (1 - a) + T * (1 + .55 * pu * (f < .3)); bd = np.clip(cena.borda(mm) * 1.5, 0, 1)[..., None]; o = o + (radial(T * (.03 + 1.5 * bd), CX, CC) * (.22 + .45 * q + 1.0 * pu) * f32([1, .66, .28])) * (1 - a) + (G(T, 10) * (.10 + .8 * pu) + G(T, 36) * (.12 + 1.1 * pu) + G(T, 110) * (.12 + .8 * pu)) * f32([1, .72, .40]) * (1 - .94 * a)
    # energia em volta do numero: quanto menor o numero, mais (ideia do Guilherme). 10 = um fio; 1 = tres camadas e raios ate o relogio
    en_ = ((10 - n) + .75 * f) / 9.75; I = (.30 + .85 * en_ ** .9) * al
    if I > .02:
        qu = np.zeros((H, W), f32); fo = np.zeros((H, W), f32); ra = np.zeros((H, W), f32); todos = []
        for i, (pt, nn) in enumerate(CON[n]):
            s = np.arange(len(pt)) * 4. + i * 733 + n * 1711
            v = np.clip((en.ru2(s - t * 300, t * 3.2, 110, 3) * .62 + en.ru2(s, t * 6, 42, 5) * .42 + .05 + .75 * en_) * 1.5, 0, 1.4); d = (en.ru2(s, t * 14, 6, 7) * 3 + en.ru2(s, t * 10, 15, 9) * 6) * (.35 + .9 * en_); P = pt + nn * d[:, None]; P = np.r_[P, P[:1]] * esc + f32([CX, CC]) * (1 - esc); en.fios(qu, P.astype(f32), v * I, np.clip(1 + v * (2.5 + 3 * en_), 1, 7).round())
            for c_ in range(1 + (en_ > .30) + (en_ > .62)):                                                             # fios soltos, cada vez mais longe da letra
                if len(pt) < 160: continue
                k = (7 + 13 * c_) * (.5 + .9 * en_); d = np.abs(en.ru2(s, t * (9 + 3 * c_), 42, 21 + c_)) * k * 1.5 + k * .55 + en.ru2(s, t * 17, 6, 31 + c_) * (2 + 3.5 * en_) + en.ru2(s, t * 12, 15, 41 + c_) * (3 + 7 * en_); w_ = np.clip((en.ru2(s + (1 - 2 * (c_ % 2)) * t * 240, t * 3.5, 110, 51 + c_) + .10 + .75 * en_) * 1.2, 0, 1.1); P = pt + nn * SINAL[n][i] * d[:, None]; P = np.r_[P, P[:1]] * esc + f32([CX, CC]) * (1 - esc); en.fios(fo, P.astype(f32), w_ * I * (.95 - .2 * c_), np.where(w_ > .7, 2, 1))
            todos.append(pt)
        todos = np.concatenate(todos); nr = int(np.clip(round((en_ - .30) * 13), 0, 9))                                 # raios do numero ate o aro
        for m_ in range(nr):
            ep = t * 7.5 + m_ * .37; e0 = int(np.floor(ep)); fa = ep - e0; rg = np.random.default_rng(abs(e0) * 31 + m_ * 977 + n); a0 = rg.uniform(0, 2 * np.pi); u_ = np.array([np.cos(a0), np.sin(a0)]); c0 = todos[np.argmax((todos - [CX, CC]) @ u_)] * esc + np.array([CX, CC]) * (1 - esc); rb = R - 6; b1 = np.array([CX, CC]) + rb * u_; D_ = b1 - c0; L_ = np.hypot(*D_)
            if L_ < 40 or ((c0 - [CX, CC]) @ u_) > rb - 30: continue
            N_ = max(10, int(L_ / 8)); w2 = np.linspace(0, 1, N_); pe = np.array([-D_[1], D_[0]]) / L_; j_ = (en.ru2(w2 * L_ + m_ * 401, t * 13, 42, m_) * 15 + en.ru2(w2 * L_, t * 17, 15, m_ + 3) * 8 + en.ru2(w2 * L_, t * 21, 6, m_ + 5) * 4) * np.sin(np.pi * w2) ** .5; br_ = float(np.sin(np.pi * fa) ** .7) * I * 1.05; en.fios(ra, (c0 + w2[:, None] * D_ + pe * j_[:, None]).astype(f32), np.full(N_, br_), 3 if m_ % 3 == 0 else 2)
        o = o + qu[..., None] * QTE * 1.9 + ((G(qu, 5) * 1.5)[..., None] * OURO + (G(qu, 20) * 1.9)[..., None] * LAR) * (1 - .75 * a); ext = 1 - .92 * a; o = o + ((fo * 1.5)[..., None] * QTE + (G(fo, 4) * 1.5)[..., None] * OURO + (G(fo, 16) * 2.0)[..., None] * LAR) * ext + ((ra * 2.0)[..., None] * f32([1, .95, .84]) + (G(ra, 5) * 2.0)[..., None] * OURO + (G(ra, 22) * 2.6)[..., None] * LAR) * ext
        o = o + (G(mm, 48) * (1 - mm) * (.05 + .42 * en_ ** 1.6) * (.85 + .15 * np.sin(t * 31)))[..., None] * f32([1, .46, .10])
    fg = faiscas(f, int(130 + 520 * q), .8 + .5 * q); fg = fg * (1 - .97 * a); o = o + fg + G(fg, 4) * 1.3; o = cena.estrela(o, t, 1 + .28 * q + .35 * pu)
    if r < .35: o = o * (1 + 1.6 * S(.35 - r, 0, .35)) + G(o, 60) * 1.2 * S(.35 - r, 0, .35)
    o = lente(o, t, pu, .35 + .95 * q); return cena.fecha(tom(o), 0., float(1 - ent))
def virada(a):
    p.TEMPO = a * .10 - .9 * float(np.exp(-a * 2.5)) - (.9 * float(np.exp(-(a - 2.15) * 2.5)) if a > 2.15 else 0)
    """a = segundos depois da meia-noite"""
    t = a % 24; T0 = 2.15; km = SU(a, 5., 8.5); lg = SU(a, 3.6, 5.); p1 = float(np.exp(-a * 3.0)); p2 = float(np.exp(-(a - T0) * 3.0)) if a > T0 else 0.; pu = p1 + p2; vida = 1. + .10 * SU(a, T0 - .1, T0 + 2.2)
    z = 1 + .10 * p1 + .08 * p2; o = cena.fundo(t, 1. + 1.5 * pu, vida, km); o = cv2.warpAffine(o, f32([[z, 0, CX * (1 - z)], [0, z, CC * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE) if z > 1.0005 else o; ab_ = .46 + .54 * SU(a, T0 - .15, T0 + 1.6); o = o * (ab_ + .12 * p1); o = o * (1 - cena.logo()[..., None] * lg) + cena.LOGO * lg
    u = S(a, 1.25, T0) ; u = u * u * (1 + 0 * u); m = p.ano(u); esc = 1 + .30 * p1 * (1 - S(a, 0, 1)) + .07 * p2; m = cv2.warpAffine(m, f32([[esc, 0, CX * (1 - esc)], [0, esc, 630 * (1 - esc)]]), (W, H)) if esc > 1.0005 else m; c = p.material(m, 'ouro', p.BA - p.HA, p.BA, 1.05); A = m[..., None]; T = c * A
    o = o * (1 - (.62 * np.clip(G(m, 26) * 1.5, 0, 1) + .25 * np.clip(G(m, 90) * 1.6, 0, 1))[..., None] * (1 - .5 * min(pu, 1))); o = o * (1 - A) + T * (1 + 2.2 * pu ** 2); bd = np.clip(cena.borda(m) * 1.5, 0, 1)[..., None]; r_ = p1 + 1.3 * p2 + .20 * (1 - km)
    if r_ > .01: o = o + radial(T * (.03 + 1.5 * bd), CX, 630) * r_ * 1.0 * f32([1, .66, .28]) * (1 - A)
    o = o + (G(T, 12) * (.10 + 2.2 * pu) + G(T, 40) * (.14 + 2.4 * pu) + G(T, 110) * 1.9 * pu) * f32([1, .74, .42]) * (1 - .92 * A * (1 - .8 * min(pu, 1)))
    k = SU(a, T0 + .35, T0 + 1.6)
    if k > .01: o = p.por(o, p.FELIZ * k, 'creme', brilho=.15 + .9 * np.exp(-((a - T0 - 1.1) / .5) ** 2))
    for tt, qn, vv in ((0., 480, 1.2), (T0, 760, 1.7)):
        if 0 < a - tt < 2.2: fg = faiscas(a - tt, qn, vv, 2.2, 630) * (1 - .97 * A); o = o + fg + G(fg, 4) * 1.3
        d = a - tt
        if 0 < d < 1.6: rr = np.hypot(xx - CX, yy - 630); o = o + (np.exp(-((rr - 150 - 1700 * (1 - np.exp(-d * 1.8))) / (26 + 70 * d)) ** 2) * (1 - d / 1.6) ** 2 * .7)[..., None] * f32([1, .72, .40])
    o = o + p.poeira_ouro(a) * SU(a, T0, T0 + 2) * (1 - cena.logo()[..., None]); o = cena.estrela(o, t, 1 + .55 * p1 + .60 * p2); le = 1 - SU(a, 4, 7)
    if le > .01: o = lente(o, a, min(pu, 1.), 1.3 * le)
    return cena.fecha(tom(o, 1 - .6 * km), lg, km)
def tela(r): return dez(r) if r > 0 else virada(-r)
def _b(i): return cv2.resize(tela(10 - (i + .5) / 30), (960, 540), interpolation=cv2.INTER_AREA).tobytes()
if __name__ == '__main__':
    if ARG[0] == 'quadro':
        for s, n in zip(ARG[1::2], ARG[2::2]): cv2.imwrite(n, tela(float(s))[..., ::-1])
    else:
        from multiprocessing import Pool
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '960x540', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', ARG[1]], stdin=subprocess.PIPE)
        with Pool(4) as po:
            for b in po.imap(_b, range(*(map(int, ARG[2:4]) if len(ARG) > 3 else (0, 600))), chunksize=2): ff.stdin.write(b)
        ff.stdin.close(); ff.wait(); print('ok')
