"""Clima de festa a noite (2a etapa): o olho vai para as pessoas. Referencia: casamento com flash direto (preto real, fundo caindo, pele quente com volume).
So luz e cor; nao muda forma de ninguem. Parede cai e esquenta, decoracao cai menos, chao cai nas pontas, pessoas ganham volume e brilho.
uso: clima.py <originais> <album> <mascaras> <pele> <saida> <lado|0> <ajustes.json|-> nomes...   ajustes por foto: parede, decor, volume, ev, corte[0..1]"""
import cv2, json, numpy as np, os, sys
from PIL import Image
from suave import abre
from vestido import corte
from visual import grava
PAD = dict(parede=-2.1, decor=.10, volume=1., ev=-.02, muro=1., perto=None, vale=None, fica=None, corte=None, raio=1.)
r_ = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def G(a, s):
    e = max(1, int(s / 5)); H, W = a.shape[:2]
    return cv2.GaussianBlur(a, (0, 0), max(s, .3)) if e == 1 else cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // e, H // e), interpolation=cv2.INTER_AREA), (0, 0), s / e), (W, H), interpolation=cv2.INTER_LINEAR)
lab = lambda x: cv2.cvtColor(x.astype(np.float32), cv2.COLOR_RGB2LAB)
def clima(v, m, pm, **o):
    o = {**PAD, **o}; H, W = v.shape[:2]; k = max(H, W) / 1800; x = v.astype(np.float32) / 255; A = lab(x); L = A[..., 0]; c = np.hypot(A[..., 1], A[..., 2])
    m = cv2.ximgproc.guidedFilter(x, m, max(2, int(5 * k)), 1e-4).clip(0, 1); m = r_(m, .30, .97)
    # quem importa: rostos grandes + corpo -> poca de luz
    rosto = (pm[..., 1] > .5).astype(np.float32); n, l, s, q = cv2.connectedComponentsWithStats(rosto.astype(np.uint8)); alvo = np.zeros((H, W), np.float32); mx = s[1:, 4].max() if n > 1 else 0
    for i in range(1, n):
        if s[i, 4] < mx * .3: continue
        r = np.sqrt(s[i, 4]); cv2.ellipse(alvo, (int(q[i][0]), int(q[i][1] + r * 1.6)), (int(r * 2.4), int(r * 4.2)), 0, 0, 360, 1, -1)
    lado = max(H, W); poca = G(alvo, lado * .09 * o['raio']); poca = poca / max(poca.max(), 1e-3) if mx else np.ones((H, W), np.float32)
    # parede = bege/amarelado, area grande; o resto (arco, baloes, mesa, 15, piso, flores) e cena e quase nao cai
    a1, b1_ = G(A[..., 1], 6 * k), G(A[..., 2], 6 * k); hu = np.degrees(np.arctan2(b1_, a1)); cs = np.hypot(a1, b1_)
    perto = o['perto'] if o['perto'] is not None else mx > .0045 * H * W                        # rosto grande no quadro = foto de perto: nao ha mesa/pedestal bege para confundir com parede
    h0, h1, cmin = (-35, -10, .4) if perto else (50, 66, 2.5); forte = r_(G(c, 1.2 * k), 17, 27) * (1 - r_(np.abs(np.degrees(np.arctan2(G(A[..., 2], 1.2 * k), G(A[..., 1], 1.2 * k))) - 12), 34, 46))   # rosa/vinho/vermelho da decoracao
    par = (r_(hu, h0, h1) * (1 - r_(hu, 118, 135)) * r_(cs, cmin, cmin * 2) * (1 - r_(cs, 22, 34)) * r_(G(L, 6 * k), 13, 22) * (1 - r_(L, 74, 86)) * (1 - forte) * (m < .03)).astype(np.float32)
    z = 4; q = cv2.resize(par, (W // z, H // z), interpolation=cv2.INTER_AREA); el = lambda r: cv2.getStructuringElement(2, (int(r * k / z) * 2 + 1,) * 2); bi = cv2.morphologyEx((q > .45).astype(np.uint8), cv2.MORPH_OPEN, el(12)); n2, l2, s2, _ = cv2.connectedComponentsWithStats(bi)
    for i in range(1, n2):
        if s2[i, 4] < .006 * bi.size: bi[l2 == i] = 0
    mq, fq = [cv2.resize(t_.astype(np.float32), (W // z, H // z), interpolation=cv2.INTER_AREA) for t_ in (m, forte)]
    bi = np.maximum(cv2.morphologyEx(bi, cv2.MORPH_CLOSE, el(40 if perto else 12)), cv2.dilate(bi, el(9))); bi = np.maximum(bi * (1 - (fq > .5)), cv2.dilate(bi, el(30)) * (mq > .02))      # a parede continua por tras da pessoa: sem anel claro no contorno
    par = cv2.ximgproc.guidedFilter(x, cv2.resize(bi.astype(np.float32), (W, H)), int(6 * k), 1e-3).clip(0, 1); par = r_(par, .12, .7) * (1 - forte) * o['muro']; deco = 1 - par
    for x0, y0, x1, y1 in o['vale'] or []: par[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1                 # canto de parede que a cor da luz da festa escondeu
    for fx, fy, rx in o['fica'] or []:                                                                              # balao claro ou transparente: continua aceso
        t_ = np.zeros((H, W), np.float32); cv2.circle(t_, (int(fx * W), int(fy * H)), int(rx * W), 1, -1); par = par * (1 - G(t_, 2.5 * k))
    Ls = G(L, 14 * k); deco = 1 - par
    ev = (o['parede'] * r_(Ls, 6, 40) * (1 - deco) + o['decor'] * deco * r_(L, 8, 30)) * (1.1 - .4 * poca); ev = np.where(L < 100, ev, ev)
    lin = x ** 2.2; livre = 1 - m; pq = lambda a: cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA); lv = pq(livre * par) ** 2 + 1e-4   # parede lisa: chapisco some, profundidade aparece
    liso = np.dstack([G(pq(lin[..., i]) * lv, 7 * k) / G(lv, 7 * k) for i in range(3)]); liso = cv2.resize(liso.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); lw = ((1 - deco) * r_(L, 14, 30) * .55)[..., None]; lin = lin * (1 - lw) + liso * lw
    fundo = lin * (2 ** G(ev.astype(np.float32), 2 * k))[..., None]
    B = lab(fundo.clip(0, 1) ** (1 / 2.2)); w = (1 - deco) * r_(B[..., 0], 3, 22); B[..., 1] += w * (2.2 - B[..., 1] * .35); B[..., 2] += w * (5.5 - B[..., 2] * .45)      # parede: marrom quente e fechado, nao bege nem verde
    B[..., 1:] *= (1 + .16 * deco * r_(c, 10, 25) * (1 - r_(c, 50, 75)))[..., None]
    fundo = cv2.cvtColor(B, cv2.COLOR_LAB2RGB).clip(0, 1) ** 2.2
    # pessoas: luz na regiao dos rostos, queda para baixo/pontas, volume medio
    P = A.copy(); pele = np.clip(np.maximum(pm[..., 0], pm[..., 1]), 0, 1); pl = G(pele, 3 * k); b1 = cv2.ximgproc.guidedFilter(L / 100, L / 100, int(38 * k), .01) * 100; b0 = G(L, 2.2 * k); d = np.clip(b0 - b1, -14, 14); f = L - b0
    N = b1 + d * (1 + (.42 - .20 * pl) * o['volume']) + f * (1.12 - .12 * pl)
    t = N / 100; N = 100 * (t + (.045 - .02 * pl) * np.sin((t - .5) * 2 * np.pi)); N = N - 3.2 * (1 - r_(N, 6, 34)) * (1 - pl)                                            # preto fecha
    P[..., 0] = np.clip(N, 0, 100); g = 1 + .05 * r_(c, 8, 20) * (1 - r_(c, 45, 70)); P[..., 1] *= g; P[..., 2] *= g
    pes = cv2.cvtColor(P, cv2.COLOR_LAB2RGB).clip(0, 1) ** 2.2; ganho = o['ev'] * poca - .38 * (1 - poca); ganho = ganho - .28 * pl * r_(b0, 66, 84); teto = 1 - r_(L, 76, 92); ganho = np.where(ganho > 0, ganho * teto, ganho); pes = pes * (2 ** ganho)[..., None]
    y = fundo * (1 - m[..., None]) + pes * m[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = (float((poca * xx).sum() / poca.sum()), float((poca * yy).sum() / poca.sum())) if mx else (W / 2, H / 2); vg = np.hypot((xx - cx) / W / .75, (yy - cy) / H / .85); y = y * (2 ** (-.45 * r_(vg, .55, 1.15)))[..., None]
    return (y.clip(0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8), m
if __name__ == '__main__':
    e, va, mm, pp, sd, lado, aj, *so = sys.argv[1:]; os.makedirs(sd, exist_ok=True); lado = int(lado); aj = json.load(open(aj)) if aj != '-' else {}
    for n in so:
        o, v = abre(f'{e}/{n}'), abre(f'{va}/{n}'); h, w = v.shape[:2]; x, y = corte(n, o, v); m = cv2.resize(np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L')), o.shape[1::-1])[y:y + h, x:x + w]; pm = cv2.resize(cv2.imread(f'{pp}/{n[:-4]}.png'), (w, h)); a = aj.get(n[4:8], {})
        if lado: t = lado / max(h, w); q = (int(w * t), int(h * t)); v, m, pm = [cv2.resize(i, q, interpolation=cv2.INTER_AREA) for i in (v, m, pm)]
        r, mf = clima(v, m.astype(np.float32) / 255, pm.astype(np.float32) / 255, **a)
        if a.get('corte'): c = a['corte']; H, W = r.shape[:2]; r = r[int(c[1] * H):int(c[3] * H), int(c[0] * W):int(c[2] * W)].copy()
        grava(r, f'{e}/{n}', f'{sd}/{n}'); cv2.imwrite(f'{sd}/{n[:-4]}_m.png', (mf * 255).astype(np.uint8)); print(n, r.shape, flush=True)
