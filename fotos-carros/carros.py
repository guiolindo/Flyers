"""Retoque automotivo noturno sobre a foto REAL (BMW e Corolla) — nada colado (lição das fotos de airsoft).
O que um retocador de carro faria nesta foto:
  * asfalto molhado: o capô do Corolla tem gotas de chuva → choveu. Reflexo de cada carro espelhado na própria linha dos
    pneus (coluna por coluna), desfocado na vertical, com leve ondulação, sumindo para a frente. Sutil.
  * arredores: picape vermelha e carro cortado à esquerda sem cor e no escuro (tiram a atenção); céu/prédios frios e
    escuros, mas as luzes (janelas, postes, a estrela do poste) continuam acesas.
  * asfalto da frente mais escuro (o olho vai para os carros).
  * carros: clareza na lataria, brilhos especulares realçados, grade e faróis definidos; cor natural.
  * acabamento: split-tone frio/quente, curva S, vinheta, grão fino.
uso: python3 fotos-carros/carros.py foto.jpg mascara.npy saida.jpg
"""
import sys
import numpy as np
import cv2
from PIL import Image


def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), max(.5, s))


def lin(a):
    return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)


def luma(a):
    return a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722


def tela(a, c):
    return 1 - (1 - a) * (1 - np.clip(c, 0, 1))


foto, masc, saida = sys.argv[1:4]
u8 = np.asarray(Image.open(foto).convert('RGB'))
u8 = cv2.fastNlMeansDenoisingColored(u8, None, 3, 5, 7, 21)            # ruído de foto noturna, leve

# placas removidas ANTES de tudo (assim o reflexo no chão também sai sem placa). Preenchimento continua o
# para-choque linha por linha (vincos e frisos horizontais seguem), com o grão do entorno e borda suavizada.
PLACAS = [(940, 1220, 1380, 1386), (2770, 1158, 3150, 1306)] if (len(sys.argv) > 5 and sys.argv[5] == 'sem_placa') else []


def tirar_placa(img, x0, y0, x1, y1, faixa=10):
    """preenche a placa continuando o para-choque linha a linha e emenda por gradiente (Poisson / seamlessClone),
    que ajusta o tom nas 4 bordas sem costura; depois devolve o grão do entorno."""
    f = img.astype(np.float32)
    esq = f[y0:y1, x0 - faixa:x0].mean(1)
    dir_ = f[y0:y1, x1:x1 + faixa].mean(1)
    t = np.linspace(0, 1, x1 - x0)[None, :, None]
    fill = esq[:, None, :] * (1 - t) + dir_[:, None, :] * t
    src = f.copy()
    src[y0:y1, x0:x1] = cv2.GaussianBlur(fill, (0, 0), 1.0)
    mk = np.zeros(img.shape[:2], np.uint8)
    mk[y0 - 6:y1 + 6, x0 - 6:x1 + 6] = 255
    centro = ((x0 + x1) // 2, (y0 + y1) // 2)
    out = cv2.seamlessClone(np.clip(src, 0, 255).astype(np.uint8), img, mk, centro, cv2.NORMAL_CLONE).astype(np.float32)
    ref = f[y0:y1, x0 - 40:x0]
    sd = (ref - cv2.GaussianBlur(ref, (0, 0), 2)).std(axis=(0, 1))
    g = cv2.GaussianBlur(np.random.default_rng(x0).standard_normal((y1 - y0, x1 - x0, 3)).astype(np.float32), (0, 0), .7)
    out[y0:y1, x0:x1] += g * sd * .6
    return np.clip(out, 0, 255).astype(np.uint8)


for x0, y0, x1, y1 in PLACAS:
    u8 = tirar_placa(u8, x0, y0, x1, y1)
a = u8.astype(np.float32) / 255
h, w = a.shape[:2]
m = np.load(masc).astype(np.float32)
m = cv2.resize(m, (w, h)) if m.shape != (h, w) else m
try:
    gm = np.clip(cv2.ximgproc.guidedFilter(a, m, 6, 1e-4), 0, 1)
except AttributeError:
    gm = blur(m, 1.5)
carro = (m > .5)
gq = blur(cv2.erode(carro.astype(np.float32), np.ones((7, 7), np.uint8)), 2.5)   # o escurecimento entra 3 px: sem contorno claro
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
env = 1 - gm

# linha de contato (pneus) por coluna: a última linha do carro em cada coluna, suavizada
cb = np.full(w, -1, np.int32)
cols = carro.any(0)
cb[cols] = h - 1 - np.argmax(carro[::-1, cols], axis=0)
xs = np.nonzero(cols)[0]
# linha do chão de cada carro = RETA pelos dois pneus da frente (o fundo do para-choque sobe e desce e entortava o
# reflexo). Carros separados pelas colunas onde a máscara "afina" entre eles.
contato = np.interp(np.arange(w), xs, cb[cols].astype(np.float32)).astype(np.float32)
CARROS = [(.045, .462), (.455, .870)]                                   # BMW, Corolla (fração da largura)
linhas = []
for f0, f1 in CARROS:
    x0, x1 = int(f0 * w), int(f1 * w)
    seg = cb[x0:x1].astype(np.float32)
    n = x1 - x0
    e = np.argmax(np.where(np.arange(n) < n * .35, seg, -1)) + x0          # pneu esquerdo (ponto mais baixo)
    d = np.argmax(np.where(np.arange(n) > n * .65, seg, -1)) + x0          # pneu direito
    ye, yd = float(cb[e]), float(cb[d])
    linhas.append((x0, x1, e, ye, d, yd))
    print('carro', f0, 'pneus', (e, ye), (d, yd))
reta = np.zeros(w, np.float32)
peso = np.zeros(w, np.float32)
for x0, x1, e, ye, d, yd in linhas:
    xsr = np.arange(w)
    r = ye + (yd - ye) * (xsr - e) / max(1, d - e)
    pw = np.clip(np.minimum(xsr - x0, x1 - xsr) / (w * .02), 0, 1)      # junção suave entre os carros
    reta += r * pw
    peso += pw
contato = np.where(peso > 1e-3, reta / np.maximum(peso, 1e-3), contato).astype(np.float32)
contato = cv2.blur(contato[None], (41, 1))[0]
chao_y = float(np.median(cb[cols]))

# 1) arredores: picape vermelha e carro cortado sem cor; céu/prédios mais escuros e frios, luzes preservadas
hsv = cv2.cvtColor(u8, cv2.COLOR_RGB2HSV_FULL).astype(np.float32) / 255
vermelho = np.clip(1 - np.minimum(hsv[..., 0], 1 - hsv[..., 0]) / .06, 0, 1) * np.clip((hsv[..., 1] - .30) / .2, 0, 1)
L = luma(a)[..., None]
dess = np.clip(.55 + .40 * vermelho[..., None], 0, .95) * env[..., None]
a = a * (1 - dess) + L * dess
luzes = np.clip((luma(a) - .72) / .2, 0, 1)                                # janelas, postes: continuam acesas
escurece = (.45 + .55 * luzes) * (1 - gq) + gq
a = srgb(lin(a) * escurece[..., None])
a = a * (1 - env[..., None] * .5) + np.clip(a * np.array([.92, .98, 1.06]), 0, 1) * env[..., None] * .5
borda_esq = np.clip(1 - xx / (w * .07), 0, 1)                              # carro cortado na esquerda
borda_dir = np.clip((xx / w - .86) / .10, 0, 1) * np.clip(1 - (yy / h - .90) / .1, 0, 1)   # picape
queima = np.clip(blur(np.maximum(borda_esq, borda_dir * (1 - gm)), w * .01), 0, 1) * env
a = a * (1 - .65 * queima[..., None])

# 2) asfalto: frente mais escura (gradiente a partir da linha dos pneus)
chao = np.clip((yy - chao_y) / (h - chao_y), 0, 1) * env
a = srgb(lin(a) * (1 - .55 * chao ** .8)[..., None])

# 3) reflexo no asfalto — duas versões de teste que o Guilherme gostou (escolher por argumento):
#    espelho: reflexo dos carros definido (até a placa aparece), escurecido, sumindo para a frente;
#    faixas:  reflexo esticado na vertical (riscos de luz), sem forma definida.
MODO = sys.argv[4] if len(sys.argv) > 4 else 'espelho'
chao2 = np.clip((yy - contato[None, :] + h * .005) / (h * .02), 0, 1) * env
liso = cv2.bilateralFilter((np.clip(a, 0, 1) * 255).astype(np.uint8), 15, 60, 15).astype(np.float32) / 255
a = a * (1 - chao2[..., None] * .8) + liso * chao2[..., None] * .8
ys_src = 2 * contato[None, :] - yy
dist = (yy - contato[None, :])
rng = np.random.default_rng(4)
ruido = cv2.resize(blur(rng.standard_normal((h // 8, w // 8)).astype(np.float32), 2), (w, h)) * w * .0025
map_x = (xx + ruido).astype(np.float32)
map_y = np.clip(ys_src + ruido * .5, 0, h - 1).astype(np.float32)
fonte = a.copy()
refl = cv2.remap(fonte, map_x, map_y, cv2.INTER_LINEAR)
mrefl = cv2.remap(gm, map_x, map_y, cv2.INTER_LINEAR)
if MODO == 'espelho':
    refl = cv2.blur(refl, (3, 31))
    mrefl = cv2.blur(mrefl, (3, 31))
    queda = np.clip(1 - dist / (h * .48), 0, 1) ** 1.3 * (dist > 0)
    alfa = (mrefl * queda * .58 * env)[..., None]
    a = a * (1 - alfa) + srgb(lin(refl) * .75) * alfa
    claros = np.clip((luma(refl) - .55) / .35, 0, 1) * mrefl * queda * env
    a = tela(a, (claros * .45)[..., None] * refl)
else:
    refl = cv2.blur(refl, (5, int(h * .07)))
    mrefl = cv2.blur(mrefl, (5, int(h * .07)))
    queda = np.clip(1 - dist / (h * .48), 0, 1) ** 1.2 * (dist > 0)
    alfa = (mrefl * queda * .42 * env)[..., None]
    a = a * (1 - alfa) + srgb(lin(refl) * .7) * alfa
    claros = np.clip((luma(fonte) - .62) / .3, 0, 1)
    riscos = cv2.blur(cv2.remap(claros, map_x, map_y, cv2.INTER_LINEAR), (9, int(h * .16)))
    cor_r = cv2.blur(cv2.remap(fonte, map_x, map_y, cv2.INTER_LINEAR), (9, int(h * .16)))
    a = tela(a, (riscos * queda * env * 1.6)[..., None] * cor_r)

# céu: preto chapado → azul-marinho profundo, com o brilho da cidade perto do horizonte (luzes ficam como estão)
hsv2 = cv2.cvtColor((np.clip(a, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2HSV_FULL).astype(np.float32) / 255
textura = blur(np.abs(luma(a) - blur(luma(a), 3)), 6)
ceu = (luma(a) < .10) & (textura < .02) & (yy < h * .42)
ceu = blur(ceu.astype(np.float32), w * .006) * env * (1 - np.clip((luma(a) - .1) / .1, 0, 1))
t = np.clip(yy / (h * .40), 0, 1)[..., None]
cor_ceu = np.array([.012, .022, .055]) * (1 - t) + np.array([.055, .060, .085]) * t
a = a * (1 - ceu[..., None] * .85) + cor_ceu * ceu[..., None] * .85
# distrações do fundo: placa "A" e estrutura metálica do canto superior direito
for x0, y0, x1, y1, f in ((.605, .06, .675, .22, .7), (.90, .0, 1.0, .20, .6)):
    q = np.zeros((h, w), np.float32)
    q[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 1
    q = blur(q, w * .012) * env
    a = a * (1 - f * q[..., None])

# 4) carros: clareza, brilhos especulares, cor natural
det = a - np.dstack([blur(a[..., c], w * .005) for c in range(3)])
a = a + det * (.28 * gm)[..., None]
espec = np.clip((luma(a) - .65) / .3, 0, 1) * gm
a = tela(a, (espec * .24)[..., None])
linhas = np.clip(blur(espec, 3) - blur(espec, 18), 0, 1)                    # vincos e contornos da carroceria
a = tela(a, (linhas * .12)[..., None])
L = luma(a)[..., None]
a = a * (1 - gm[..., None] * .3) + (L + (a - L) * 1.12) * gm[..., None] * .3   # um pouco mais de cor na lataria

# 5) acabamento
L = luma(a)[..., None]
ws, wh = (1 - L) ** 2 * .45, L ** 2 * .30
a = a * (1 - ws) + np.clip(a * np.array([.86, .97, 1.08]), 0, 1) * ws
a = a * (1 - wh) + np.clip(a * np.array([1.05, 1.0, .94]), 0, 1) * wh
a = a + (a - a * a) * (a - .5) * .85
a = a * .975 + .012
v = np.hypot((xx - w * .48) / (w * .62), (yy - h * .52) / (h * .62))
a = a * (1 - .45 * np.clip(v - .42, 0, 1) ** 1.2)[..., None]
a = a + (a - np.dstack([blur(a[..., c], 1.2) for c in range(3)])) * .12
g = np.random.default_rng(9).standard_normal((h, w)).astype(np.float32)
a = a + blur(g, .8)[..., None] * .014 * (1 - np.abs(L - .5))
out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
saida = saida.replace('.jpg', f'_{MODO}' + ('_sem_placa' if PLACAS else '') + '.jpg')
out.save(saida, quality=95)
out.resize((1920, 1080), Image.LANCZOS).save(saida.replace('.jpg', '_1920.jpg'), quality=95)
# corte cinema 1,91:1 (paisagem do Instagram): tira parte do chão da frente, carros maiores
ch = int(w / 1.91)
y0 = int(np.clip(chao_y + (h - chao_y) * .55 - ch, 0, h - ch))
out.crop((0, y0, w, y0 + ch)).resize((1080, 566), Image.LANCZOS).save(saida.replace('.jpg', '_insta.jpg'), quality=95)
out.crop((0, y0, w, y0 + ch)).save(saida.replace('.jpg', '_cinema.jpg'), quality=95)
print(saida, 'linha do chão', chao_y)
