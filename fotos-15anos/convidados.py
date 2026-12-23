"""Fotos sem a debutante (ou com pouca mudanca): luz no rosto, fundo um passo atras, profundidade, tecido com textura e cor viva.
uso: convidados.py <originais> <base> <mascaras> <pele> <saida> <ajustes.json> <lado|0> nomes...
ajustes por foto: modo gente|grupo|cena, forca, rosto (L alvo), fundo (ev), roupa (ev na roupa clara), luz (clarao atras), desfoque, cor, fora"""
import os, sys, json, cv2, numpy as np
from PIL import Image
from suave import abre
from vestido import corte
from visual import grava
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(float(s), .3)); r_ = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
GF = lambda a, r, e: cv2.ximgproc.guidedFilter(a, a, int(r), e)
MODO = dict(gente=dict(rosto=56, fundo=-.45, luz=.5, desfoque=5, cor=1.16, sombra=0., textura=.45), grupo=dict(rosto=56, fundo=-.22, luz=.25, desfoque=0, cor=1.14, sombra=.35, textura=.4), cena=dict(rosto=0, fundo=0., luz=0., desfoque=0, cor=1.2, sombra=.75, textura=.5))


def edita(v, m, pm, modo='gente', forca=1., **o):
    o = {**MODO[modo], **o}; h, w = v.shape[:2]; k = max(h, w) / 1800; x = (v.astype(np.float32) / 255) ** 2.2; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); xx /= w; yy /= h
    m = G(np.clip((m - .1) / .8, 0, 1), .8 * k); pele = np.maximum(pm[..., 0], pm[..., 1]) * m; rosto = pm[..., 1] * m; L0 = cv2.cvtColor(v.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)[..., 0]
    # 1) luz do rosto ate o alvo; luz suave que cai sobre o corpo, nunca estoura
    if modo != 'cena' and (rosto > .5).mean() > .0002:
        F = G((rosto > .5).astype(np.float32), 14 * k); loc = G(L0 * (rosto > .5), 14 * k) / np.maximum(F, .02); md = float(np.median(L0[rosto > .5])); ev = np.clip((o['rosto'] - md) / 14, -.2, .38)
        falta = np.where(F > .03, np.clip((o['rosto'] - loc) / 14, -.4, .42), ev).astype(np.float32); W = r_(F, .02, .4); campo = G(W * falta + (1 - W) * ev * .55, 22 * k); x = x * 2 ** (campo * (.25 + .75 * m) * forca * np.where(campo > 0, 1 - .95 * r_(G(L0, 6 * k), 60, 80) * (1 - .4 * pele), 1))[..., None]
    # 2) fundo: um passo atras, com profundidade e um clarao suave atras das pessoas
    f = 1 - m; bg = x
    if o['desfoque']:
        q = o['desfoque'] * k; pf = f[..., None]; bg = np.dstack([G(x[..., i] * f, q) for i in range(3)]) / np.maximum(G(f, q), .02)[..., None]; perto = r_(yy, .8, 1.02)[..., None] * .7; bg = bg * (1 - perto) + x * perto
        bg = np.where(G(f, q)[..., None] > .03, bg, x)
    if m.sum() > 50: cx, cy = float((xx * m).sum() / m.sum()), float((yy * m).sum() / m.sum())
    else: cx, cy = .5, .5
    d = np.hypot((xx - cx) / .55, (yy - cy + .12) / .62); bg = bg * 2 ** ((o['fundo'] * r_(d, .25, 1.2) * 1.6 + o['luz'] * np.exp(-(d / .75) ** 2)) * forca)[..., None]; x = bg * f[..., None] + x * m[..., None]
    if o.get('roupa'): x = x * 2 ** (o['roupa'] * m * (1 - np.maximum(pele, 0)) * r_(G(L0, 4 * k), 60, 80))[..., None]
    # 3) sombra aberta nas cenas
    A = cv2.cvtColor((x.clip(0, 4) / np.maximum(1, x.max(2, keepdims=True))).clip(0, 1).astype(np.float32) ** (1 / 2.2), cv2.COLOR_RGB2LAB); L = A[..., 0]
    if o['sombra']: b = GF(L / 100, 24 * k, 4e-3); L = L * (1 + o['sombra'] * forca * (1 - r_(b, .12, .5)) * r_(b, .015, .1) * .75)
    # 4) relevo: textura no tecido e no cenario, pele so com volume
    b1, b2 = GF(L / 100, 3 * k + 1, 1e-3) * 100, GF(L / 100, 26 * k, 6e-3) * 100; t = o['textura'] * forca; ru = r_(L, 6, 24); L = b2 + (b1 - b2) * (1 + t * (1 - 1.1 * np.maximum(pele, G(rosto, 6 * k))) * ru) + (L - b1) * (1 + t * .9 * (1 - pele) * ru * r_(m + .3, .2, 1) - .12 * pele * forca)
    z = L / 100; L = 100 * (z + .05 * forca * (1 - .75 * pele) * np.sin((z - .5) * 2 * np.pi)); L = np.where(L > 80, 80 + 14 * (1 - np.exp(-(L - 80) / 14)), L)
    # 5) cor: viva onde estava apagada, pele natural; amarelo do cenario sai
    c = np.hypot(A[..., 1], A[..., 2]); viv = 1 + (o['cor'] - 1) * forca * (1 - r_(c, 45, 80)) * (1 - .8 * pele) * r_(c, 3, 10); hu = np.degrees(np.arctan2(A[..., 2], A[..., 1])); am = r_(hu, 55, 70) * (1 - r_(hu, 100, 115)) * f * (1 - r_(c, 32, 50)) if modo != 'cena' else 0 * f
    A[..., 1] *= viv * (1 - .45 * am * forca); A[..., 2] *= viv * (1 - .45 * am * forca); so = 1 - r_(L, 6, 40); A[..., 2] -= 2.2 * so * f * forca; A[..., 0] = L.clip(0, 100)
    r = cv2.cvtColor(A.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1); d = np.hypot((xx - .5) / .72, (yy - .5) / .72); r = r * 2 ** (-.28 * forca * r_(d, .6, 1.25))[..., None]
    r = r + (G(np.random.default_rng(3).normal(0, 1, (h, w)).astype(np.float32), .6 * max(1, k)) * .006)[..., None]; return (r.clip(0, 1) * 255 + .5).astype(np.uint8)


if __name__ == '__main__':
    e, va, mm, pp, sd, j, lado, *so = sys.argv[1:]; J = json.load(open(j)); os.makedirs(sd, exist_ok=True); lado = int(lado)
    for n in so:
        o, v = abre(f'{e}/{n}'), abre(f'{va}/{n}'); h, w = v.shape[:2]; x, y = corte(n, o, v); m = cv2.resize(np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L')), o.shape[1::-1])[y:y + h, x:x + w]; m = cv2.resize(m, (w, h)); pm = cv2.imread(f'{pp}/{n[:-4]}.png')
        if lado: t = lado / max(h, w); q = (int(w * t), int(h * t)); v, m = cv2.resize(v, q, interpolation=cv2.INTER_AREA), cv2.resize(m, q, interpolation=cv2.INTER_AREA)
        pm = cv2.resize(pm, v.shape[1::-1]).astype(np.float32) / 255; r = edita(v, m.astype(np.float32) / 255, pm, **J.get(n, {}))
        grava(r, f'{e}/{n}', f'{sd}/{n}'); print(n, flush=True)
