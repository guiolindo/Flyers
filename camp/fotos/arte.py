"""Edição ARTÍSTICA (nível "antes e depois" de retocador) para as melhores fotos do Camp.
Referências do Guilherme (04/12): menina de casaco amarelo na névoa laranja, irmãs com sol e folhas, rapaz com céu
dramático, moça com fundo turquesa, canal com céu de pôr do sol. O que essas edições fazem, e este script faz:
  1. parte da foto já tratada (tratar.py: ruído, luz, rosto, cor natural);
  2. PROFUNDIDADE: fundo desfocado como lente clara (cresce com a distância da pessoa) — a pessoa "descola";
  3. DODGE & BURN forte: fundo escurecido, pessoas e rostos com luz;
  4. LUZ: fonte de luz quente (sol/refletor) com brilho, névoa (haze) e raios saindo dela; luz de contorno (rim) na
     pessoa do lado da luz;
  5. CÉU (estilo 'dourado'): céu claro/lavado vira pôr do sol (roxo → laranja), com o sol atrás;
  6. COR DE CINEMA (split toning): sombras frias/profundas, altas luzes douradas; pele protegida;
  7. ATMOSFERA: bokeh (pontos de luz desfocados) no culto; vinheta.
Estilos: 'culto' (louvor/pregação: fundo escuro, luz de cima, raios e bokeh), 'dourado' (ao ar livre: sol de fim de
tarde, névoa quente, céu de pôr do sol), 'drama' (céu/fundo escuro e frio, pessoa quente — como o rapaz da referência).
uso: python3 camp/fotos/arte.py foto.jpg [...] --estilo culto --saida pasta [--luz 0.5,0.05] [--forca 1]
"""
import argparse
import math
import os
import sys
import numpy as np
import cv2
from PIL import Image, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tratar as T  # noqa: E402

ESTILOS = {
    #            fundo_escuro  desfoque  luz_cor             luz_forca  nevoa  raios  bokeh  sombra_tinta          alta_tinta          vinheta
    'culto':   dict(esc=.80, bl=1.0, luz=(1.0, .78, .48), lf=.38, nev=.14, rai=.22, bok=.0, st=(.90, .95, 1.04), at=(1.08, .98, .82), vin=.38),
    'dourado': dict(esc=.30, bl=1.0, luz=(1.0, .72, .38), lf=.70, nev=.34, rai=.18, bok=.0, st=(1.00, .92, .88), at=(1.10, .95, .76), vin=.30),
    'drama':   dict(esc=.30, bl=.6, luz=(1.0, .80, .60), lf=.25, nev=.08, rai=.0, bok=.0, st=(.78, .95, 1.12), at=(1.06, .97, .88), vin=.40),
}


def _blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), max(.5, s))


def mascara_ceu(a):
    """céu = região clara, pouco texturizada, ligada à borda de cima."""
    h, w = a.shape[:2]
    L = T.luma(a)
    tex = np.abs(L - _blur(L, 3))
    tex = _blur(tex, 6)
    hsv = cv2.cvtColor((a * 255).astype(np.uint8), cv2.COLOR_RGB2HSV_FULL)
    cand = ((L > .62) & (tex < .025) & (hsv[..., 1] < 150)).astype(np.uint8)
    cand[int(h * .65):] = 0
    n, lab = cv2.connectedComponents(cand)
    topo = set(np.unique(lab[0])) - {0}
    m = np.isin(lab, list(topo)).astype(np.float32)
    if m.mean() < .03:
        return None
    return T.borda_real(m, a, 6)


def ceu_por_do_sol(h, w, sol):
    y = np.linspace(0, 1, h)[:, None]
    top = np.array([.24, .16, .42]); meio = np.array([.86, .42, .38]); base = np.array([1.0, .74, .42])
    t = np.clip(y / .75, 0, 1)[..., None]
    g = np.where(t < .5, top + (meio - top) * (t / .5), meio + (base - meio) * ((t - .5) / .5))
    g = np.broadcast_to(g, (h, w, 3)).copy()
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - sol[0] * w) / w, (yy - sol[1] * h) / h)
    g = 1 - (1 - g) * (1 - (np.exp(-(r / .18) ** 2) * .9)[..., None] * np.array([1, .9, .7]))
    rng = np.random.default_rng(5)                                  # nuvens suaves
    nz = _blur(rng.random((h // 16 + 1, w // 16 + 1)).astype(np.float32), 1.5)
    nz = cv2.resize(nz, (w, h), interpolation=cv2.INTER_CUBIC)
    return np.clip(g * (.92 + .16 * nz[..., None]), 0, 1)


def raios(h, w, fonte, n=9, seed=3):
    """feixes de luz volumétricos: poucos, largos, bem suaves (luz atravessando névoa), não 'estrela'."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ang = np.arctan2(yy - fonte[1] * h, xx - fonte[0] * w)
    rng = np.random.default_rng(seed)
    perfil = np.zeros(720, np.float32)
    for _ in range(n):
        c = int(rng.integers(180, 540)); lg = int(rng.integers(14, 40))    # só para baixo (feixes caindo)
        perfil[c:c + lg] += rng.uniform(.4, 1)
    perfil = np.convolve(np.tile(perfil, 3), np.hanning(31) / 15.5, 'same')[720:1440]
    idx = ((ang + math.pi) / (2 * math.pi) * 720).astype(int) % 720
    r = np.hypot((xx - fonte[0] * w) / w, (yy - fonte[1] * h) / h)
    out = perfil[idx] * np.exp(-r / .7) * np.clip(r / .15, 0, 1)
    return _blur(out.astype(np.float32), w * .006)


def bokeh(h, w, fundo, cor, seed=9):
    rng = np.random.default_rng(seed)
    cam = np.zeros((h, w), np.float32)
    for _ in range(int(26 * (w * h) / 2.5e6) + 14):
        x, y = rng.integers(0, w), rng.integers(0, int(h * .7))
        if fundo[y, x] < .6:
            continue
        r = int(rng.uniform(.012, .035) * w)
        cv2.circle(cam, (int(x), int(y)), r, float(rng.uniform(.35, 1)), -1, cv2.LINE_AA)
    cam = _blur(cam, w * .004)
    return cam[..., None] * np.array(cor)


def solida(g):
    """máscara de pessoa sem buracos (buraco no braço = luz/tinta do fundo vazando na pele)."""
    b = (g > .5).astype(np.uint8)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    cs, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cs = [c for c in cs if cv2.contourArea(c) > b.size * .002]
    out = np.zeros_like(b)
    cv2.drawContours(out, cs, -1, 1, -1)
    return out.astype(np.float32)


def so_fundo(a, gm, s):
    """desfoca só o fundo: a cor da pessoa não vaza para fora dela (era o 'halo' claro em volta)."""
    f = (1 - gm)[..., None]
    num = np.dstack([_blur(a[..., c] * f[..., 0], s) for c in range(3)])
    den = _blur(f[..., 0], s)[..., None]
    return np.where(den > 1e-3, num / np.maximum(den, 1e-3), a)


def arte(im, estilo='culto', luz=None, forca=1.0, log=False):
    E = ESTILOS[estilo]
    base = T.tratar(im, log=log)
    a = np.asarray(base).astype(np.float32) / 255
    u8 = np.asarray(base)
    h, w = a.shape[:2]
    gente = T.mascara_pessoas(u8)
    if gente is None:
        gente = np.zeros((h, w), np.float32)
    gente = solida(gente)
    gm = np.clip(T.borda_real(gente, a, 4), 0, 1)
    # o fundo escurece até um pouco DENTRO da borda da pessoa: sem faixa clara (halo) entre pessoa e fundo
    gq = _blur(cv2.erode(gente, np.ones((7, 7))), 2.5)
    # franja de cabelo/roupa com parede branca "dentro" da máscara: perto da borda, o que é claro e sem cor também escurece
    dent = cv2.distanceTransform((gente > .5).astype(np.uint8), cv2.DIST_L2, 5)
    perto = np.clip(1 - dent / (w * .02), 0, 1)
    hsv_ = cv2.cvtColor((a * 255).astype(np.uint8), cv2.COLOR_RGB2HSV_FULL)
    branco = np.clip((T.luma(a) - .55) / .2, 0, 1) * np.clip((60 - hsv_[..., 1].astype(np.float32)) / 30, 0, 1)
    gq = gq * (1 - _blur(perto * branco * (1 - mr), 1.5))
    faces = T.rostos(u8)
    mr = T.mascara_rostos(a.shape, faces)
    # posição da luz: acima/atrás das pessoas
    if luz is None:
        if gente.mean() > .01:
            ys, xs = np.nonzero(gente > .5)
            cx = float(np.clip(xs.mean() / w + (.18 if estilo == 'dourado' else 0), .1, .9))
        else:
            cx = .5
        luz = (cx, -.12 if estilo == 'culto' else .16)
    fundo = 1 - gm
    # 5) céu (antes de tudo, para receber a mesma luz)
    if estilo in ('dourado', 'drama'):
        ceu = mascara_ceu(a)
        if ceu is not None:
            if estilo == 'dourado':
                novo = ceu_por_do_sol(h, w, luz)
            else:
                Lc = T.luma(a)[..., None]
                novo = np.clip((Lc - .55) * 1.8 + .35, 0, 1) * np.array([.55, .66, .72]) + .06
            k = (ceu * fundo)[..., None] * forca
            a = a * (1 - k) + (novo * (.55 + .45 * T.luma(a)[..., None]) * .6 + novo * .4) * k
    # 2) profundidade: desfoque crescendo com a distância da pessoa
    if gente.mean() > .01:
        d = cv2.distanceTransform(((gente < .5) * 255).astype(np.uint8), cv2.DIST_L2, 5) / math.hypot(h, w)
        k = np.clip(d / .08, 0, 1)[..., None] * E['bl'] * forca
        b1 = so_fundo(a, gm, w * .004)
        b2 = so_fundo(a, gm, w * .012)
        des = b1 * (1 - k) + b2 * k
        kk = np.clip(k * 2.2, 0, 1) * fundo[..., None]
        a = a * (1 - kk) + des * kk
    # 3) burn no fundo / dodge na pessoa e rosto
    Lf_ = T.luma(a)[..., None]
    bgcor = Lf_ + (a - Lf_) * .75                                     # fundo um pouco menos saturado
    a = a * (1 - fundo[..., None] * .6 * forca) + bgcor * fundo[..., None] * .6 * forca
    a = T.srgb(T.lin(a) * (1 - E['esc'] * forca * (1 - gq)[..., None]))  # burn em luz linear (escurece de verdade)
    a = T.srgb(T.lin(a) * (1 + .25 * forca * gm[..., None]))
    if faces:
        a = T.srgb(T.lin(a) * (1 + .18 * forca * mr[..., None]))
    # 6) cor de cinema (split toning), pele protegida
    L = T.luma(a)[..., None]
    pele = np.maximum(T.pele_cor(a), mr)[..., None]
    ws = (1 - L) ** 2 * .55 * forca * (1 - .7 * pele)
    wh = L ** 2 * .5 * forca
    a = a * (1 - ws) + np.clip(a * np.array(E['st']), 0, 1) * ws
    a = a * (1 - wh) + np.clip(a * np.array(E['at']), 0, 1) * wh
    # 4) luz: brilho + névoa + raios (atrás da pessoa) + contorno
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((xx - luz[0] * w) / w, (yy - luz[1] * h) / h)
    brilho = np.exp(-(r / .32) ** 2)
    nevoa = np.exp(-(r / .75) ** 2)
    cor_luz = np.array(E['luz'])
    tela = (brilho * E['lf'] + nevoa * E['nev']) * forca
    if E['rai']:
        tela = tela + raios(h, w, luz) * E['rai'] * forca
    tela = tela * (1 - .95 * gm)                                     # luz passa ATRÁS da pessoa (não lava o rosto)
    a = 1 - (1 - a) * (1 - np.clip(tela, 0, 1)[..., None] * cor_luz)
    if E.get('rim') and gente.mean() > .01:                         # rim light do lado da luz (desligado: parecia contorno)
        gx = cv2.Sobel(gm, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(gm, cv2.CV_32F, 0, 1, ksize=5)
        dx, dy = luz[0] * w - xx, luz[1] * h - yy
        nrm = np.hypot(dx, dy) + 1e-3
        rim = np.clip(-(gx * dx + gy * dy) / nrm, 0, None)
        rim = _blur(np.clip(rim / (rim.max() + 1e-6) * 3, 0, 1), 2) * cv2.erode(gm, np.ones((5, 5))) * .22 * forca
        a = 1 - (1 - a) * (1 - rim[..., None] * cor_luz)
    # 7) bokeh e vinheta
    if E['bok']:
        a = 1 - (1 - a) * (1 - np.clip(bokeh(h, w, fundo, cor_luz * .55, ) * E['bok'] * forca, 0, 1))
    v = np.hypot((xx - w / 2) / (w * .62), (yy - h * .48) / (h * .62))
    a = a * (1 - E['vin'] * forca * np.clip(v - .45, 0, 1) ** 1.4)[..., None]
    a = a + (a - a * a) * .35 * forca * (a - .5) * 2                 # curva S
    a = T.niveis(a, .05, 99.95)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('fotos', nargs='+')
    ap.add_argument('--estilo', default='culto', choices=list(ESTILOS))
    ap.add_argument('--saida', default='camp/fotos/saida_arte')
    ap.add_argument('--luz', default=None, help='x,y em fração da foto (0–1)')
    ap.add_argument('--forca', type=float, default=1.0)
    o = ap.parse_args()
    luz = tuple(float(v) for v in o.luz.split(',')) if o.luz else None
    os.makedirs(o.saida, exist_ok=True)
    for p in o.fotos:
        b = os.path.splitext(os.path.basename(p))[0]
        print(b, o.estilo)
        img = arte(Image.open(p), o.estilo, luz, o.forca, log=True)
        T.nitidez(img).save(f'{o.saida}/{b}_{o.estilo}.jpg', quality=94)
        T.feed(img).save(f'{o.saida}/{b}_{o.estilo}_feed.jpg', quality=94)
