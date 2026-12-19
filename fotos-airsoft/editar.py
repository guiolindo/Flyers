"""Edição "pôster tático" das fotos de airsoft do Guilherme (ele é o de vermelho). Arena Hard Point Airsoft.
Regras (aprendidas nas edições de 04/12): a edição precisa fazer sentido na cena — uma luz só, coerente com o lugar;
nada de camada solta. Aqui:
  * LUZ: a porta/escada à direita é a fonte fria; ela vira contraluz (rim) frio na borda direita das pessoas e uma
    claridade suave no fundo atrás delas. A luz da frente (rosto) continua a que já existe, só mais quente.
  * FUNDO: camuflagem e balões escurecidos, frios e menos saturados (as marcas continuam lá, é o lugar) e um desfoque
    leve de lente (só o fundo).
  * FUMAÇA: névoa baixa de arena (pack Fog), mais densa no chão, passando atrás e um pouco na frente das pernas.
  * PESSOA: pele protegida, clareza no equipamento e no tecido, vermelho rico sem estourar.
  * Acabamento: curva em S, split-tone (sombras frias / luz quente), vinheta, grão.
uso: python3 fotos-airsoft/editar.py foto.jpg [...] --saida pasta [--rim direita|esquerda]
"""
import argparse
import os
import sys
import numpy as np
import cv2
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
FOG = os.path.join(RAIZ, 'assets/packs/Fumaça, névoa e poeira/Resource Boy - Fog Textures/')
sys.path.insert(0, os.path.join(RAIZ, 'camp/fotos'))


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


_SESSAO = None
_SESSAO_P = None


def mascara(im):
    import gc
    from rembg import remove, new_session
    sess = new_session('birefnet-general-lite')                 # pega a pessoa E a arma na mão
    m = np.asarray(remove(im, session=sess, only_mask=True)).astype(np.float32) / 255
    del sess
    gc.collect()                                                # um modelo por vez (memória)
    # o modelo geral às vezes leva junto pedaço do cenário (pano de camuflagem). Cruza com a máscara de PESSOAS:
    # fora delas só fica o que parece arma (escuro ou com cor); o que é claro e cinza (pano/parede) sai.
    sess = new_session('birefnet-portrait')
    mp = np.asarray(remove(im, session=sess, only_mask=True)).astype(np.float32) / 255
    del sess
    gc.collect()
    a = np.asarray(im).astype(np.float32) / 255
    perto = cv2.dilate((mp > .5).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    resto = ((m > .5) & ~perto).astype(np.uint8)
    n, lab = cv2.connectedComponents(resto)
    hsv = cv2.cvtColor((a * 255).astype(np.uint8), cv2.COLOR_RGB2HSV_FULL).astype(np.float32) / 255
    cinza_claro = (hsv[..., 1] < .16) & (luma(a) > .28)
    for k in range(1, n):
        bl = lab == k
        if bl.sum() > 400 and cinza_claro[bl].mean() > .30:          # pano/parede: some inteiro
            m[cv2.dilate(bl.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0] = 0
    return m


def guiada(m, a, r=8):
    try:
        return np.clip(cv2.ximgproc.guidedFilter(a.astype(np.float32), m.astype(np.float32), r, 1e-4), 0, 1)
    except AttributeError:
        return blur(m, 1.5)


def pele(a):
    ycc = cv2.cvtColor((np.clip(a, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2YCrCb).astype(np.float32)
    d = np.hypot((ycc[..., 1] - 150) / 18, (ycc[..., 2] - 110) / 16)
    return blur(np.clip(1.5 - d, 0, 1) * np.clip((ycc[..., 0] - 30) / 20, 0, 1), 6)


def so_fundo_blur(a, gm, s):
    f = 1 - gm
    num = np.dstack([blur(a[..., c] * f, s) for c in range(3)])
    den = blur(f, s)[..., None]
    return np.where(den > 1e-3, num / np.maximum(den, 1e-3), a)


def editar(caminho, rim='direita'):
    im = Image.open(caminho).convert('RGB')
    a = np.asarray(im).astype(np.float32) / 255
    h, w = a.shape[:2]
    m = mascara(im)
    gm = guiada(m, a)
    gq = blur(cv2.erode((m > .5).astype(np.float32), np.ones((5, 5), np.uint8)), 2)   # fundo escurece até a borda
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    LX = w * (1.08 if rim == 'direita' else -.08)
    LY = h * .32
    FRIO = np.array([.70, .86, 1.0])
    QUENTE = np.array([1.0, .86, .70])
    sk = pele(a) * gm

    # 1) fundo: desfoque leve de lente, menos cor, frio e bem mais escuro (em luz linear)
    a = a * gm[..., None] + so_fundo_blur(a, gm, w * .0035) * (1 - gm[..., None])
    L = luma(a)[..., None]
    fundo = L + (a - L) * .35
    fundo = fundo * np.array([.90, .98, 1.08])
    k = (1 - gq)[..., None]
    a = a * (1 - k) + fundo * k
    luz_fundo = np.exp(-(np.hypot((xx - LX) / w, (yy - LY) / h) / .55) ** 2)          # a porta clareia o fundo atrás
    a = srgb(lin(a) * (1 - (1 - gq) * (.62 - .30 * luz_fundo))[..., None])

    # 2) pessoa: clareza no tecido/equipamento (pele protegida), vermelho rico, pele um pouco mais quente
    det = a - np.dstack([blur(a[..., c], w * .008) for c in range(3)])
    a = a + det * (.55 * gm * (1 - .85 * sk))[..., None]
    hsv = cv2.cvtColor((np.clip(a, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    H_, S_, V_ = hsv[..., 0] / 255 * 360, hsv[..., 1] / 255, hsv[..., 2] / 255
    verm = np.clip(1 - np.minimum(np.abs(H_ - 0), np.abs(H_ - 360)) / 18, 0, 1) * np.clip((S_ - .35) / .2, 0, 1) * gm * (1 - sk)
    S_ = S_ * (1 - .06 * verm)
    V_ = V_ * (1 - .20 * verm)
    H_ = np.where(verm > 0, (H_ + 4 * verm) % 360, H_)                                # tira o rosado (puxa p/ vermelho puro)                                                         # vermelho mais fundo, menos neon
    hsv = np.stack([H_ / 360 * 255, np.clip(S_, 0, 1) * 255, np.clip(V_, 0, 1) * 255], -1).astype(np.uint8)
    a = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB_FULL).astype(np.float32) / 255
    a = a * (1 - .25 * sk[..., None]) + np.clip(a * QUENTE ** .25, 0, 1) * .25 * sk[..., None]

    # 3) fumaça de arena: baixa, densa no chão, atrás das pessoas e um pouco na frente das pernas
    fog = Image.open(FOG + '115.jpg').convert('L')
    fh = int(h * .42)
    fog = np.asarray(fog.resize((int(w * 1.3), fh), Image.LANCZOS)).astype(np.float32) / 255
    fog = fog[:, (fog.shape[1] - w) // 2:(fog.shape[1] - w) // 2 + w]
    camada = np.zeros((h, w), np.float32)
    camada[h - fh:] = np.clip((fog - .05) / .8, 0, 1)
    fog2 = Image.open(FOG + '131.jpg').convert('L').transpose(Image.FLIP_LEFT_RIGHT)
    f2h = int(h * .55)
    fog2 = np.asarray(fog2.resize((w, f2h), Image.LANCZOS)).astype(np.float32) / 255
    camada[h - f2h - int(h * .08):h - int(h * .08)] = np.maximum(camada[h - f2h - int(h * .08):h - int(h * .08)], np.clip((fog2 - .08) / .9, 0, 1) * .6)
    pes = np.clip((yy / h - .80) / .12, 0, 1)                                          # no chão: cobre os pés
    atras = camada * (1 - gm) * .85
    frente = camada * gm * pes * .70
    luz_x = np.clip((xx / w - .05) / .95, 0, 1) if rim == 'direita' else np.clip((.95 - xx / w) / .95, 0, 1)
    cor_fumaca = FRIO[None, None, :] * (.10 + .55 * luz_x ** 1.6)[..., None]          # iluminada pela porta, escura do outro lado
    densa = (atras + frente)[..., None]
    a = a * (1 - densa * .45) + np.clip(cor_fumaca * 1.2, 0, 1) * densa * .45          # cobre (não só clareia)
    a = tela(a, densa * cor_fumaca * .6)

    # 4) contraluz frio do lado da porta (borda externa da pessoa)
    gx = cv2.Sobel(gm, cv2.CV_32F, 1, 0, ksize=7)
    gy = cv2.Sobel(gm, cv2.CV_32F, 0, 1, ksize=7)
    dx, dy = LX - xx, LY - yy
    lado = np.clip(-(gx * dx + gy * dy) / (np.hypot(dx, dy) + 1e-3), 0, None)
    if (lado > 0).any():
        lado = lado / (np.percentile(lado[lado > 0], 96) + 1e-6)
    borda = np.clip(gm - cv2.erode(gm, np.ones((17, 17), np.uint8)), 0, 1)
    rim_ = blur(np.clip(lado, 0, 1) * borda, 2.2) * (.30 + .70 * luz_fundo)
    a = tela(a, rim_[..., None] * FRIO * 1.5)
    a = tela(a, blur(rim_, 18)[..., None] * FRIO * .6)                               # o brilho espalha um pouco

    # 5) acabamento de cinema
    L = luma(a)[..., None]
    ws = (1 - L) ** 2 * .45
    wh = L ** 2 * .35
    a = a * (1 - ws) + np.clip(a * np.array([.86, .97, 1.06]), 0, 1) * ws                # sombras frias
    a = a * (1 - wh) + np.clip(a * np.array([1.06, 1.0, .92]), 0, 1) * wh                # luz quente
    corpo_alto = np.clip(1 - (yy / h - .15) / .45, 0, 1) * gm                           # dodge: rosto/peito/arma
    a = srgb(lin(a) * (1 + .22 * corpo_alto)[..., None])
    a = a + (a - a * a) * (a - .5) * 1.05                                                # curva S
    brilho = np.clip((luma(a) - .72) / .28, 0, 1)
    a = tela(a, blur(brilho, w * .012)[..., None] * np.array([1.0, .80, .62]) * .18)  # halação nas altas luzes
    a = a * .97 + .018                                                                    # preto levemente levantado
    v = np.hypot((xx - w * .5) / (w * .7), (yy - h * .48) / (h * .62))
    a = a * (1 - .45 * np.clip(v - .45, 0, 1) ** 1.2)[..., None]
    a = a + (a - np.dstack([blur(a[..., c], 1.2) for c in range(3)])) * .45            # nitidez final
    g = np.random.default_rng(5).standard_normal((h, w)).astype(np.float32)
    a = a + blur(g, .7)[..., None] * .018 * (1 - np.abs(L - .5))
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), m


def feed(img, m):
    """4:5 para o feed, centrado nas pessoas."""
    w, h = img.size
    fh = int(w * 5 / 4)
    ys = np.nonzero(m.max(1) > .5)[0]
    topo = int(ys.min()) if len(ys) else 0
    y0 = int(np.clip(topo - fh * .06, 0, h - fh))                  # a cabeça sempre entra (margem em cima)
    return img.crop((0, y0, w, y0 + fh)).resize((1080, 1350), Image.LANCZOS)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('fotos', nargs='+')
    ap.add_argument('--saida', default=os.path.join(AQUI, 'saida'))
    ap.add_argument('--rim', default='direita')
    o = ap.parse_args()
    os.makedirs(o.saida, exist_ok=True)
    for p in o.fotos:
        b = os.path.splitext(os.path.basename(p))[0]
        img, m = editar(p, o.rim)
        img.save(f'{o.saida}/{b}_editada.jpg', quality=95)
        feed(img, m).save(f'{o.saida}/{b}_feed.jpg', quality=95)
        print(b)
