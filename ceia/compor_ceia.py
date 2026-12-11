"""Santa Ceia da União (sáb 12/12/2026, 19h) — composição em camadas. Direção: docs/direcao-arte/2026-12-12-santa-ceia-uniao.md
uso: python3 ceia/compor_ceia.py [feed|story]   → ceia/saida/
"""
import os
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FMT = sys.argv[1] if len(sys.argv) > 1 else 'feed'
W, H = (2160, 2700) if FMT == 'feed' else (2160, 3840)
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
AC = os.path.join(RAIZ, 'assets/packs/Acervo pessoal')
FD = os.path.expanduser('~/.local/share/fonts/')
OUT = os.path.join(AQUI, 'saida')
os.makedirs(OUT, exist_ok=True)

# paleta: vinho profundo + ouro/creme (vinho e pão)
VINHO_ESC = np.array([18, 4, 8]) / 255
VINHO = np.array([62, 14, 22]) / 255
OURO = (226, 178, 96)
OURO_CLARO = (246, 222, 170)
CREME = (240, 226, 200)

# layout (feed). No story, tudo desce DY e a mesa fica mais alta.
DY = 0 if FMT == 'feed' else 420
MESA_LONGE = 2050 + DY + (0 if FMT == 'feed' else 120)     # borda de trás da mesa (corta o pastor)
MESA_PERTO = 2265 + DY + (0 if FMT == 'feed' else 150)     # borda da frente
CHAO = H


def fonte(nome, tam, var=None):
    f = ImageFont.truetype(FD + nome, tam)
    if var:
        try:
            f.set_variation_by_axes(var)
        except Exception:
            pass
    return f


def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), max(.5, s))


def tela(base, cam, k=1.0):
    return 1 - (1 - base) * (1 - np.clip(cam * k, 0, 1))


def lin(a):
    return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)


def cobrir(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def colar(base, rgba, x, y):
    """alpha-composite de um array RGBA float (h,w,4) em base (H,W,3) na posição x,y (pode sair da borda)."""
    h, w = rgba.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return base
    s = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = s[..., 3:4]
    base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - a) + s[..., :3] * a
    return base


def texto(txt, f, cor=(255, 255, 255), track=0):
    """renderiza texto (com espaçamento entre letras) num RGBA float justo."""
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    larg = sum(d.textlength(c, font=f) for c in txt) + track * (len(txt) - 1)
    asc, desc = f.getmetrics()
    im = Image.new('L', (int(larg + f.size), asc + desc + f.size // 2))
    dr = ImageDraw.Draw(im)
    x = f.size // 4
    for c in txt:
        dr.text((x, f.size // 8), c, font=f, fill=255)
        x += d.textlength(c, font=f) + track
    a = np.asarray(im).astype(np.float32) / 255
    bb = Image.fromarray((a * 255).astype(np.uint8)).getbbox()
    a = a[bb[1]:bb[3], bb[0]:bb[2]]
    rgb = np.ones(a.shape + (3,), np.float32) * np.array(cor, np.float32) / 255
    return np.dstack([rgb, a])


def degrade_ouro(a, topo=OURO_CLARO, base=OURO, brilho=.0):
    """pinta uma camada de texto com ouro escovado (claro em cima, quente embaixo + leve textura)."""
    h, w = a.shape[:2]
    t = np.linspace(0, 1, h)[:, None, None]
    c = np.array(topo, np.float32) / 255 * (1 - t) + np.array(base, np.float32) / 255 * t
    rng = np.random.default_rng(4)
    esc = blur(rng.standard_normal((h, w)).astype(np.float32), 1.2)[..., None] * .025
    faixa = blur(rng.standard_normal((h, max(2, w // 40))).astype(np.float32), 2)
    faixa = cv2.resize(faixa, (w, h))[..., None] * .03                      # metal escovado horizontal
    out = a.copy()
    out[..., :3] = np.clip(c + esc + faixa + brilho, 0, 1)
    return out


def sombra(a, dx, dy, s, k):
    sh = np.zeros_like(a)
    sh[..., 3] = blur(a[..., 3], s) * k
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    sh[..., 3] = cv2.warpAffine(sh[..., 3], M, (a.shape[1], a.shape[0]))
    return sh


def pad(a, p):
    return np.pad(a, ((p, p), (p, p), (0, 0)))


# ---------------------------------------------------------------- 1. FUNDO (parede escura com matéria)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
LUZ = (W * .30, MESA_LONGE - 900)                                    # luz quente de cima-esquerda, fora do quadro
t = (yy / H)[..., None]
img = VINHO * (1 - t) * .9 + VINHO_ESC * t
r = np.hypot((xx - LUZ[0]) / W, (yy - LUZ[1]) / H)
poca = np.exp(-(r / .42) ** 2)[..., None]                            # a parede recebe a luz do refletor
img = img + poca * np.array([.16, .06, .04]) * 1.0
# multidão orando (com todas as igrejas), duotom, bem apagada, só na parte de trás da mesa
import glob
mult = Image.open(glob.glob(os.path.join(AC, 'Pessoas em igrejas/Igreja-orando*'))[0]).convert('L')
mh = int(H * .30)
mult = np.asarray(cobrir(mult, W, mh)).astype(np.float32) / 255
mult = blur(mult, 3)
duo = mult[..., None] * np.array([.95, .55, .35])                     # duotom vinho→ouro
m = np.zeros((H, W), np.float32)
y0 = MESA_LONGE - mh + 60
m[y0:y0 + mh] = np.clip(np.sin(np.linspace(0, np.pi, mh)) * 1.4, 0, 1)[:, None]
m *= np.clip(1 - np.abs(xx / W - .5) * .6, 0, 1)
camada = np.zeros((H, W, 3), np.float32)
camada[y0:y0 + mh] = duo
img = tela(img, camada * m[..., None], .16)
# tecido (matéria) em luz suave
tec = Image.open(os.path.join(AC, 'Background/fundo-fotografico-em-tecido-textura-2-20x1-50-fotografia.jpg')).convert('L')
tec = np.asarray(cobrir(tec, W, H)).astype(np.float32) / 255
tec = (tec - tec.mean()) * 1.0
img = np.clip(img * (1 + tec[..., None] * .55), 0, 1)

# ---------------------------------------------------------------- 2. MESA (madeira em perspectiva + frente)
mad = Image.open(os.path.join(AC, 'Background/brown-wooden-flooring.jpg')).convert('RGB').rotate(90, expand=True)
mad = np.asarray(cobrir(mad, W, 900)).astype(np.float32) / 255
tampo_h = MESA_PERTO - MESA_LONGE
src = np.float32([[0, 0], [W, 0], [W, 900], [0, 900]])
dst = np.float32([[W * .18, 0], [W * .82, 0], [W * 1.25, tampo_h], [-W * .25, tampo_h]])
tampo = cv2.warpPerspective(mad, cv2.getPerspectiveTransform(src, dst), (W, tampo_h), borderMode=cv2.BORDER_REFLECT)
tampo = srgb(lin(tampo) * .55)
tl = np.linspace(.55, 1.0, tampo_h)[:, None, None]                    # o fundo da mesa mais escuro
lx = np.exp(-((np.arange(W) - LUZ[0]) / (W * .55)) ** 2)[None, :, None]
tampo = tampo * tl * (.45 + .75 * lx)
img[MESA_LONGE:MESA_PERTO] = tampo
fr_h = H - MESA_PERTO                                                # frente da mesa (vira o rodapé)
frente = np.asarray(cobrir(Image.fromarray((mad * 255).astype(np.uint8)), W, fr_h)).astype(np.float32) / 255
frente = srgb(lin(frente) * .14) * np.array([1.0, .85, .8])
fv = np.linspace(1.0, .55, fr_h)[:, None, None]
frente = frente * fv * (.6 + .5 * lx)
img[MESA_PERTO:] = frente
# quina da mesa pegando luz
q = np.exp(-((np.arange(H) - MESA_PERTO) / 6.0) ** 2)[:, None, None] * (.35 + .65 * lx) * np.array([.55, .38, .22])
img = tela(img, q, 1.0)
# sombra da frente logo abaixo da quina
sb = np.clip((np.arange(H) - MESA_PERTO) / 60, 0, 1) * np.exp(-np.clip(np.arange(H) - MESA_PERTO, 0, None) / 90)
img = img * (1 - .5 * sb[:, None, None])

# ---------------------------------------------------------------- 3. PASTOR (atrás da mesa, pequeno)
p = Image.open(os.path.join(AQUI, 'pastor_recorte.png')).convert('RGBA')
CORTE = 1000                                                         # abaixo disso a caixa do flyer original comia o corpo
p = p.crop((0, 0, p.width, CORTE + 40))
ESC_P = .48 if FMT == 'feed' else .58
p = p.resize((int(p.width * ESC_P), int(p.height * ESC_P)), Image.LANCZOS)
pa = np.asarray(p).astype(np.float32) / 255
al = pa[..., 3]
al = cv2.erode(al, np.ones((5, 5), np.uint8))                        # tira a franja vinho do fundo antigo
al = blur(al, .7)
rgb = pa[..., :3]
# tratamento: mesma luz da cena (quente de cima-esquerda), sombras puxando para o vinho, contraste
ph, pw = al.shape
gx = np.linspace(1.08, .78, pw)[None, :, None]                       # lado direito mais longe da luz
gy = np.linspace(1.0, .80, ph)[:, None, None] * np.clip(1 - np.exp(-(ph - np.arange(ph)) / 45.0) * .6, 0, 1)[:, None, None]
L = rgb.mean(2, keepdims=True)
rgb = srgb(lin(rgb) * gx * gy * .80)
rgb = rgb * np.array([1.04, .99, .93])                               # luz quente
sh = (1 - L) ** 2
rgb = rgb * (1 - .25 * sh) + np.array([.30, .10, .10]) * .25 * sh    # sombras no vinho da cena
rgb = (rgb - .5) * 1.06 + .5
# light wrap: a parede quente "abraça" a borda
borda = np.clip(blur(al, 6) - cv2.erode(al, np.ones((9, 9), np.uint8)), 0, 1)
rgb = tela(rgb, np.array([.55, .26, .16]) * borda[..., None], .55)
PX = W - pw + int(pw * .06)
PY0 = MESA_LONGE - int(CORTE * ESC_P)
al[MESA_LONGE - PY0:] = 0                                            # nada passa da borda de trás da mesa
sombra_mesa = np.clip(1 - (MESA_LONGE - PY0 - np.arange(ph)) / 40.0, 0, 1) ** 1.5
rgb = rgb * (1 - .55 * sombra_mesa)[:, None, None]
rgb = np.clip(rgb + (rgb - blur(rgb, 2.2)) * .9, 0, 1)                # devolve um pouco de nitidez                                          # sai um pouco pela borda direita
PY = MESA_LONGE - int(CORTE * ESC_P)
img = colar(img, np.dstack([np.clip(rgb, 0, 1), al]), PX, PY)
# sombra/oclusão onde ele encontra a mesa (a borda de trás da mesa passa na frente dele)
img[MESA_LONGE:MESA_LONGE + 8] *= .7

# ---------------------------------------------------------------- 3b. FUMAÇA baixa sobre a mesa, cobrindo o corpo do pastor
# (pedido do Guilherme: o corpo dele não pode terminar num corte seco). Fumaça densa embaixo, fios em cima,
# iluminada pela mesma luz quente da cena (mais clara do lado esquerdo, de onde vem a luz).
FOG = os.path.join(RAIZ, 'assets/packs/Fumaça, névoa e poeira/Resource Boy - Fog Textures/')


def fumaca(arq, x0, x1, y_base, alt, opac, espelha=False):
    global img
    f = Image.open(FOG + arq).convert('L')
    if espelha:
        f = f.transpose(Image.FLIP_LEFT_RIGHT)
    larg = x1 - x0
    f = np.asarray(f.resize((larg, alt), Image.LANCZOS)).astype(np.float32) / 255
    f = np.clip((f - .06) / .8, 0, 1)
    # bordas laterais somem
    lat = np.clip(np.minimum(np.arange(larg), larg - 1 - np.arange(larg)) / (larg * .18), 0, 1)
    f = f * lat[None, :] ** 1.5
    base_fade = np.clip((alt - 1 - np.arange(alt)) / (alt * .22), 0, 1) ** 1.2      # some embaixo, sem linha reta
    f = f * base_fade[:, None]
    camada = np.zeros((H, W), np.float32)
    y0 = y_base - alt
    ya, yb_ = max(0, y0), min(H, y_base)
    xa, xb = max(0, x0), min(W, x1)
    camada[ya:yb_, xa:xb] = f[ya - y0:yb_ - y0, xa - x0:xb - x0]
    luz_x = np.clip(1.15 - (xx - LUZ[0]) / W * .7, .55, 1.15)
    cor = np.array([.56, .45, .40]) * luz_x[..., None]                   # fumaça quente acinzentada, ganha luz à esquerda
    k = np.clip(camada * opac, 0, .92)[..., None]
    img = img * (1 - k) + cor * k                                        # cobre de verdade (não só clareia)
    img = tela(img, camada[..., None] * cor * .12)                       # e brilha um pouco onde é densa


pt_x0 = PX - int(pw * .05)
alt_vis = int(CORTE * ESC_P)                                             # altura visível do pastor acima da mesa
fumaca('115.jpg', pt_x0 - 260, W + 220, MESA_LONGE + 110, int(alt_vis * 1.0), 1.0)
fumaca('131.jpg', pt_x0 - 500, W + 120, MESA_LONGE + 40, int(alt_vis * .75), .45, espelha=True)
fumaca('104.jpg', int(W * .05), int(W * .62), MESA_LONGE + 40, int(alt_vis * .35), .35)   # um véu fino na mesa toda

# ---------------------------------------------------------------- 4. CÁLICE E PÃO (sobre a mesa)
c = Image.open(os.path.join(AQUI, 'calice_pao.png')).convert('RGBA')
CH = 540 if FMT == 'feed' else 720
c = c.resize((int(c.width * CH / c.height), CH), Image.LANCZOS)
ca = np.asarray(c).astype(np.float32) / 255
ch, cw = ca.shape[:2]
CX, CY = int(W * .30) - cw // 2, MESA_LONGE + int(tampo_h * .62) - ch
# sombra de contato + sombra projetada para a direita (luz da esquerda)
som = np.zeros((H, W), np.float32)
base_al = ca[..., 3].copy()
base_al[:int(ch * .80)] = 0
proj = cv2.warpAffine(blur(base_al, 10), np.float32([[1, .0, 40], [0, .35, ch * .66]]), (cw + 200, ch))
som_y = CY
s_slice = som[som_y:som_y + ch, CX:CX + cw + 200]
s_slice[:] = np.maximum(s_slice, proj[:s_slice.shape[0], :s_slice.shape[1]])
cont = np.zeros((H, W), np.float32)
cv2.ellipse(cont, (CX + int(cw * .55), CY + ch - 8), (int(cw * .48), 26), 0, 0, 360, 1, -1)
som = np.maximum(blur(som, 14) * .75, blur(cont, 10) * .7)
img = img * (1 - som[..., None])
crgb = ca[..., :3]
gxc = np.linspace(1.12, .70, cw)[None, :, None]                      # luz da esquerda
crgb = srgb(lin(crgb) * gxc * 1.05) * np.array([1.03, .97, .90])
cb = np.clip(blur(ca[..., 3], 5) - cv2.erode(ca[..., 3], np.ones((7, 7), np.uint8)), 0, 1)
crgb = tela(crgb, np.array([.50, .24, .14]) * cb[..., None], .45)
img = colar(img, np.dstack([np.clip(crgb, 0, 1), ca[..., 3]]), CX, CY)

# ---------------------------------------------------------------- 5. LETTERING: SANTA CEIA + "da União"
X0 = 150
f_santa = fonte('CormorantGaramond[wght].ttf', 470, [600])
f_ceia = fonte('CormorantGaramond[wght].ttf', 760, [600])
santa = texto('SANTA', f_santa, track=40)
ceia = texto('CEIA', f_ceia, track=30)
alvo = W - 2 * X0 + 20
# CEIA ocupa a largura; SANTA alinha à esquerda e fica menor (hierarquia dentro do título)
s = alvo / ceia.shape[1]
ceia = cv2.resize(ceia, (int(ceia.shape[1] * s), int(ceia.shape[0] * s)), interpolation=cv2.INTER_AREA)
s2 = (alvo * .60) / santa.shape[1]
santa = cv2.resize(santa, (int(santa.shape[1] * s2), int(santa.shape[0] * s2)), interpolation=cv2.INTER_AREA)
YS = 290 + DY
YC = YS + santa.shape[0] + 40
santa = degrade_ouro(santa)
ceia = degrade_ouro(ceia)
for cam, (x, y) in ((santa, (X0, YS)), (ceia, (X0 - 6, YC))):
    img = colar(img, sombra(pad(cam, 40), 0, 18, 14, .55), x - 40, y - 40)
    img = colar(img, cam, x, y)
# "da União": script dourado cruzando o CEIA em diagonal, passando POR TRÁS do "I" (entrelaçado = união)
f_sc = fonte('Renatta Signature.ttf', 400)
uni = texto('da União', f_sc)
su = (W * .54) / uni.shape[1]
uni = cv2.resize(uni, (int(uni.shape[1] * su), int(uni.shape[0] * su)), interpolation=cv2.INTER_CUBIC)
uni = degrade_ouro(uni, topo=(255, 236, 190), base=(222, 160, 70), brilho=.02)
uni = pad(uni, 60)
ang = 7
M = cv2.getRotationMatrix2D((uni.shape[1] / 2, uni.shape[0] / 2), ang, 1)
uni = cv2.warpAffine(uni, M, (uni.shape[1], uni.shape[0]), flags=cv2.INTER_CUBIC)
ub = Image.fromarray((uni[..., 3] * 255).astype(np.uint8)).getbbox()
UX = W - X0 + 40 - ub[2]
UY = YC + int(ceia.shape[0] * .80) - (ub[1] + ub[3]) // 2
U_FUNDO = UY + ub[3]
# a camada do "I" por cima, só onde o script passa (cria o entrelaçado), com fresta escura entre os dois
cand = ceia[..., 3]
colunas = np.nonzero(cand.max(0) > .5)[0]
# acha as 4 letras pelas colunas vazias
grupos, ini = [], colunas[0]
for a_, b_ in zip(colunas[:-1], colunas[1:]):
    if b_ - a_ > 8:
        grupos.append((ini, a_)); ini = b_
grupos.append((ini, colunas[-1]))
img = colar(img, sombra(uni, 8, 20, 10, .65), UX, UY)
img = colar(img, uni, UX, UY)
if len(grupos) >= 3:
    i0, i1 = grupos[2]                                               # o "I"
    letra = np.zeros_like(ceia)
    letra[:, i0:i1 + 1] = ceia[:, i0:i1 + 1]
    # só a parte do I que cruza o script
    full_uni = np.zeros((H, W), np.float32)
    hh, ww = uni.shape[:2]
    y0_, x0_ = max(0, UY), max(0, UX)
    full_uni[y0_:UY + hh, x0_:UX + ww] = uni[y0_ - UY:min(hh, H - UY), x0_ - UX:min(ww, W - UX), 3][:H - y0_, :W - x0_]
    reg = full_uni[YC:YC + ceia.shape[0], X0 - 6:X0 - 6 + ceia.shape[1]]
    # faixa horizontal onde o script cruza o I: ali o I inteiro (opaco) fica por cima
    linhas = np.nonzero(reg[:, i0:i1 + 1].max(1) > .2)[0]
    faixa_i = np.zeros(letra.shape[:2], np.float32)
    if len(linhas):
        faixa_i[max(0, linhas[0] - 20):linhas[-1] + 20] = 1
    letra[..., 3] *= faixa_i
    # fresta: anel fino escuro em volta do I, só onde o script encosta (separa os dois)
    anel = np.clip(cv2.dilate(letra[..., 3], np.ones((11, 11), np.uint8)) - letra[..., 3], 0, 1)
    anel *= cv2.dilate((reg > .2).astype(np.float32), np.ones((9, 9), np.uint8))[:anel.shape[0], :anel.shape[1]]
    fresta = letra.copy()
    fresta[..., :3] = np.array([.10, .02, .03])
    fresta[..., 3] = blur(anel, 1.2) * .85
    img = colar(img, fresta, X0 - 6, YC)
    img = colar(img, letra, X0 - 6, YC)

# ---------------------------------------------------------------- 6. INFORMAÇÕES
f_sm = fonte('Montserrat[wght].ttf', 44, [600])
f_vs = fonte('CormorantGaramond-Italic[wght].ttf', 66, [500])
f_dt = fonte('CormorantGaramond[wght].ttf', 330, [600])
f_dd = fonte('Oswald[wght].ttf', 96, [500])
# topo: logo IPDA + "ÚLTIMA CEIA DO ANO"
logo = Image.open(os.path.join(RAIZ, 'assets/logo-ipda-oficial.png')).convert('RGBA')
lh = 170
logo = logo.resize((int(logo.width * lh / logo.height), lh), Image.LANCZOS)
img = colar(img, np.asarray(logo).astype(np.float32) / 255, X0, 95 + DY)
ul = texto('ÚLTIMA CEIA DO ANO', f_sm, OURO, track=12)
img = colar(img, ul, W - X0 - ul.shape[1], 95 + DY + (lh - ul.shape[0]) // 2)
ln = np.zeros((4, 260, 4), np.float32); ln[..., :3] = np.array(OURO) / 255; ln[..., 3] = .8
img = colar(img, ln, W - X0 - ul.shape[1] - 300, 95 + DY + lh // 2)
# sob o título (à esquerda; o script ocupa a direita): com todas as igrejas
YI = YC + ceia.shape[0] + 80
ct = texto('COM TODAS AS IGREJAS', f_sm, CREME, track=14)
img = colar(img, ct, X0 + 4, YI)
# data: 12.12 | SÁBADO / 19 HORAS
YD = YI + ct.shape[0] + 70
dt = degrade_ouro(texto('12.12', f_dt, track=6))
sab = texto('SÁBADO', f_dd, CREME, track=10)
hr = texto('19 HORAS', f_dd, OURO, track=10)
alt = sab.shape[0] + hr.shape[0] + 34                       # as duas linhas têm a altura do 12.12
sd = alt / dt.shape[0]
dt = cv2.resize(dt, (int(dt.shape[1] * sd), alt), interpolation=cv2.INTER_AREA)
img = colar(img, sombra(pad(dt, 30), 0, 12, 10, .5), X0 - 30, YD - 30)
img = colar(img, dt, X0, YD)
xr = X0 + dt.shape[1] + 55
lv = np.zeros((alt, 5, 4), np.float32); lv[..., :3] = np.array(OURO) / 255; lv[..., 3] = .9
img = colar(img, lv, xr, YD)
img = colar(img, sab, xr + 50, YD)
img = colar(img, hr, xr + 50, YD + alt - hr.shape[0])
print('fim da data', YD + alt, 'topo do cálice', CY, 'fim do script', U_FUNDO)

# preletor + rodapé, gravados na frente da mesa
f_pl = fonte('Montserrat[wght].ttf', 40, [600])
f_nm = fonte('CormorantGaramond[wght].ttf', 104, [600])
f_rd = fonte('Montserrat[wght].ttf', 38, [500])
lab = texto('PRELETOR', f_pl, OURO, track=12)
nm = texto('Pr. José Marcos', f_nm, CREME)
YF = MESA_PERTO + 70
img = colar(img, lab, X0, YF)
img = colar(img, nm, X0, YF + lab.shape[0] + 18)
vs = texto('“Fazei isto em memória de mim.”', f_vs, CREME)
vr = texto('LUCAS 22:19', f_pl, OURO, track=12)
img = colar(img, vs, W - X0 - vs.shape[1], YF + lab.shape[0] + 30)
img = colar(img, vr, W - X0 - vr.shape[1], YF)
rd1 = texto('IGREJA PENTECOSTAL DEUS É AMOR · SETORIAL NOVA CONTAGEM', f_rd, CREME, track=4)
rd2 = texto('R. VL-6, 1000 · NOVA CONTAGEM, CONTAGEM - MG', f_rd, OURO, track=6)
rd1[..., 3] *= .8
yb = H - (80 if FMT == 'feed' else 470) - rd2.shape[0]
img = colar(img, rd2, X0, yb)
img = colar(img, rd1, X0, yb - rd1.shape[0] - 26)
fio = np.zeros((3, W - 2 * X0, 4), np.float32); fio[..., :3] = np.array(OURO) / 255; fio[..., 3] = .45
img = colar(img, fio, X0, yb - rd1.shape[0] - 70)

# ---------------------------------------------------------------- 7. ACABAMENTO: vinheta, grão, poeira
v = np.hypot((xx - W / 2) / (W * .75), (yy - H * .48) / (H * .7))
img = img * (1 - .35 * np.clip(v - .55, 0, 1) ** 1.3)[..., None]
g = np.random.default_rng(11).standard_normal((H, W)).astype(np.float32)
g = blur(g, .7) * .028
img = np.clip(img + g[..., None] * (1 - np.abs(img.mean(2, keepdims=True) - .45)), 0, 1)
out = Image.fromarray((img * 255).astype(np.uint8))
nome = f'{OUT}/santa-ceia-uniao-{FMT}'
out.save(nome + '-2x.png')
pq = out.resize((W // 2, H // 2), Image.LANCZOS)
pq.save(nome + '.png')
print(nome + '.png', pq.size)
