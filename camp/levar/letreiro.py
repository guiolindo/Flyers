"""Letreiro 3D iluminado do Expansão Camp "pregado" na parede roxa, atrás das pessoas.
- recorte da parede por cor (parede = lilás acinzentado, pouco saturado, meio-tom); pessoas, cabelo, roupas, objetos
  e a mesa ficam na frente.
- letreiro: logo laranja com espessura (extrusão escura para baixo/direita), face levemente emissiva e halo laranja de
  luz por trás batendo na parede (letreiro com backlight).
"""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

W, H = 1080, 1920
LOGO = 'assets/camp/02_logos/expansao_camp_nova_contagem_laranja.png'
LARG, TOPO = 640, 150          # largura do letreiro e altura do topo na tela
LAR = np.array([1.0, .45, .18])


def _blur(a, r):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255


def _montar():
    lg = Image.open(LOGO).convert('RGBA')
    lg = lg.crop(lg.getbbox())
    h = int(lg.height * LARG / lg.width)
    lg = lg.resize((LARG, h), Image.LANCZOS)
    a = np.asarray(lg).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    x0 = (W - LARG) // 2
    cor = np.zeros((H, W, 3), np.float32)
    alf = np.zeros((H, W), np.float32)
    # extrusão: cópias deslocadas, escurecidas (lado do letreiro)
    PROF = 14
    for d in range(PROF, 0, -1):
        sh = .16 + .14 * (1 - d / PROF)
        y, x = TOPO + d, x0 + d // 2
        reg = alf[y:y + h, x:x + LARG]
        cor[y:y + h, x:x + LARG] = cor[y:y + h, x:x + LARG] * (1 - al[..., None]) + (rgb * .35 + LAR * .65) * sh * al[..., None]
        alf[y:y + h, x:x + LARG] = np.maximum(reg, al)
    # face
    luz = np.linspace(1.12, .92, h)[:, None, None]              # luz de cima
    face = np.clip(rgb * luz * 1.06, 0, 1)
    cor[TOPO:TOPO + h, x0:x0 + LARG] = cor[TOPO:TOPO + h, x0:x0 + LARG] * (1 - al[..., None]) + face * al[..., None]
    alf[TOPO:TOPO + h, x0:x0 + LARG] = np.maximum(alf[TOPO:TOPO + h, x0:x0 + LARG], al)
    cor = np.stack([_blur(cor[..., c], .7) for c in range(3)], -1)   # mesma nitidez da câmera
    alf = _blur(alf, .7)
    halo = _blur(alf, 30) * .55 + _blur(alf, 110) * .5
    sombra = np.roll(np.roll(_blur(alf, 10), 18, 0), 6, 1) * .35        # sombra de contato na parede
    return cor, alf, halo, sombra, (max(0, TOPO - 160), TOPO + h + 220)


COR, ALF, HALO, SOMBRA, (Y0, Y1) = _montar()


def parede(img):
    """1 = parede (o letreiro aparece), 0 = pessoa/objeto/mesa."""
    a = img[Y0:Y1]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    L = a.mean(-1)
    mx, mn = a.max(-1), a.min(-1)
    m = (L > .2) & (L < .62) & (mx - mn < .19) & (b >= g - .01) & (r >= g - .03) & (np.abs(r - b) < .13)
    m = ndi.binary_opening(m, iterations=3)
    m = ndi.binary_closing(m, iterations=2)
    lab, n = ndi.label(m)                       # só regiões grandes de parede (tira buracos em objetos/roupas)
    if n:
        tam = ndi.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, 1 + np.flatnonzero(tam > 4000))
    out = np.zeros(img.shape[:2], np.float32)
    out[Y0:Y1] = _blur(m.astype(np.float32), 1.6)
    return out


def aplicar(img, forca=1.0):
    if forca <= 0:
        return img
    wm = parede(img)[Y0:Y1, :, None] * forca
    reg = img[Y0:Y1]
    lumw = np.clip(reg.mean(-1, keepdims=True) / .33, .6, 1.25)    # o letreiro acompanha a luz da parede
    fundo = reg * (1 - SOMBRA[Y0:Y1, :, None] * (1 - ALF[Y0:Y1, :, None]))
    fundo = 1 - (1 - fundo) * (1 - HALO[Y0:Y1, :, None] * LAR * .8)           # halo laranja (screen)
    al = ALF[Y0:Y1, :, None]
    novo = fundo * (1 - al) + np.clip(COR[Y0:Y1] * (.85 + .15 * lumw), 0, 1) * al
    img = img.copy()
    img[Y0:Y1] = reg * (1 - wm) + novo * wm
    return img
