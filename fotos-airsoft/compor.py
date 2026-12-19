"""Coloca as pessoas da foto (com as armas) no cenário 3D do galpão (cenario_galpao.py, renderizado no PC) e integra:
  * exposição/cor da pessoa puxadas para a luz do galpão (escuro e frio; pele protegida, um pouco quente);
  * a luz das janelas (direita) vira contraluz frio na borda direita; a luz do fundo "abraça" as bordas (light wrap);
  * chão: sombra de contato sob os tênis + sombra projetada da luz da janela (para a esquerda);
  * névoa do chão passando na frente dos pés; grão e nitidez iguais na imagem toda; vinheta.
uso: python3 fotos-airsoft/compor.py foto.jpg cenario.png saida.jpg [--escala 1.0] [--dy 0]
"""
import argparse
import os
import sys
import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editar as E  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('foto')
ap.add_argument('cenario')
ap.add_argument('saida')
ap.add_argument('--escala', type=float, default=1.0, help='tamanho da pessoa no cenário')
ap.add_argument('--dy', type=float, default=0.0, help='desloca a pessoa (fração da altura)')
ap.add_argument('--excluir', action='append', default=[], help='x0,y0,x1,y1 (px): tira do recorte (ex.: pano do cenário colado no corpo)')
o = ap.parse_args()

im = Image.open(o.foto).convert('RGB')
a = np.asarray(im).astype(np.float32) / 255
h, w = a.shape[:2]
m = E.mascara(im)
for r in o.excluir:
    x0, y0, x1, y1 = [int(v) for v in r.split(',')]
    m[y0:y1, x0:x1] = 0
gm = E.guiada(m, a, 6)
gm = np.clip((gm - .04) / .92, 0, 1)
gm = np.minimum(gm, E.blur(cv2.erode(gm, np.ones((5, 5), np.uint8)), 1.2) * 1.02)          # tira 2 px de franja
dentro = (m > .9).astype(np.float32)
num = np.dstack([E.blur(a[..., c] * dentro, 6) for c in range(3)])
den = E.blur(dentro, 6)[..., None]
cor_dentro = np.where(den > 1e-3, num / np.maximum(den, 1e-3), a)
franja = np.clip((.97 - E.guiada(m, a, 3)) / .35, 0, 1) * (cv2.dilate((m > .3).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)   # faixa da borda: troca a cor da parede antiga pela cor de dentro
a = a * (1 - franja[..., None]) + cor_dentro * franja[..., None]
bg = np.asarray(Image.open(o.cenario).convert('RGB').resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
# galpão bem mais escuro (meios-tons afundam; os fachos e as manchas de sol continuam claros)
Lb = E.luma(bg)[..., None]
bg = E.srgb(E.lin(bg) * (.28 + .9 * np.clip((Lb - .45) / .4, 0, 1) ** 1.5))
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
FRIO = np.array([.72, .86, 1.0])

# ---- pessoa: escala/posição (os pés continuam no chão do cenário)
if o.escala != 1.0 or o.dy:
    M = cv2.getRotationMatrix2D((w / 2, h), 0, o.escala)
    M[1, 2] += o.dy * h
    a = cv2.warpAffine(a, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    gm = cv2.warpAffine(gm, M, (w, h))
ys, xs = np.nonzero(gm > .5)
pe_y = int(np.percentile(ys, 99.7))
corpo_x0, corpo_x1 = np.percentile(xs, 2), np.percentile(xs, 98)

# ---- cor da pessoa para a luz do galpão
sk = E.pele(a) * gm
L = E.luma(a)[..., None]
pessoa = E.srgb(E.lin(a) * .42)                                       # -1,2 EV: o galpão é escuro
# luz principal quente vinda da frente-esquerda (luminária): mais forte no lado esquerdo do corpo e no alto
xs_, ys_ = np.nonzero(gm.T > .5)
key = np.clip(1.35 - (xx - xs_.min()) / max(1, (xs_.max() - xs_.min())) * .75, .55, 1.35) * np.clip(1.2 - yy / h * .5, .7, 1.2)
pessoa = E.srgb(E.lin(pessoa) * key[..., None] * np.array([1.06, 1.0, .9]))
pessoa = pessoa * np.array([.96, .99, 1.04])                          # ambiente frio
pessoa = pessoa * (1 - .35 * sk[..., None]) + np.clip(pessoa * np.array([1.06, 1.0, .9]), 0, 1) * .35 * sk[..., None]
# luz de frente vinda da luminária quente (rosto/peito mais claros que as pernas: cai com a altura)
queda = np.clip(1.15 - (yy / h) * .9, .45, 1.1)
pessoa = pessoa * 1.0
det = pessoa - np.dstack([E.blur(pessoa[..., c], w * .008) for c in range(3)])
pessoa = pessoa + det * (.45 * (1 - .85 * sk))[..., None]

# ---- sombras no chão (antes de pôr a pessoa)
som = np.zeros((h, w), np.float32)
proj = np.zeros((h, w), np.float32)
poca = np.zeros((h, w), np.float32)
nucleo = np.zeros((h, w), np.float32)
# pé por pé: componentes da máscara só na metade de baixo (as pernas se separam mesmo quando os corpos se encostam)
pernas = ((gm > .5) & (yy > h * .55)).astype(np.uint8)
n_, lab = cv2.connectedComponents(pernas)
solas = []
for k in range(1, n_):
    comp = (lab == k)
    if comp.sum() < gm.size * .004:
        continue
    yk, xk = np.nonzero(comp)
    y_fundo = np.percentile(yk, 99.5)
    if y_fundo < h * .72:                                           # não é pé (ex.: ponta do cano)
        continue
    baixo = comp & (yy > y_fundo - h * .10)                         # só a parte dos pés
    cols = np.nonzero(baixo.any(0))[0]
    if not len(cols):
        continue
    grupos, ini = [], cols[0]                                       # separa os tênis por colunas vazias
    for c0, c1 in zip(cols[:-1], cols[1:]):
        if c1 - c0 > 6:
            grupos.append((ini, c0)); ini = c1
    grupos.append((ini, cols[-1]))
    for g0, g1 in grupos:
        if g1 - g0 < w * .02:
            continue
        sub = baixo[:, g0:g1 + 1]
        ys_ = np.nonzero(sub.any(1))[0]
        solas.append(((g0 + g1) // 2, int(ys_.max()), (g1 - g0) // 2, comp))
for cxk, pe, meia, comp in solas:
    if pe >= h - 6:                                                   # pé fora do quadro
        continue
    cv2.ellipse(som, (cxk, pe - int(h * .004)), (int(meia * 1.0) + 6, int(h * .005)), 0, 0, 360, 1, -1)
    cv2.ellipse(nucleo, (cxk, pe - int(h * .002)), (int(meia * .85), max(3, int(h * .0022))), 0, 0, 360, 1, -1)   # onde a sola toca
    poca = np.maximum(poca, np.exp(-(((xx - cxk + w * .04) / (w * .30)) ** 2 + ((yy - pe) / (h * .07)) ** 2)))
for k in range(1, n_):
    comp = (lab == k)
    if comp.sum() < gm.size * .004:
        continue
    pe = int(np.percentile(np.nonzero(comp)[0], 99.5))
    if h * .72 < pe < h - 6:
        pr = cv2.warpAffine(comp.astype(np.float32), np.float32([[1, -.9, .9 * pe], [0, .18, pe * .82]]), (w, h))
        proj = np.maximum(proj, pr)
bg = E.tela(bg, poca[..., None] * np.array([1.0, .82, .62]) * .30)
som = np.maximum(E.blur(som, w * .006) * .75, E.blur(nucleo, 2.5) * .92)
proj = E.blur(proj, w * .01) * .35
fundo = bg * (1 - np.clip(som + proj, 0, .9)[..., None])

# ---- composição + light wrap + contraluz
img = fundo * (1 - gm[..., None]) + pessoa * gm[..., None]
borda_int = np.clip(gm - cv2.erode(gm, np.ones((9, 9), np.uint8)), 0, 1)
bg_borr = np.dstack([E.blur(bg[..., c], w * .02) for c in range(3)])
img = E.tela(img, (borda_int * gm * .18)[..., None] * bg_borr * np.clip((E.luma(bg_borr)[..., None] - .25) * 2, 0, 1))
LX, LY = w * 1.1, h * .15
gx = cv2.Sobel(gm, cv2.CV_32F, 1, 0, ksize=7)
gy = cv2.Sobel(gm, cv2.CV_32F, 0, 1, ksize=7)
dx, dy = LX - xx, LY - yy
lado = np.clip(-(gx * dx + gy * dy) / (np.hypot(dx, dy) + 1e-3), 0, None)
if (lado > 0).any():
    lado = lado / (np.percentile(lado[lado > 0], 96) + 1e-6)
rim = E.blur(np.clip((lado - .25) / .75, 0, 1) * borda_int * gm, 1.5)                        # só o lado da janela, dentro da pessoa
img = E.tela(img, rim[..., None] * FRIO * 1.1)
img = E.tela(img, E.blur(rim, 10)[..., None] * FRIO * .12)

# ---- névoa do chão na frente dos pés (mesma névoa do cenário)
FOG = E.FOG
f = Image.open(FOG + '115.jpg').convert('L')
fh = int(h * .22)
f = np.asarray(f.resize((int(w * 1.4), fh), Image.LANCZOS)).astype(np.float32) / 255
f = f[:, (f.shape[1] - w) // 2:(f.shape[1] - w) // 2 + w]
cam = np.zeros((h, w), np.float32)
y0 = min(h, pe_y + int(h * .04)) - fh
cam[max(0, y0):y0 + fh] = np.clip((f[max(0, -y0):] - .06) / .8, 0, 1)[:min(fh, h - max(0, y0))]
luz_x = np.clip(xx / w, 0, 1) ** 1.5
cor_n = FRIO * (.12 + .45 * luz_x)[..., None]
k = (E.blur(cam, 6) * .32)[..., None]
img = img * (1 - k * .5) + cor_n * k * .5
img = E.tela(img, k * cor_n * .6)

# ---- acabamento igual em tudo
L = E.luma(img)[..., None]
img = img + (img - img * img) * (img - .5) * .6
v = np.hypot((xx - w * .5) / (w * .72), (yy - h * .5) / (h * .62))
img = img * (1 - .35 * np.clip(v - .5, 0, 1) ** 1.2)[..., None]
img = img + (img - np.dstack([E.blur(img[..., c], 1.1) for c in range(3)])) * .35
g = np.random.default_rng(7).standard_normal((h, w)).astype(np.float32)
img = img + E.blur(g, .7)[..., None] * .02 * (1 - np.abs(L - .5))
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(o.saida, quality=95)
print(o.saida)
