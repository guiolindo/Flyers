"""Edição profissional de foto de evento (15 anos), mantendo a foto real e natural.
Ordem (padrão de fotógrafo de evento): balanço de branco → exposição → curva de tons → cor (vibrance com proteção
de pele) → redução de ruído (cor forte, luminância leve) → contraste local leve → nitidez de saída → vinheta sutil.
Os metadados originais (EXIF: câmera, lente, data, exposição) são copiados para o arquivo editado; a miniatura
embutida no EXIF é refeita a partir da foto editada.
uso: python3 fotos-15anos/editar.py entrada.jpg saida.jpg [--wb 0.6] [--expo auto|<EV>] [--vinheta 0.12]
"""
import argparse
import io
import os
import cv2
import numpy as np
import piexif
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('entrada')
ap.add_argument('saida')
ap.add_argument('--wb', type=float, default=.5, help='força da correção de balanço de branco (0..1)')
ap.add_argument('--expo', default='auto')
ap.add_argument('--vinheta', type=float, default=.15)
ap.add_argument('--destaque', type=float, default=1.0, help='destaque das pessoas sobre o fundo (0 desliga)')
ap.add_argument('--cor', type=float, default=1.0, help='intensidade de cor (vibrance/rosa)')
ap.add_argument('--contraste', type=float, default=.16)
ap.add_argument('--qualidade', type=int, default=96)
a = ap.parse_args()

src = Image.open(a.entrada)
exif_bytes = src.info.get('exif')
img = np.asarray(src.convert('RGB')).astype(np.float32) / 255.0
H, W = img.shape[:2]


def lin(x):
    return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, None)
    return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - .055)


L = lin(img)
Y = L @ np.array([.2126, .7152, .0722], np.float32)

# --- máscara de pele (YCrCb), usada para proteger/medir a pele
ycc = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_RGB2YCrCb)
pele = cv2.inRange(ycc, (40, 135, 85), (240, 175, 130)).astype(np.float32) / 255
pele = cv2.GaussianBlur(pele, (0, 0), 6)

# --- 1. balanço de branco: pixels quase neutros de meio-tom (paredes, roupa clara, toalhas)
sat = (L.max(2) - L.min(2)) / (L.max(2) + 1e-4)
neutro = (sat < .35) & (Y > .05) & (Y < .7) & (pele < .3)
if neutro.sum() > 2000:
    m = L[neutro].mean(0)
    ganho = m.mean() / m
    ganho = 1 + a.wb * (ganho - 1)
    ganho /= ganho @ np.array([.2126, .7152, .0722])
    L = L * ganho
L = L * np.array([1.025, 1.0, .965], np.float32)   # leve calor de festa (luz de salão), sem alaranjar

# --- 2. exposição: leva o meio-tom (mediana ponderada para pele/centro) a ~0.18 linear
Y = L @ np.array([.2126, .7152, .0722], np.float32)
yy, xx = np.mgrid[0:H, 0:W]
centro = np.exp(-(((xx - W / 2) / (W * .45)) ** 2 + ((yy - H / 2) / (H * .45)) ** 2))
peso = centro * (.4 + 2 * pele)
if a.expo == 'auto':
    amostra = Y[::4, ::4].ravel()
    ps = peso[::4, ::4].ravel()
    ordem = np.argsort(amostra)
    acum = np.cumsum(ps[ordem]) / ps.sum()
    med = amostra[ordem][np.searchsorted(acum, .5)]
    ev = float(np.clip(np.log2(.20 / max(med, 1e-4)), -1, 1.6))
else:
    ev = float(a.expo)
L = L * 2 ** ev

# --- 3. curva de tons: ombro suave nas altas (não estoura) e sombras com um pouco de profundidade
def curva(x):
    x = np.clip(x, 0, None)
    ombro = x / (1 + x * .35) * 1.35          # rolagem das altas
    return ombro


L = curva(L)
s = srgb(np.clip(L, 0, 1))
# S suave em sRGB (contraste de meio-tom), preto um pouco acima de zero (aparência de foto, não de lavado nem de chapado)
# níveis: ponto preto/branco pelos percentis (sem cortar detalhe), depois S de meio-tom
Ys = s @ np.array([.2126, .7152, .0722], np.float32)
p_lo, p_hi = np.percentile(Ys[::3, ::3], (.4, 99.6))
s = (s - p_lo * .9) / max(p_hi - p_lo * .9, .2) * .975
s = np.clip(s, 0, 1)
s = s + a.contraste * np.sin(np.pi * (s - .5)) / np.pi * 2 * (s * (1 - s)) * 4
s = .01 + np.clip(s, 0, 1) * .99

# --- 4. cor: vibrance (aumenta pouco o que é pouco saturado), protegendo pele
hsv = cv2.cvtColor(np.clip(s, 0, 1).astype(np.float32), cv2.COLOR_RGB2HSV)
S = hsv[..., 1]
Hd = hsv[..., 0]
rosa = np.clip(1 - np.minimum(np.abs(Hd - 330), np.abs(Hd + 30 - 330)) / 40, 0, 1) * (S > .06)   # rosa/magenta do vestido e decoração
vib = a.cor * (.38 * (1 - S) * (1 - .8 * pele) + .08 * (1 - .8 * pele))
hsv[..., 1] = np.clip(S * (1 + vib + a.cor * (.04 * pele + .30 * rosa * (1 - pele))), 0, 1)
# pele: leve aquecimento/uniformização (tira o esverdeado/cinza de luz mista sem alaranjar)
h = hsv[..., 0]
alvo = 22.0
hsv[..., 0] = np.where(pele > .2, h + (alvo - h) * .25 * pele * (np.abs(h - alvo) < 25), h)
s = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)

# --- 5. ruído: cor forte (manchas coloridas de ISO alto), luminância leve preservando textura
ycc = cv2.cvtColor(np.clip(s, 0, 1).astype(np.float32), cv2.COLOR_RGB2YCrCb)
ycc[..., 1] = cv2.bilateralFilter(ycc[..., 1], 9, .04, 6)
ycc[..., 2] = cv2.bilateralFilter(ycc[..., 2], 9, .04, 6)
y = ycc[..., 0]
y_g = cv2.ximgproc.guidedFilter(y, y, 3, 4e-4) if hasattr(cv2, 'ximgproc') else cv2.bilateralFilter(y, 5, .05, 3)
y = y * .45 + y_g * .55

# --- 6. contraste local leve (clarity), menos na pele
base = cv2.GaussianBlur(y, (0, 0), 25)
y = y + (y - base) * .18 * (1 - .75 * pele)

# --- 7. nitidez de saída (raio pequeno), menos na pele
fino = cv2.GaussianBlur(y, (0, 0), 1.1)
y = y + (y - fino) * .55 * (1 - .6 * pele)
ycc[..., 0] = np.clip(y, 0, 1)
s = cv2.cvtColor(ycc, cv2.COLOR_YCrCb2RGB)

# --- 7b. destaque da pessoa: fundo um pouco mais escuro e menos saturado, pessoas um pouco mais claras.
# Máscara de pessoas (segmentação humana) em baixa resolução, com transição bem larga para não parecer recorte.
if a.destaque > 0:
    from rembg import new_session, remove
    peq = Image.fromarray((np.clip(s, 0, 1) * 255).astype(np.uint8)).resize((1024, int(1024 * H / W)))
    m = np.asarray(remove(peq, session=new_session('u2net_human_seg'), only_mask=True)).astype(np.float32) / 255
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    m = cv2.GaussianBlur(m, (0, 0), W * .025)
    m = np.clip(m * 1.3, 0, 1)
    if os.environ.get('MASCARA_DEBUG'): Image.fromarray((m * 255).astype(np.uint8)).resize((600, int(600 * H / W))).save(os.environ['MASCARA_DEBUG'])
    gan = 2 ** (a.destaque * (.12 * m - .22 * (1 - m)))
    s = s * gan[..., None]
    cinza = s @ np.array([.2126, .7152, .0722], np.float32)
    s = s + (cinza[..., None] - s) * (a.destaque * .12 * (1 - m))[..., None]

# --- 8. vinheta sutil (puxa o olho para o centro)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / np.sqrt(2)
s = s * (1 - a.vinheta * np.clip((r - .45) / .55, 0, 1) ** 2)[..., None]

out = Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8))

# --- metadados: EXIF original, só a miniatura embutida refeita
kw = dict(quality=a.qualidade, subsampling=0, optimize=True)
if exif_bytes:
    e = piexif.load(exif_bytes)
    if e.get('thumbnail'):
        t = out.copy()
        t.thumbnail((160, 120))
        b = io.BytesIO()
        t.save(b, 'JPEG', quality=85)
        e['thumbnail'] = b.getvalue()
    if 'Orientation' in str(e.get('0th', {})):
        pass
    for k in (41729,):  # SceneType com tipo errado quebra o dump em alguns arquivos
        e['Exif'].pop(k, None)
    kw['exif'] = piexif.dump(e)
if src.info.get('icc_profile'):
    kw['icc_profile'] = src.info['icc_profile']
out.save(a.saida, 'JPEG', **kw)
print(f'{a.saida}: ev {ev:+.2f}')
