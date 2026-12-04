"""Edição ARTÍSTICA (nível "antes e depois" de retocador) para as melhores fotos do Camp — v3.

O que as referências do Guilherme (04/12) ensinam, e a v2 errava (pessoa parecia "recortada e colada"):
  * UMA luz para a cena inteira. A luz nasce onde já faz sentido (céu claro atrás da árvore, refletor do palco) e cai
    em TUDO — pessoa inclusive — com queda suave; nada de "clarear a pessoa / escurecer o fundo" separados.
  * A pessoa está DENTRO do mesmo ar: a névoa e a cor passam por cima dela também (mais leve no rosto), e a luz de trás
    "abraça" a borda dela (light wrap) — é isso que integra.
  * Cada foto recebe só o que o contexto permite: sol só onde há céu/árvore e luz de fora; luz de palco no culto;
    foto sem fonte de luz → só cor (a moça de fundo turquesa). Nada de bolinhas, estrelas ou raios de enfeite.
  * Mesmo grão fino na foto toda no fim (une tudo, tira cara de camadas empilhadas).

Receitas (escolha OLHANDO a foto; --luz corrige a posição quando a automática errar):
  palco  culto/louvor em ambiente fechado: refletor de cima-frente, queda de luz até as bordas, névoa muito leve.
  sol    ao ar livre com céu/claridade atrás: sol na parte clara do céu, névoa quente, contraluz na borda das pessoas.
  cor    sem fonte de luz plausível: só profundidade + gradação de cinema (fundo frio/turquesa, pele quente).
uso: python3 camp/fotos/arte.py foto.jpg [...] --receita palco|sol|cor --saida pasta [--luz 0.7,0.1] [--forca 1]
"""
import argparse
import math
import os
import sys
import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tratar as T  # noqa: E402

RECEITAS = {
    # amb: luz ambiente (1 = sem queda), raio: alcance da luz, lf: brilho da fonte, nev: névoa no ar,
    # esc: fundo um pouco mais escuro (profundidade), bl: desfoque do fundo, wrap: luz abraçando a borda,
    # rim: contraluz na borda do lado da luz, tinta: cor que o fundo puxa (gradação), st/at: sombras/altas luzes
    'palco': dict(amb=.20, raio=.42, lf=.10, nev=.04, esc=.55, bl=.6, wrap=.10, rim=0, sol=False,
                  luz=(1.0, .80, .58), tinta=(.22, .30, .42), tq=.30, st=(.92, .97, 1.05), at=(1.06, 1.0, .90)),
    'sol':   dict(amb=.55, raio=.75, lf=.45, nev=.14, esc=.10, bl=1.0, wrap=.40, rim=.30, sol=True,
                  luz=(1.0, .74, .42), tinta=(.55, .40, .22), tq=.18, st=(.96, .95, 1.02), at=(1.10, .97, .80)),
    'cor':   dict(amb=.45, raio=.6, lf=0, nev=0, esc=.45, bl=.6, wrap=.08, rim=0, sol=False,
                  luz=(1.0, .85, .70), tinta=(.18, .42, .48), tq=.24, st=(.92, 1.0, 1.04), at=(1.07, .99, .88)),
}


def _blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), max(.5, s))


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
    """desfoca só o fundo (a cor da pessoa não vaza para fora). Perto da borda, DENTRO da pessoa, devolve a cor do
    fundo vizinho — é a fonte do light wrap."""
    f = 1 - gm
    num = np.dstack([_blur(a[..., c] * f, s) for c in range(3)])
    den = _blur(f, s)[..., None]
    return np.where(den > 1e-3, num / np.maximum(den, 1e-3), a)


def luz_auto(a, gm, receita, cx, rosto=None):
    h, w = a.shape[:2]
    if receita == 'sol':                     # a parte mais clara do céu/fundo no alto (onde o sol "estaria")
        L = _blur(T.luma(a) * (1 - gm), w * .03)
        L[int(h * .45):] = 0
        y, x = np.unravel_index(np.argmax(L), L.shape)
        return x / w, max(.02, y / h - .03)
    if rosto is not None:                    # foco do refletor: o círculo de luz cai no rosto/peito de quem canta
        return rosto[0], rosto[1] + .06
    return cx, .3


def arte(im, receita='palco', luz=None, forca=1.0, log=False, sol=None):
    R = dict(RECEITAS[receita])
    if sol is not None:
        R['sol'] = sol
    base = T.tratar(im, log=log)
    a = np.asarray(base).astype(np.float32) / 255
    u8 = np.asarray(base)
    h, w = a.shape[:2]
    gente = T.mascara_pessoas(u8)
    tem = gente is not None and gente.mean() > .01
    gente = solida(gente) if tem else np.zeros((h, w), np.float32)
    gm = np.clip(T.borda_real(gente, a, 4), 0, 1)
    faces = T.rostos(u8)
    mr = T.mascara_rostos(a.shape, faces)
    # máscara do "fundo que escurece": entra um pouco DENTRO da borda e pega franja clara (parede entre fios de cabelo),
    # senão sobra uma linha clara em volta da pessoa
    gq = _blur(cv2.erode(gente, np.ones((7, 7))), 2.5)
    if tem:
        dent0 = cv2.distanceTransform((gente > .5).astype(np.uint8), cv2.DIST_L2, 5)
        hsv_ = cv2.cvtColor(u8, cv2.COLOR_RGB2HSV_FULL)
        branco = np.clip((T.luma(a) - .5) / .2, 0, 1) * np.clip((70 - hsv_[..., 1].astype(np.float32)) / 35, 0, 1)
        gq = gq * (1 - _blur(np.clip(1 - dent0 / (w * .025), 0, 1) * branco * (1 - mr), 1.5))
    if tem:
        ys, xs = np.nonzero(gente > .5)
        cx, topo = xs.mean() / w, ys.min() / h
    else:
        cx, topo = .5, .5
    rosto = None
    if faces:
        f = max(faces, key=lambda f: f[2] * f[3])
        rosto = ((f[0] + f[2] / 2) / w, (f[1] + f[3] / 2) / h)
    if luz is None:
        luz = luz_auto(a, gm, receita, cx, rosto)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    asp = w / h
    r = np.hypot((xx / w - luz[0]) * asp, yy / h - luz[1]) / max(asp, 1)
    cor_luz = np.array(R['luz'], np.float32)

    # 1) profundidade: fundo desfocado como lente (cresce com a distância da pessoa)
    if tem and R['bl']:
        d = cv2.distanceTransform(((gente < .5) * 255).astype(np.uint8), cv2.DIST_L2, 5) / math.hypot(h, w)
        k = (np.clip(d / .06, 0, 1) * R['bl'] * forca)[..., None]
        des = so_fundo(a, gm, w * .004) * (1 - k) + so_fundo(a, gm, w * .011) * k
        kk = np.clip(k * 2.5, 0, 1) * (1 - gm)[..., None]
        a = a * (1 - kk) + des * kk

    # 2) gradação de cinema na foto TODA (pessoa junto), fundo puxando a cor da receita
    L = T.luma(a)[..., None]
    pele = np.maximum(T.pele_cor(a), mr)[..., None]
    tinta = np.array(R['tinta'], np.float32)
    alvo = L + (tinta - tinta.mean()) * .9 * np.clip(L * 1.6, 0, 1)          # mesma luz, outra cor
    q = R['tq'] * forca * ((1 - gm)[..., None] + .12 * gm[..., None]) * (1 - .8 * pele)
    a = a * (1 - q) + alvo * q
    L = T.luma(a)[..., None]
    ws = (1 - L) ** 2 * .5 * forca * (1 - .6 * pele)
    wh = L ** 2 * .45 * forca
    a = a * (1 - ws) + np.clip(a * np.array(R['st']), 0, 1) * ws
    a = a * (1 - wh) + np.clip(a * np.array(R['at']), 0, 1) * wh

    # 3) UMA luz na cena: queda suave a partir da fonte, em luz linear, para todos; normalizada no rosto/pessoa
    if R['amb'] < 1:
        campo = R['amb'] + (1 - R['amb']) * np.exp(-(r / R['raio']) ** 2)
        ref = campo[mr > .5].mean() if faces else (campo[gente > .5].mean() if tem else campo.mean())
        campo = np.clip(campo / max(ref, .05), 0, 1.15)
        campo = campo * (1 - R['esc'] * forca * (1 - gq))                    # fundo um pouco mais longe
        a = T.srgb(T.lin(a) * campo[..., None])
    elif R['esc']:
        a = T.srgb(T.lin(a) * (1 - R['esc'] * forca * (1 - gq))[..., None])
    if faces:                                                                   # retoque clássico: rosto meio ponto
        a = T.srgb(T.lin(a) * (1 + .12 * forca * _blur(mr, w * .01))[..., None])

    # 4) ar: brilho da fonte + névoa, por cima de tudo (pessoa no mesmo ar, rosto mais protegido)
    ar = (np.exp(-(r / .30) ** 2) * R['lf'] + np.exp(-(r / .8) ** 2) * R['nev']) * forca
    if R['sol']:
        ar = ar + np.exp(-(r / .035) ** 2) * .9 * forca                       # o próprio sol
    ar = ar * (1 - .55 * gm) * (1 - .35 * mr)
    if R['sol']:
        ar = ar * (1 - .45 * gm * np.exp(-(r / .3) ** 2))                     # pessoa na frente do sol tapa o núcleo
    a = 1 - (1 - a) * (1 - np.clip(ar, 0, 1)[..., None] * cor_luz)

    # 5) integração: light wrap (cor/luz do fundo entra na borda da pessoa) + contraluz do lado da fonte
    if tem:
        dent = cv2.distanceTransform((gente > .5).astype(np.uint8), cv2.DIST_L2, 5)
        faixa = np.exp(-dent / (w * .006)) * gm                                # borda interna, some em poucos px
        fonte_bg = so_fundo(a, gm, w * .02)
        brilho_bg = np.clip(T.luma(fonte_bg) * 1.3, 0, 1)[..., None]
        wrap = (faixa * R['wrap'] * forca)[..., None] * brilho_bg
        a = 1 - (1 - a) * (1 - wrap * fonte_bg)
        if R['rim'] and luz[1] < topo + .1:                                    # só se a luz está atrás/acima
            gx = cv2.Sobel(gm, cv2.CV_32F, 1, 0, ksize=7)
            gy = cv2.Sobel(gm, cv2.CV_32F, 0, 1, ksize=7)
            dx, dy = luz[0] * w - xx, luz[1] * h - yy
            lado = np.clip(-(gx * dx + gy * dy) / (np.hypot(dx, dy) + 1e-3), 0, None)
            if (lado > 0).any():
                lado = _blur(lado / (np.percentile(lado[lado > 0], 95) + 1e-6), w * .004)
            rim = np.clip(lado, 0, 1) * np.exp(-dent / (w * .004)) * gm * R['rim'] * forca
            rim = rim * np.clip(1.2 - r, 0, 1)
            a = 1 - (1 - a) * (1 - rim[..., None] * cor_luz)

    # 6) acabamento: vinheta leve, curva S, níveis, grão fino igual na foto toda
    v = np.hypot((xx - w / 2) / (w * .62), (yy - h * .5) / (h * .62))
    a = a * (1 - .25 * forca * np.clip(v - .5, 0, 1) ** 1.4)[..., None]
    a = a + (a - a * a) * .30 * forca * (a - .5) * 2
    lo = np.percentile(a[::6, ::6], .05)                                       # só ponto de preto: esticar os brancos
    a = np.clip((a - lo) / (1 - lo), 0, 1)                                     # desfazia a queda de luz
    g = np.random.default_rng(7).standard_normal((h, w)).astype(np.float32)
    g = _blur(g, .6) * .022 * forca * (1 - np.abs(T.luma(a) - .5) * 1.2)
    a = a + g[..., None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('fotos', nargs='+')
    ap.add_argument('--receita', default='palco', choices=list(RECEITAS))
    ap.add_argument('--saida', default='camp/fotos/saida_arte')
    ap.add_argument('--luz', default=None, help='x,y em fração da foto (0–1; y<0 = acima do quadro)')
    ap.add_argument('--forca', type=float, default=1.0)
    ap.add_argument('--sem-sol', action='store_true', help='receita sol sem o disco do sol (céu não aparece)')
    o = ap.parse_args()
    luz = tuple(float(v) for v in o.luz.split(',')) if o.luz else None
    os.makedirs(o.saida, exist_ok=True)
    for p in o.fotos:
        b = os.path.splitext(os.path.basename(p))[0]
        print(b, o.receita)
        img = arte(Image.open(p), o.receita, luz, o.forca, log=True, sol=False if o.sem_sol else None)
        T.nitidez(img).save(f'{o.saida}/{b}_{o.receita}.jpg', quality=94)
        T.feed(img).save(f'{o.saida}/{b}_{o.receita}_feed.jpg', quality=94)
