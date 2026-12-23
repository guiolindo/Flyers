"""Caixa de ferramentas para editar UMA foto por vez (individuais da debutante). Cada foto tem seu proprio arquivo em mao/, com decisoes so dela.
So luz, cor, fundo, limpeza e enquadramento. Nao muda corpo, rosto nem roupa. Coordenadas sempre 0..1 do corte."""
import cv2, numpy as np, os
from PIL import Image, ImageOps
from visual import grava, disco
P = '/tmp/claude-0/s/400216165702/ponte3/'
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(s, .3))
r_ = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
def Gg(a, s):                                        # desfoque grande, rapido
    e = max(1, int(s / 5)); H, W = a.shape[:2]
    return G(a, s) if e == 1 else cv2.resize(G(cv2.resize(a, (W // e, H // e), interpolation=cv2.INTER_AREA), s / e), (W, H), interpolation=cv2.INTER_CUBIC)


class Foto:
    def __init__(s, n, corte, lado=0, gira=0, matte=1300, cabelo=1.):
        s.n = n; im = ImageOps.exif_transpose(Image.open(f'{P}full/IMG_{n}.JPG')).convert('RGB'); m = Image.open(f'{P}masc/IMG_{n}.png').convert('L').resize(im.size)
        if gira: im, m = im.rotate(gira, Image.BICUBIC), m.rotate(gira, Image.BICUBIC)
        W, H = im.size; c = [int(corte[0] * W), int(corte[1] * H), int(corte[2] * W), int(corte[3] * H)]; im, m = im.crop(c), m.crop(c)
        if lado: t = lado / max(im.size); q = (int(im.width * t), int(im.height * t)); im, m = im.resize(q, 1), m.resize(q, 1)
        s.o = np.asarray(im).astype(np.float32) / 255; s.H, s.W = s.o.shape[:2]; s.k = max(s.H, s.W) / 1800; s.yy, s.xx = np.mgrid[0:s.H, 0:s.W].astype(np.float32); s.yy /= s.H; s.xx /= s.W
        s.m0 = np.asarray(m).astype(np.float32) / 255; s._recorte(matte, cabelo)
        s.l = s.o ** 2.2; s.f = s.F ** 2.2; s.b = s.B ** 2.2

    def _recorte(s, lado, cabelo):
        """recorte fio a fio (closed form) e cor verdadeira da borda, sem sobra do fundo antigo"""
        from pymatting import estimate_alpha_cf, estimate_foreground_ml
        cache = f'/tmp/claude-0/s/400216165702/scratchpad/mt/{s.n}_{s.W}x{s.H}_{lado}_{cabelo}.npy'; t = min(1, lado / max(s.H, s.W)); w, h = int(s.W * t), int(s.H * t); im = cv2.resize(s.o, (w, h), interpolation=cv2.INTER_AREA).astype(np.float64)
        if os.path.exists(cache): a = np.load(cache)
        else:
            m = cv2.resize(s.m0, (w, h), interpolation=cv2.INTER_AREA); e = max(h, w) / 1000; el = lambda r: cv2.getStructuringElement(2, (2 * int(r) + 1,) * 2)
            escuro = r_(.24 - G(im.mean(2).astype(np.float32), 1.5 * e), 0, .06) * m; hair = cv2.dilate((G(escuro, 4 * e) > .55).astype(np.uint8), el(3 * e))          # cabelo: faixa duvidosa bem mais larga
            s1 = cv2.erode((m > .95).astype(np.uint8), el(3 * e)); s0 = cv2.dilate((m > .05).astype(np.uint8), el(3 * e)); hb = cv2.dilate(hair, el(14 * e * cabelo)); f1 = cv2.erode((m > .95).astype(np.uint8), el(12 * e * cabelo)); f0 = cv2.dilate((m > .05).astype(np.uint8), el(13 * e * cabelo))
            tri = np.full((h, w), .5); tri[np.where(hb, f1, s1) > 0] = 1; tri[np.where(hb, f0, s0) == 0] = 0; a = estimate_alpha_cf(im, tri).astype(np.float32); os.makedirs(os.path.dirname(cache), exist_ok=True); np.save(cache, a)
        a = np.clip(cv2.ximgproc.guidedFilter(s.o.astype(np.float32), cv2.resize(a, (s.W, s.H), interpolation=cv2.INTER_CUBIC), int(3 / t) + 1, 1e-4), 0, 1) if t < 1 else a; s.a = r_(a, .03, .97).astype(np.float32)
        f, b = estimate_foreground_ml(im, cv2.resize(s.a, (w, h), interpolation=cv2.INTER_AREA).astype(np.float64), return_background=True); u = lambda q: cv2.resize(q.astype(np.float32), (s.W, s.H), interpolation=cv2.INTER_CUBIC).clip(0, 1); w3 = r_(s.a, .9, 1)[..., None]
        s.F = s.o * w3 + u(f) * (1 - w3); w3 = r_(1 - s.a, .9, 1)[..., None]; s.B = s.o * w3 + u(b) * (1 - w3)

    # --- mascaras de pincel
    def bola(s, x, y, rx, ry=None, giro=0, macio=1.):
        ry = ry or rx * s.W / s.H; dx, dy = (s.xx - x) * s.W, (s.yy - y) * s.H; c, q = np.cos(np.radians(giro)), np.sin(np.radians(giro)); u, v = (dx * c + dy * q) / (rx * s.W), (-dx * q + dy * c) / (ry * s.H); return np.exp(-(u * u + v * v) ** (1 / macio))
    def pele_(s):
        A = cv2.cvtColor((s.f.clip(0, 1) ** (1 / 2.2)).astype(np.float32), cv2.COLOR_RGB2LAB); h = np.degrees(np.arctan2(A[..., 2], A[..., 1])); c = np.hypot(A[..., 1], A[..., 2]); return G((r_(h, 28, 42) * (1 - r_(h, 80, 92)) * r_(c, 7, 13) * r_(A[..., 0], 25, 40) * r_(s.a, .6, 1)).astype(np.float32), 2 * s.k).clip(0, 1)

    # --- fundo
    def fundo(s, desfoque, ev=0, cor=1., chao=None, sombra=0.):
        """lente aberta: desfoca so o fundo (a pessoa nao vaza); chao=[y0,y1] onde o foco volta aos poucos para o piso"""
        t = min(1, 1100 / max(s.H, s.W)); w, h = int(s.W * t), int(s.H * t); z = lambda q: cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA); f = np.clip(1 - z(s.a) * 1.02, 0, 1) ** 1.5 + 1e-5; b = z(s.b); r = desfoque * s.k * t
        def desf(r):
            d = disco(r, .12); d /= d.sum(); n = cv2.filter2D(f, -1, d); c = np.dstack([cv2.filter2D(b[..., i] * f, -1, d) for i in range(3)]) / np.maximum(n, 1e-6)[..., None]; g = G(f, r * 3); g = np.dstack([G(b[..., i] * f, r * 3) for i in range(3)]) / np.maximum(g, 1e-6)[..., None]; q = r_(n, .01, .12)[..., None]; return G((c * q + g * (1 - q)).astype(np.float32), .8)
        c = cv2.resize(desf(r), (s.W, s.H), interpolation=cv2.INTER_CUBIC)
        if chao:
            mei = cv2.resize(desf(max(1.2, r * .35)), (s.W, s.H), interpolation=cv2.INTER_CUBIC); v = r_(s.yy, *chao)[..., None]; c = c * (1 - r_(v, 0, .5)) + (mei * (1 - r_(v, .5, 1)) + s.b * r_(v, .5, 1)) * r_(v, 0, .5)
        y = c.mean(2, keepdims=True); c = np.maximum(y + (c - y) * cor, 0); s.b = np.maximum(c * 2 ** ev, 0)
    def pinta(s, onde, ev, cor=(1, 1, 1), alvo='b'):                                                 # clarear/escurecer com pincel
        q = getattr(s, alvo); setattr(s, alvo, q * (1 + (2. ** ev * np.float32(cor) - 1) * onde[..., None]))
    def area(s, pts, macio=6):                                                                       # laco poligonal
        q = np.zeros((s.H, s.W), np.uint8); cv2.fillPoly(q, [np.int32(np.array(pts) * [s.W, s.H])], 255); return Gg(q.astype(np.float32) / 255, macio * s.k)
    def cor_de(s, x, y, tol=9, tl=99, r=.012):                                                       # varinha: o fundo que tem a cor deste ponto
        A = cv2.cvtColor((s.b.clip(0, 1) ** (1 / 2.2)).astype(np.float32), cv2.COLOR_RGB2LAB); A = np.dstack([G(A[..., i], 2 * s.k) for i in range(3)]); w = s.bola(x, y, r) > .5; c = np.median(A[w], 0); d = np.hypot(A[..., 1] - c[1], A[..., 2] - c[2]); return G(((1 - r_(d, tol * .7, tol * 1.4)) * (1 - r_(np.abs(A[..., 0] - c[0]), tl, tl * 1.4))).astype(np.float32), 1.5 * s.k)
    def tinge(s, onde, matiz, croma, ev=0):                                                          # muda a cor do fundo escolhido e guarda a textura
        A = cv2.cvtColor((s.b.clip(0, 1) ** (1 / 2.2)).astype(np.float32), cv2.COLOR_RGB2LAB); h = np.radians(matiz); w = onde[..., None]; q = r_(A[..., 0], 3, 45) * croma; T = np.dstack([A[..., 0], A[..., 1] * .25 + q * np.cos(h) * .75, A[..., 2] * .25 + q * np.sin(h) * .75]).astype(np.float32); s.b = s.b * (1 - w) + (cv2.cvtColor(T, cv2.COLOR_LAB2RGB).clip(0, 1) ** 2.2 * 2 ** ev) * w
    def neutro(s, onde, ev=0, lisa=.7, raio=16, tom=(0, -1)):                                        # parede amarela vira fundo de estudio: cinza neutro, bloco e sujeira alisados, sombra e luz ficam
        w = onde.astype(np.float32); l = np.dstack([Gg(s.b[..., i] * w, raio * s.k) for i in range(3)]) / np.maximum(Gg(w, raio * s.k), .02)[..., None]; b = s.b * (1 - lisa) + l * lisa
        A = cv2.cvtColor((b.clip(0, 1) ** (1 / 2.2)).astype(np.float32), cv2.COLOR_RGB2LAB); T = np.dstack([A[..., 0], A[..., 1] * .04 + tom[0], A[..., 2] * .04 + tom[1]]).astype(np.float32); w = w[..., None]; s.b = s.b * (1 - w) + (cv2.cvtColor(T, cv2.COLOR_LAB2RGB).clip(0, 1) ** 2.2 * 2 ** ev) * w
    def vao(s, pts):                                                                                 # pedaco de parede que ficou preso entre o braco e o vestido volta a ser fundo
        A = cv2.cvtColor(s.o.astype(np.float32), cv2.COLOR_RGB2LAB); h = np.degrees(np.arctan2(G(A[..., 2], 2 * s.k), G(A[..., 1], 2 * s.k))); q = cv2.dilate(((s.area(pts, 1) > .5) & (h > 60) & (A[..., 0] > 42)).astype(np.uint8), np.ones((3, 3))).astype(np.float32); q = G(q, 1. * s.k); s.a = s.a * (1 - q); s.b = s.b * (1 - q[..., None]) + s.l * q[..., None]
    def tapa(s, x, y, rx, ry, dx, dy, pessoa=0):                                                     # carimbo: textura do vizinho, com a claridade do proprio lugar
        w = r_(s.bola(x, y, rx * 1.25, ry * 1.25, macio=.5), .15, .6); M = np.float32([[1, 0, -dx * s.W], [0, 1, -dy * s.H]]); w = w[..., None]
        for q in ('b', 'o'):
            z = getattr(s, q); setattr(s, q, z * (1 - w) + cv2.warpAffine(z, M, (s.W, s.H), borderMode=cv2.BORDER_REFLECT) * w)
        if pessoa: s.a = s.a * (1 - w[..., 0])
    def ar(s, x, y, r, forca, cor):                                                                  # claridade em volta de uma lampada da cena
        d = np.hypot((s.xx - x) * s.W, (s.yy - y) * s.H) / (r * max(s.W, s.H)); s.b = s.b + (np.exp(-d * 2) * forca)[..., None] * np.float32(cor)

    # --- pessoa
    def pele(s, u, manchas=.5, oleo=.4):
        """u = largura do rosto (0..1 da largura). Tira mancha e brilho de flash; poro, pinta e contorno ficam"""
        u = u * s.W; A = cv2.cvtColor((s.f.clip(0, 1) ** (1 / 2.2)).astype(np.float32), cv2.COLOR_RGB2LAB); k = s.pele_(); L = A[..., 0]; nn = lambda q, r: Gg(q * k, r) / np.maximum(Gg(k, r), .03); mi, lo = G(L, u * .015), nn(L, u * .10); d = mi - lo; w = k * (1 - r_(np.abs(d), 5, 11))
        L = L - d * w * manchas - np.maximum(mi - nn(L, u * .45) - 6, 0) * oleo * k
        for i in (1, 2): q = G(A[..., i], u * .02); A[..., i] -= (q - nn(A[..., i], u * .12)) * w * manchas
        A[..., 0] = L; s.f = cv2.cvtColor(A, cv2.COLOR_LAB2RGB).clip(0, 1) ** 2.2
    def detalhe(s, onde, fino=.3, medio=.2):
        A = cv2.cvtColor((s.f.clip(0, 1) ** (1 / 2.2)).astype(np.float32), cv2.COLOR_RGB2LAB); L = A[..., 0]; g1, g2 = G(L, 1.3 * s.k), Gg(L, 12 * s.k); A[..., 0] = np.clip(L + ((L - g1) * fino + (g1 - g2) * medio) * onde, 0, 100); s.f = cv2.cvtColor(A, cv2.COLOR_LAB2RGB).clip(0, 1) ** 2.2
    def contorno(s, x, y, forca, cor, larg=9):                                                       # luz de recorte vinda do lado de (x, y)
        S = Gg(s.a, larg * s.k); gx, gy = cv2.Sobel(S, 5, 1, 0), cv2.Sobel(S, 5, 0, 1); dx, dy = (x - s.xx) * s.W, (y - s.yy) * s.H; q = np.clip(-(gx * dx + gy * dy) / ((np.hypot(gx, gy) + 1e-6) * (np.hypot(dx, dy) + 1)), 0, 1) * np.clip((1 - S) * 2, 0, 1) * s.a; q = G(q.astype(np.float32), 2 * s.k) * s.a; s.f = s.f * (1 + q * forca)[..., None] + (q * forca * .03)[..., None] * np.float32(cor)

    # --- final
    def junta(s, abraco=.15, halo=.5):
        a = s.a[..., None]; bb = np.dstack([Gg(s.b[..., i].astype(np.float32), 20 * s.k) for i in range(3)]); w = np.clip((1 - Gg(s.a, 7 * s.k)) * 1.5, 0, 1) * abraco; x = s.b * (1 - a) + (s.f + bb * w[..., None]) * a
        l = x.mean(2).astype(np.float32); p = np.maximum(l - np.maximum(Gg(l, 6 * s.k) * 1.5, .35), 0) * s.a * (1 - s.pele_()); s.x = x + ((G(p, 2 * s.k) * 1.4 + Gg(p, 10 * s.k) * 1.2) * halo)[..., None] * np.float32([1, .95, .96])
    def flores(s, itens):                                                                            # primeiro plano desfocado com flor/balao real da festa; x, y em 1800 deste corte
        from visual import frente; s.x = frente(s.x, s.k, P + 'full', itens)
    def cor(s, ev=0, contraste=.02, frio=1., quente=1., preto=1.5, sat=1., vinheta=.15, cx=.5, cy=.45, grao=.008):
        x = np.clip(s.x * 2 ** ev, 0, None); x = np.where(x > .68, .68 + .28 * (1 - np.exp(-(x - .68) / .28)), x) ** (1 / 2.2); A = cv2.cvtColor(x.astype(np.float32), cv2.COLOR_RGB2LAB); L = A[..., 0]; so, al = 1 - r_(L, 4, 45), r_(L, 50, 92); A[..., 1:] *= sat
        A[..., 1] += -1.0 * so * frio + .4 * al * quente; A[..., 2] += -1.8 * so * frio + 1.4 * al * quente; t = L / 100; A[..., 0] = 100 * (t + contraste * np.sin((t - .5) * 2 * np.pi)) + preto * (1 - t) ** 6; x = cv2.cvtColor(A, cv2.COLOR_LAB2RGB)
        d = np.hypot((s.xx - cx) / .68, (s.yy - cy) / .72); x = x * 2 ** (-vinheta * r_(d, .55, 1.4))[..., None]; x = x + (G(np.random.default_rng(5).normal(0, 1, (s.H, s.W)).astype(np.float32), .6 * max(1, s.k)) * grao * (1 - .6 * r_(L, 55, 90)))[..., None]; s.r = (x.clip(0, 1) * 255 + .5).astype(np.uint8)
    def salva(s, pasta): os.makedirs(pasta, exist_ok=True); grava(s.r, f'{P}full/IMG_{s.n}.JPG', f'{pasta}/IMG_{s.n}.JPG')
