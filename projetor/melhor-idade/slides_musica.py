"""Slides "Cante uma música com a palavra…" — Culto da Melhor Idade (19/12/2026). Mesma identidade do banner do projetor.
Cada slide é uma imagem 1920×1080 inteira (as fontes do PC da igreja podem não ter Cormorant/Renatta; assim fica igual em
qualquer PowerPoint). Leitura de longe é prioridade: palavra enorme, frase clara, contraste alto (público idoso).

uso: python3 projetor/melhor-idade/slides_musica.py [todas|primeira]
"""
import math
import os
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Emu

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
FD = os.path.expanduser('~/.local/share/fonts/')
OUT = os.path.join(AQUI, 'saida', 'slides-musica')
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
PALAVRAS = ['Chuva', 'Reino', 'Graça', 'Paz', 'Glória', 'Aleluia', 'Deus', 'Comunhão', 'Fé', 'Irmãos', 'Coração', 'Jesus']
CREME = np.array([248, 238, 220]) / 255
OURO_A, OURO_B = np.array([255, 230, 172]) / 255, np.array([214, 160, 76]) / 255
LUZ = np.array([1.0, .80, .52])


def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), max(.5, s))


def fonte(nome, tam, eixos=None):
    f = ImageFont.truetype(FD + nome, tam)
    if eixos:
        f.set_variation_by_axes(eixos)
    return f


def texto(txt, f, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    larg = int(sum(d.textlength(c, font=f) for c in txt) + track * max(0, len(txt) - 1) + f.size)
    im = Image.new('L', (larg, int(f.size * 1.7)))
    dr = ImageDraw.Draw(im)
    x = f.size // 4
    for c in txt:
        dr.text((x, f.size // 5), c, font=f, fill=255)
        x += d.textlength(c, font=f) + track
    return np.asarray(im.crop(im.getbbox())).astype(np.float32) / 255


def texto_linha(txt, f, track=0):
    """como texto(), mas corta só nas laterais: a altura é fixa (acentos, cedilha e J não mudam a posição da palavra)."""
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    larg = int(sum(d.textlength(c, font=f) for c in txt) + track * max(0, len(txt) - 1) + f.size)
    im = Image.new('L', (larg, int(f.size * 1.45)))
    dr = ImageDraw.Draw(im)
    x = f.size // 4
    for c in txt:
        dr.text((x, int(f.size * .12)), c, font=f, fill=255)
        x += d.textlength(c, font=f) + track
    bb = im.getbbox()
    return np.asarray(im.crop((bb[0], 0, bb[2], im.height))).astype(np.float32) / 255


def ouro(a):
    t = np.linspace(0, 1, a.shape[0])[:, None, None]
    return np.dstack([OURO_A * (1 - t) + OURO_B * t * np.ones_like(a)[..., None], a])


def cor(a, c):
    return np.dstack([np.ones(a.shape + (3,), np.float32) * c, a])


def over(img, a, x, y, op=1.0):
    h, w = a.shape[:2]
    m = a[..., 3:] * op
    img[y:y + h, x:x + w] = img[y:y + h, x:x + w] * (1 - m) + a[..., :3] * m


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# fundo: escuro quente, uma luz suave vinda do alto (atrás da palavra), poeira dourada discreta, grão
FUNDO = np.zeros((H, W, 3), np.float32) + np.array([.035, .025, .02])
FUNDO += (np.exp(-(np.hypot((xx - W / 2) / W, (yy - H * .58) / H) / .42) ** 2) * .20)[..., None] * LUZ
FUNDO += (np.exp(-(np.hypot((xx - W / 2) / W, (yy + H * .1) / H) / .55) ** 2) * .07)[..., None] * LUZ
rng = np.random.default_rng(12)
po = np.zeros((H, W), np.float32)
for _ in range(90):
    x, y, r = rng.integers(0, W), rng.integers(0, H), rng.choice([1, 1, 2, 2, 3, 5])
    cv2.circle(po, (int(x), int(y)), int(r), float(rng.uniform(.15, .6)), -1, cv2.LINE_AA)
po = blur(po, 1.2) * (.35 + .65 * np.exp(-(np.hypot((xx - W / 2) / W, (yy - H * .55) / H) / .5) ** 2))
FUNDO = 1 - (1 - FUNDO) * (1 - po[..., None] * LUZ * .7)
FUNDO *= np.clip(1.25 - np.hypot((xx / W - .5) * 1.1, yy / H - .5) * 1.2, .3, 1)[..., None]
FUNDO += np.random.default_rng(3).normal(0, .012, (H, W, 1)).astype(np.float32)

# topo: logo da igreja + MELHOR IDADE (centralizados, lá em cima)
logo = np.asarray(Image.open(os.path.join(RAIZ, 'assets/logo-ipda-oficial.png')).convert('RGBA')).astype(np.float32) / 255
LH = 118
LOGO = cv2.resize(logo, (int(logo.shape[1] * LH / logo.shape[0]), LH), interpolation=cv2.INTER_AREA)
TOPO = ouro(texto('MELHOR IDADE', fonte('CormorantGaramond[wght].ttf', 62, [700]), 16))
FRASE = cor(texto('Cante uma música com a palavra', fonte('CormorantGaramond-Italic[wght].ttf', 84, [500])), CREME)
F_PAL = fonte('CormorantGaramond[wght].ttf', 330, [600])


def fio(larg):
    a = np.zeros((40, larg), np.float32)
    cv2.line(a, (0, 20), (larg // 2 - 30, 20), 1, 2, cv2.LINE_AA)
    cv2.line(a, (larg // 2 + 30, 20), (larg, 20), 1, 2, cv2.LINE_AA)
    pts = np.array([[larg // 2, 8], [larg // 2 + 12, 20], [larg // 2, 32], [larg // 2 - 12, 20]], np.int32)
    cv2.fillPoly(a, [pts], 1, cv2.LINE_AA)
    return ouro(a)


def slide(palavra):
    img = FUNDO.copy()
    y = 64
    over(img, LOGO, (W - LOGO.shape[1]) // 2, y)
    y += LH + 26
    over(img, TOPO, (W - TOPO.shape[1]) // 2, y)
    # palavra: enorme, ouro, com sombra; encolhe se for longa (Comunhão, Coração)
    pal = texto_linha(palavra.upper(), F_PAL, 18)                             # mesma linha de base em todos os slides
    base = int(F_PAL.size * .12) + F_PAL.getmetrics()[0]                    # linha de base dentro da camada
    s = 1.0
    if pal.shape[1] > W - 300:                                              # palavra longa encolhe…
        s = (W - 300) / pal.shape[1]
        pal = cv2.resize(pal, (int(pal.shape[1] * s), int(pal.shape[0] * s)), interpolation=cv2.INTER_AREA)
    pal = np.pad(pal, 70)                                                   # margem: sombra e brilho não viram retângulo
    PAL = ouro(pal)
    yf = 430
    over(img, FRASE, (W - FRASE.shape[1]) // 2, yf)
    BASE_Y = 830                                                            # …mas a base fica no mesmo lugar em todos
    yp = BASE_Y - 70 - int(base * s)
    sh = np.zeros_like(PAL)
    sh[..., 3] = blur(PAL[..., 3], 16) * .8
    over(img, sh, (W - PAL.shape[1]) // 2, yp + 14)
    glow = blur(PAL[..., 3], 30)
    gx, gy = (W - PAL.shape[1]) // 2, yp
    img[gy:gy + PAL.shape[0], gx:gx + PAL.shape[1]] = 1 - (1 - img[gy:gy + PAL.shape[0], gx:gx + PAL.shape[1]]) * (1 - glow[..., None] * LUZ * .25)
    over(img, PAL, gx, gy)
    F = fio(700)
    over(img, F, (W - F.shape[1]) // 2, 915)                               # abaixo da cedilha e do J
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


def cabecalho(img):
    y = 64
    over(img, LOGO, (W - LOGO.shape[1]) // 2, y)
    over(img, TOPO, (W - TOPO.shape[1]) // 2, y + LH + 26)


def palavra_ouro(txt, f, track):
    a = np.pad(texto_linha(txt, f, track), 30)
    return ouro(a)


def slide_todas():
    """abertura: as 12 palavras numa grade 3×4 com folga (nenhuma encosta na outra nem no fio)."""
    img = FUNDO.copy()
    cabecalho(img)
    over(img, FRASE, (W - FRASE.shape[1]) // 2, 320)
    f = fonte('CormorantGaramond[wght].ttf', 72, [600])
    cols, larg_col = 3, 600
    x_ini = (W - cols * larg_col) // 2
    camadas = [palavra_ouro(p.upper(), f, 8) for p in PALAVRAS]
    passo = 128
    y0 = 445
    for k, a in enumerate(camadas):
        lin, col = divmod(k, cols)
        assert a.shape[1] < larg_col - 40, PALAVRAS[k]
        x = x_ini + col * larg_col + (larg_col - a.shape[1]) // 2
        y = y0 + lin * passo
        sh = np.zeros_like(a)
        sh[..., 3] = blur(a[..., 3], 8) * .7
        over(img, sh, x, y + 6)
        over(img, a, x, y)
    F = fio(700)
    over(img, F, (W - F.shape[1]) // 2, 990)
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


def slide_vazio():
    """sem palavra: só cabeçalho, frase e fio (para pausas ou para escrever uma palavra nova na hora)."""
    img = FUNDO.copy()
    cabecalho(img)
    over(img, FRASE, (W - FRASE.shape[1]) // 2, 430)
    F = fio(700)
    over(img, F, (W - F.shape[1]) // 2, 915)
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


if __name__ == '__main__':
    lista = PALAVRAS[:1] if (len(sys.argv) > 1 and sys.argv[1] == 'primeira') else PALAVRAS
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)          # 16:9
    itens = [('00-todas', slide_todas, 'Abertura: todas as palavras')] if len(lista) > 1 else []
    itens += [(f'{i:02d}-{p}', (lambda p=p: slide(p)), f'Cante uma música com a palavra: {p}') for i, p in enumerate(lista, 1)]
    if len(lista) > 1:
        itens.append(('13-sem-palavra', slide_vazio, 'Sem palavra'))
    for nome_, fn, nota in itens:
        arq = os.path.join(OUT, nome_ + '.png')
        fn().save(arq)
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.shapes.add_picture(arq, 0, 0, prs.slide_width, prs.slide_height)
        s.notes_slide.notes_text_frame.text = nota
        print(arq)
    nome = 'melhor-idade_cante-uma-musica' + ('_previa' if len(lista) == 1 else '') + '.pptx'
    prs.save(os.path.join(AQUI, 'saida', nome))
    print(nome)
