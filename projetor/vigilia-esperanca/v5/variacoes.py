"""tres trocas para a vela do I (imagem parada, para o Guilherme escolher).   uso: variacoes.py estrela|lamparina|chama <pasta das camadas> <png>"""
import os, sys, numpy as np, cv2
V, P, SAI = sys.argv[1:4]; os.environ.update(dict(estrela=dict(LUZ_DX='0', LUZ_DY='-14'), lamparina=dict(LUZ_DX='74', LUZ_DY='-26'), chama=dict(LUZ_DX='0', LUZ_DY='-16'))[V])
import cena as c; f32 = np.float32; H, W = 1080, 1920; T0 = 2.2
lin = lambda n: (cv2.imread(n)[..., ::-1].astype(f32) / 255) ** 2.2
L = cv2.imread('letras_sv.png', -1); A = L[..., 3].astype(f32) / 255; let = (L[..., 2::-1].astype(f32) / 255) ** 2.2
F = lin(P + '/F0539.jpg'); LG = c.logo()[..., None]; logo = F * LG; X0, Y0 = c.M['cx'], c.M['tV']
def G(a, s): return cv2.GaussianBlur(a, (0, 0), s)
def poe(o, cor, m): return o * (1 - m[..., None]) + cor * m[..., None]
def chama(esc, dx, dy):
    """a mesma chama realista, em outro tamanho e lugar (base da chama = pavio)"""
    M = f32([[esc, 0, X0 + dx - esc * X0], [0, esc, Y0 - 12 + dy - esc * (Y0 - 12)]]); f = F * (np.exp(-(((c.XF - X0) / 105) ** 2 + ((c.YF - Y0 + 82) / 118) ** 2) ** 1.6))[..., None]; return cv2.warpAffine(f, M, (W, H))
def poly(pts, ss=4): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.round(np.array(p) * 16)) for p in pts], 255, cv2.LINE_AA, 4); return m.astype(f32) / 255
def bez(*P): t = np.linspace(0, 1, 40)[:, None]; P = [np.array(p, float) for p in P]; return (1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t * t * (1 - t) * P[2] + t ** 3 * P[3]
if V == 'estrela':
    # a noite acabando: azul fundo em cima, a claridade subindo atras do povo de maos levantadas
    ceu = np.clip((c.YF - 360) / 560, 0, 1)[..., None]; am = np.exp(-((c.YF - 905) / 175) ** 2)[..., None] * (.35 + .65 * np.exp(-((c.XF - 960) / 640) ** 2))[..., None]
    ig = cv2.resize(cv2.warpAffine(c.IG, f32([[1, 0, -20], [0, 1, 0]]), (c.w_, c.h_)), (W, H)); sil = np.clip(.12 + ig * 1.5, 0, 1)[..., None]
    fundo = (f32([.010, .026, .085]) * (1 - ceu) * 2.2 + am * f32([1, .32, .06]) * 2.6 * sil + am ** 3 * f32([1, .58, .22]) * 1.5 * sil) * c.VINH ** .62
    r = np.random.default_rng(5); es = np.zeros((H, W, 3), f32)
    for _ in range(150):
        x, y, b = r.uniform(120, 1800), r.uniform(40, 690), r.random() ** 3; cv2.circle(es, (int(x * 16), int(y * 16)), int((.7 + 1.3 * b) * 16), tuple(float(v) for v in f32([.8, .88, 1]) * (.25 + .9 * b)), -1, cv2.LINE_AA, 4)
    es = (es + G(es, 3) * .8) * c.VPT
    n = c.fundo(T0, 1., 0.) * f32([.80, .92, 1.35]) * .62; o = fundo + es + n
    # estrela: quatro pontas longas, a de baixo maior (desce para o I), quatro curtas, miolo branco
    dx, dy = c.XF - X0, c.YF - (Y0 - 98); ax_, ay_ = np.abs(dx), np.abs(dy); st = np.zeros((H, W), f32); cy = Y0 - 98
    p4 = lambda R, q, rb, a0=0: [[X0 + (R[i // 2] if i % 2 == 0 else q) * np.sin(a0 + i * np.pi / 4), cy - (R[i // 2] if i % 2 == 0 else q) * np.cos(a0 + i * np.pi / 4)] for i in range(8)]
    m1 = poly([p4((104, 66, 84, 66), 9.5, 0)]); m2 = poly([p4((38, 38, 38, 38), 9, 0, np.pi / 4)]); st = np.maximum(m1, m2); rr = np.hypot(dx, dy)
    corE = f32([1, .97, .88]) * 1.1 * np.exp(-(rr / 95) ** 2)[..., None] + f32([1, .74, .34]) * (1 - np.exp(-(rr / 95) ** 2))[..., None]
    ha = (G(st, 5) * .9 + G(st, 16) * 1.1 + G(st, 46) * 1.5)[..., None] * f32([1, .74, .40]); risco = (np.exp(-ay_ / 1.6) * np.exp(-(ax_ / 140) ** 1.3) * .8 + np.exp(-ax_ / 1.4) * np.exp(-(ay_ / 118) ** 2) * .5)[..., None] * f32([1, .86, .62])
    o = o * (1 - A[..., None]); o = poe(o, let, A); luzE = o + ha + risco * (1 - A[..., None]); o = poe(luzE, corE, st) + (np.exp(-(rr / 13) ** 2) * 1.2)[..., None]
else:
    o = c.fundo(T0, 1., 1.) * (1 - A[..., None]); halo = F * np.maximum(c.VINH ** .55, 0) * (1 - np.exp(-(((c.XF - X0) / 80) ** 2 + ((c.YF - Y0 + 82) / 110) ** 2) ** 2))[..., None] * (1 - LG); o = poe(o + halo * .8 * (1 - A[..., None]), let, A)
    if V == 'chama': o = o + chama(1.0, 0, -15)
    else:
        # lamparina biblica: barro, baixa e redonda, bico curto com o pavio, asa pequena atras; sem tampa nem pescoco
        x, y = X0 - 4, Y0 - 30; tt = np.linspace(0, 2 * np.pi, 90)
        corpo = np.r_[bez((x - 60, y - 9), (x - 62, y + 12), (x - 38, y + 24), (x - 16, y + 25)), bez((x - 16, y + 25), (x + 14, y + 26), (x + 40, y + 22), (x + 58, y + 6)), bez((x + 58, y + 6), (x + 70, y - 2), (x + 86, y - 2), (x + 91, y - 9)), bez((x + 91, y - 9), (x + 92, y - 17), (x + 78, y - 18), (x + 62, y - 15)), bez((x + 62, y - 15), (x + 30, y - 24), (x - 30, y - 26), (x - 60, y - 9))]
        al = np.c_[x - 64 + 15 * np.cos(tt), y - 5 + 17 * np.sin(tt)]; fu = np.c_[x - 66 + 6.5 * np.cos(tt), y - 5 + 8 * np.sin(tt)]; pe = np.array([(x - 30, y + 22), (x + 20, y + 22), (x + 24, y + 29), (x - 34, y + 29)], float)
        mc = np.maximum.reduce([poly([corpo]), poly([al]) * (1 - poly([fu])), poly([pe])])
        h = G(mc, 3.2); gx, gy = cv2.Sobel(h, 5, 1, 0), cv2.Sobel(h, 5, 0, 1); lx, ly = X0 + 78 - c.XF, Y0 - 80 - c.YF; q = -(gx * lx + gy * ly) / (np.hypot(lx, ly) + 1); vv = np.clip((c.YF - (y - 34)) / 66, 0, 1)
        cor = (f32([.78, .33, .13]) * (1 - vv)[..., None] + f32([.26, .075, .022]) * vv[..., None]) * (.80 + .55 * np.exp(-np.hypot(lx, ly) / 70))[..., None] + (np.clip(q, 0, 1) * 2.2)[..., None] * f32([1, .80, .42]); cor = cor * (1 - .5 * np.clip(-q, 0, 1))[..., None]
        fr = np.exp(-(np.abs(np.hypot((c.XF - x + 6) / 27, (c.YF - y + 17) / 4.2) - 1) / .22) ** 2)[..., None]; fu_ = (np.hypot((c.XF - x + 6) / 23, (c.YF - y + 17) / 3) < 1)[..., None]; ba = np.exp(-((c.YF - y - 4) / 1.4) ** 2)[..., None]; cor = cor * (1 - .72 * fu_) * (1 - .30 * ba) * (1 + .35 * fr) * (1 + G(np.random.default_rng(2).normal(0, 1, (H, W)).astype(f32), 1.1) * .22)[..., None]
        o = poe(o, cor, mc) + chama(.84, 79, -36)
o = np.maximum(o * (1 - LG), 0) + logo; o = o + c.frente(4.35, A, c.borda(A)) * 0
cv2.imwrite(SAI, c.fecha(o, 1.)[..., ::-1])
