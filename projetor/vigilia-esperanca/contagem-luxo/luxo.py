"""Contagem 2027: numero gigante que estica (fonte variavel) em folha metalica champanhe sobre papel preto, luz de estudio correndo, um algarismo em laca vermelha.
Um numero espreme o outro para fora.   uso: luxo.py quadro <falta> <png> ... | video <de> <ate> <fps> <largura> <mp4>   (falta negativo = depois da virada)"""
import sys, os, subprocess, numpy as np, cv2, pathops
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
from fontTools.pens.recordingPen import DecomposingRecordingPen
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); W, H, f32 = 1920, 1080, np.float32; cv2.setNumThreads(1); yy, xx = np.mgrid[0:H, 0:W].astype(f32)
EA = lambda u: (lambda u: 1 - (1 - u) ** 4)(float(np.clip(u, 0, 1))); SM = lambda t, a, b: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(float(np.clip((t - a) / (b - a), 0, 1)))
EXPO = lambda u: (lambda u: 0. if u <= 0 else 1. if u >= 1 else (2 ** (20 * u - 10) / 2 if u < .5 else (2 - 2 ** (-20 * u + 10)) / 2))(float(u))
# ---- contornos dos algarismos em 11 larguras; no meio, interpola ponto a ponto (o traco nao engorda ao esticar)
def _carrega():
    c = AQ + '/algarismos.npz'
    if os.path.exists(c): return np.load(c, allow_pickle=True)['d'].item()
    D = {}
    for w in np.linspace(50, 150, 11):
        f = TTFont(AQ + '/Anybody.ttf'); o = subset.Options(); o.layout_features = []; s = subset.Subsetter(o); s.populate(text='0123456789'); s.subset(f); f = instancer.instantiateVariableFont(f, {'wght': 900, 'wdth': float(w)}); gs, cm = f.getGlyphSet(), f.getBestCmap()
        for ch in '0123456789':
            p = DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(p); R, cur = [], []
            for op, a in p.value:
                if op == 'moveTo': cur = [np.array(a[0], float)]
                elif op == 'lineTo': cur += list(np.linspace(cur[-1], a[0], 9)[1:])
                elif op == 'curveTo': t = np.linspace(0, 1, 17)[1:, None]; P = [cur[-1]] + [np.array(k, float) for k in a]; cur += list((1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t * t * (1 - t) * P[2] + t ** 3 * P[3])
                elif op == 'qCurveTo':
                    on = cur[-1]; pts = [np.array(k, float) for k in a]
                    for i, k in enumerate(pts[:-1]): e = pts[-1] if i == len(pts) - 2 else (k + pts[i + 1]) / 2; t = np.linspace(0, 1, 13)[1:, None]; cur += list((1 - t) ** 2 * on + 2 * t * (1 - t) * k + t * t * e); on = e
                elif op == 'closePath': R.append(np.array(cur))
            D.setdefault(ch, []).append(R)
    np.savez(c, d=np.array(D, dtype=object)); return D
DG = _carrega(); INF = {ch: [(min(r[:, 0].min() for r in R), max(r[:, 0].max() for r in R), min(r[:, 1].min() for r in R), max(r[:, 1].max() for r in R)) for R in L] for ch, L in DG.items()}
def alg(m, ch, x, y, w, h, SS=2):
    """desenha ch ocupando exatamente a caixa (x, y, w, h)"""
    if w < 1.2: return
    asp = np.array([(b[1] - b[0]) / (b[3] - b[2]) for b in INF[ch]]); k = float(np.interp(w / h, asp, np.arange(11))); i = min(int(k), 9); f = k - i; R = [a * (1 - f) + b * f for a, b in zip(DG[ch][i], DG[ch][i + 1])]; Z = np.concatenate(R); a, b = Z.min(0), Z.max(0)
    pa = pathops.Path(); pn = pa.getPen()
    for r in R:
        q = np.c_[x + (r[:, 0] - a[0]) / (b[0] - a[0]) * w, y + h - (r[:, 1] - a[1]) / (b[1] - a[1]) * h] * SS; pn.moveTo(tuple(q[0])); [pn.lineTo(tuple(v)) for v in q[1:]]; pn.closePath()
    pa.simplify(fix_winding=True); C_ = [np.array([v for _, a_ in c.segments for v in a_], float) for c in pa.contours]; cv2.fillPoly(m, [np.int32(np.round(c * 16)) for c in C_ if len(c) > 2], 255, cv2.LINE_AA, 4)      # sem os recortes onde o desenho se cruza
novo = lambda: np.zeros((H * 2, W * 2), np.uint8); fim = lambda m: cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(f32) / 255
# ---- textos finos
def fonte(t, p): f = ImageFont.truetype(AQ + '/InterTight.ttf', t); f.set_variation_by_axes([p]); return f
def texto(L):
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    for s, x, y, t, p, an in L: d.text((x, y), s, font=fonte(t, p), fill=255, anchor=an)
    return np.asarray(im).astype(f32) / 255
# ---- materiais: relevo raso + reflexo de tiras de luz de estudio
def _ru(s, k, sx=None): g = max(1, int(s / 3)); z = cv2.resize(cv2.GaussianBlur(np.random.default_rng(k).normal(0, 1, (H // g + 2, W // g + 2)).astype(f32), (0, 0), (sx or s) / g, sigmaY=s / g), (W, H), interpolation=cv2.INTER_CUBIC); return z / z.std()
ONX = .10 * np.sin(xx / 410 + yy / 730 + .6) + .055 * np.sin(yy / 260 - xx / 900 + 2.1); ONY = .09 * np.sin(yy / 380 - xx / 640 + 1.2) + .05 * np.sin(xx / 300 + yy / 520 + 4)
MIC = _ru(.7, 3); PAP = _ru(1.1, 4) * .6 + _ru(3.2, 5) * .4; PNX = cv2.Sobel(PAP, 5, 1, 0)
SX, SY = (xx - 960) / 1250, (yy - 540) / 1250
def tiras(u, v, t, dur=1.):
    """tiras largas de luz difusa, inclinadas, passando devagar"""
    q = u * .86 + v * .50 - t * .27; b = lambda c, l, e: 1 / (1 + (np.abs((q - c + 1.7) % 3.4 - 1.7) / l) ** e)                    # tudo periodico: sem emenda
    return .20 + 1.15 * b(0, .24 * dur, 2.8) + .34 * b(.70, .085, 3) + .62 * b(-1.05, .30, 2.8) + .30 * b(1.45, .13, 3) + .12 * np.clip(-v, -.5, 1)
RP = ([0, .22, .36, .58, .88, 1.4], [(.20, .14, .105), (.44, .325, .25), (.68, .545, .435), (.90, .785, .665), (.985, .925, .845), (1., .99, .965)])
def rampa(l): return np.dstack([np.interp(l, RP[0], [c[k] for c in RP[1]]) for k in range(3)]).astype(f32)
def relevo(m, r=6.):
    d = cv2.distanceTransform((m > .5).astype(np.uint8), 2, 5); h = np.clip(d / r, 0, 1); h = cv2.GaussianBlur(np.sqrt(np.clip(1 - (1 - h) ** 2, 0, 1)).astype(f32), (0, 0), 1.2); return cv2.Sobel(h, 5, 1, 0) / 8 * r, cv2.Sobel(h, 5, 0, 1) / 8 * r
def folha(m, t):
    nx, ny = relevo(m); l = tiras(SX + ONX - nx * .95, SY + ONY - ny * .95, t); return rampa(l * (1 + MIC * .035) + .0) ** 2.2
def laca(m, t):
    nx, ny = relevo(m, 9); l = tiras(SX + ONX * .35 - nx * .9, SY + ONY * .35 - ny * .9, t + 3.1, .8); s = np.clip(l - .62, 0, 1.2)[..., None]; base = f32([.80, .045, .010]) * (.50 + .62 * np.clip(l, 0, 1))[..., None]; return base + s ** 1.6 * f32([1, .70, .58]) * .40
_vx = np.clip(1 - np.abs(SX) / .765, 0, 1); _vy = np.clip(1 - np.abs(SY) / .43, 0, 1); VIN = (_vx * _vx * (3 - 2 * _vx) * _vy * _vy * (3 - 2 * _vy)) ** .7
def papel(t): l = tiras(SX, SY, t, 1.6); return ((.0035 + .0125 * l) * (1 + PNX * .30 + MIC * .10) * VIN)[..., None].clip(0) * f32([1, .90, .86])
_l = cv2.imread(AQ + '/../../../assets/logo-ipda-oficial.png', -1); _k = 118 / _l.shape[0]; _l = cv2.resize(_l, (round(_l.shape[1] * _k), 118), interpolation=cv2.INTER_AREA).astype(f32) / 255
def traco_dial(seg, a=1.):
    """regua fina de 60 marcas: a hora passando"""
    m = np.zeros((H, W), f32); x0, x1 = 84, 1836
    for k in range(61): x = x0 + (x1 - x0) * k / 60; h = 26 if k % 5 == 0 else 13; cv2.line(m, (int(x * 16), 1010 * 16), (int(x * 16), (1010 - h) * 16), 1. if k <= seg else .28, 2 if k % 5 == 0 else 1, cv2.LINE_AA, 4)
    return m * a
def compor(t, F=(), L=(), tx=None, dial=None, logo=0.):
    o = papel(t)
    for m, fn in [(x, folha) for x in F] + [(x, laca) for x in L]:
        if m.max() < .01: continue
        s = cv2.GaussianBlur(m, (0, 0), 16); o = o * (1 - .55 * s)[..., None]; c = fn(m, t); o = o * (1 - m[..., None]) + c * m[..., None]; q = cv2.resize(np.clip(c - .62, 0, None) * m[..., None], (W // 4, H // 4), interpolation=cv2.INTER_AREA); o = o + cv2.resize(cv2.GaussianBlur(q, (0, 0), 7), (W, H)) * .22
    for m in (tx, dial):
        if m is not None: o = o * (1 - m[..., None]) + f32([.86, .72, .58]) * m[..., None]
    if logo > 0: y, x = 900, 1836 - _l.shape[1]; al = _l[..., 3:] * logo; r = o[y:y + 118, x:x + _l.shape[1]]; r[:] = r * (1 - al) + (_l[..., 2::-1] ** 2.2) * al
    b = np.clip(np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / 10, 0, 1)[..., None]; q = np.clip(o * b, 0, 1) ** (1 / 2.2) * 255; return np.clip(q + (MIC[..., None] * .55 + .5) * (q > .7), 0, 255).astype(np.uint8)
X0, X1, Y0 = 84, 1836, 78
def fila(L, y, h, gap=26):
    """L: (algarismo, peso, laca?) ocupam a largura toda conforme o peso"""
    tot = sum(max(p, 0) for _, p, _ in L); viv = [p for _, p, _ in L if p > .02]; G_ = gap * (len(viv) - 1); x = X0; F, K = novo(), novo()
    for ch, p, lac in L:
        w = (X1 - X0 - G_) * max(p, 0) / tot; alg(K if lac else F, ch, x, y, w, h); x += w + (gap if p > .02 else 0)
    return fim(F), fim(K)
def tela(r):
    t = -r + 700
    if r > 10:
        s = int(np.ceil(r)); f = s - r; mm, ss = s // 60, s % 60; d = f'{mm}{ss:02d}'; a = f'{(s + 1) // 60}{(s + 1) % 60:02d}'; u = EA(f / .55); L = []
        for k in range(len(d)):
            mud = len(a) == len(d) and a[k] != d[k]; p = 1.62 - .62 * u if mud and k < len(d) - 1 else (1.32 - .22 * u if k == len(d) - 1 else 1.); L.append((d[k], p, k == len(d) - 1))
        F, K = fila(L, Y0, 780); mi = 'minuto' if mm == 1 else 'minutos'; T = texto([('Faltam', 84, 930, 40, 500, 'ls'), (f'{mm} {mi} e {ss} segundos' if mm else f'{ss} segundos', 222, 930, 40, 500, 'ls'), ('para 2027', 1836, 930, 40, 500, 'rs')]); return compor(t, [F], [K], T, traco_dial(60 - ss if ss else 0))
    if r > 0:
        n = int(np.ceil(r)); f = n - r; e = EXPO(f / .42); lac = n % 2 == 1; F, K = novo(), novo(); Y, Hh = 62, 900; g = 30
        ant = str(n + 1) if n < 10 else None; W_ = X1 - X0; a = W_ * (1 - e)                                                  # o anterior e espremido para a direita, o novo entra pela esquerda
        def põe(s, x, w, m):
            if w < 3: return
            if len(s) == 1: alg(m, s, x, Y, w, Hh)
            else: w1 = (w - g) * .30; alg(m, s[0], x, Y, w1, Hh); alg(m, s[1], x + w1 + g, Y, w - g - w1, Hh)
        if ant and a > 3: põe(str(n), X0, max(W_ - a - g, 0), K if lac else F); põe(ant, X1 - a + (g if e > 0 else 0) * 0, a, F if lac else K)
        else: põe(str(n), X0, W_, K if lac else F)
        return compor(t, [fim(F)], [fim(K)], None, traco_dial(60 - r))
    a = -r; u = EXPO((a - 1.5) / .85); h = 900 - 170 * SM(a, 2.6, 4.); x = EXPO(a / .6); L = [('2', 1., 0), ('0', 1., 0), ('2', 1. + .45 * SM(a, 2.2, 3.6), 0), ('6', (1. + 1.2 * 0) * (1 - u), 0), ('7', 1.9 * u - .45 * SM(a, 2.6, 4.), 1)]
    if a < .6: L = [('1', (1 - x) * 4, 1)] + [(c, p * x, l) for c, p, l in L]
    F, K = fila(L, 62, h); T = texto([('Feliz ano novo', 80, 958, 128, 600, 'ls')]) * SM(a, 3.2, 4.4); return compor(t, [F], [K], T, None, SM(a, 3.8, 5.))
if __name__ == '__main__':
    if sys.argv[1] == 'quadro':
        for s, n in zip(sys.argv[2::2], sys.argv[3::2]): cv2.imwrite(n, tela(float(s))[..., ::-1])
    else:
        from multiprocessing import Pool
        de, ate, fps, lg, sai = float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; hh = lg * 9 // 16
        def _q(i): return cv2.resize(tela(de - (i + .5) / fps), (lg, hh), interpolation=cv2.INTER_AREA).tobytes()
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{lg}x{hh}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', sai], stdin=subprocess.PIPE)
        import multiprocessing as mp
        with mp.get_context('fork').Pool(4) as p:
            for b in p.imap(_q, range(round((de - ate) * fps)), chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); ff.wait(); print('ok')
