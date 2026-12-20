"""Retoque profissional sobre a ARENA REAL (sem trocar o cenário) — lição de 20/12: cenário inventado = colado.
O que um retocador faria nessas fotos:
  1. Fundo em clave baixa: comprime os brancos da camuflagem (brigavam com a pessoa), escurece em luz linear, tira um
     pouco de cor; balões continuam (é o lugar), só mais escuros. Faixas de parede branca/escada nas bordas: queimadas.
  2. Profundidade: névoa suave ENTRE a pessoa e a parede, mais densa em cima (luz do teto), cor neutra-fria.
  3. Pessoa: realce no rosto/olhos (dodge suave), clareza no equipamento (luneta, trilhos, cano), vermelho mais fundo,
     pele natural; leve contraluz vindo de cima (a luz do teto que já existe).
  4. Acabamento de cinema: split-tone, curva S, vinheta, grão; corte 4:5 com composição.
uso: python3 fotos-airsoft/arena.py foto.jpg saida.jpg [--queimar x0,y0,x1,y1 ...] [--excluir x0,y0,x1,y1 ...]
"""
import argparse
import os
import sys
import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editar as E  # noqa: E402

SMOKE = os.path.join(E.RAIZ, 'assets/packs/Fumaça, névoa e poeira/Resource Boy - Smoke Textures/')


def principal(foto, saida, queimar=(), excluir=()):
    im = Image.open(foto).convert('RGB')
    a = np.asarray(im).astype(np.float32) / 255
    h, w = a.shape[:2]
    m = E.mascara(im)
    for r in excluir:
        x0, y0, x1, y1 = r
        m[y0:y1, x0:x1] = 0
    gm = E.guiada(m, a, 6)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sk = E.pele(a) * gm
    fundo_m = 1 - gm

    # 1) fundo em clave baixa
    L = E.luma(a)[..., None]
    comp = np.where(L > .45, .45 + (L - .45) * .35, L)                  # brancos da camuflagem comprimidos
    bg = a * (comp / np.maximum(L, 1e-4))
    Lb = E.luma(bg)[..., None]
    bg = Lb + (bg - Lb) * .55                                            # menos cor
    bg = bg * np.array([.94, .98, 1.04])
    bg = E.srgb(E.lin(bg) * .30)                                         # clave baixa de verdade
    bg = bg + (bg - bg * bg) * (bg - .5) * .9                            # pretos profundos, brilhos dos balões ficam
    bg = np.dstack([E.blur(bg[..., c], 1.6) for c in range(3)])          # separação leve (lente), quase nítido
    for r in queimar:                                                    # bordas que distraem (parede branca, escada)
        x0, y0, x1, y1 = r
        q = np.zeros((h, w), np.float32)
        q[y0:y1, x0:x1] = 1
        q = E.blur(q, w * .03)
        bg = bg * (1 - .85 * q[..., None])
    gq = E.blur(cv2.erode((m > .5).astype(np.float32), np.ones((7, 7), np.uint8)), 2.5)   # o fundo escuro entra 3 px na borda (some o halo)
    a2 = a * gq[..., None] + bg * (1 - gq)[..., None]

    # 2) névoa entre a pessoa e a parede (mais densa em cima, onde está a luz do teto)
    nev = Image.open(SMOKE + '159.jpg').convert('L')
    nev = np.asarray(nev.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    nev = np.clip((nev - .05) / .7, 0, 1)
    perfil = np.clip(1.0 - yy / h * 1.6, 0, 1) ** 1.5                     # só no alto (luz do teto atravessando)
    densidade = (nev * .6 + .15) * perfil * fundo_m
    cor_n = np.array([.55, .60, .66])
    a2 = E.tela(a2, densidade[..., None] * cor_n * .12)

    # 3) pessoa: dodge no rosto/alto do corpo, clareza no equipamento, vermelho mais fundo, luz de cima
    alto = np.clip(1 - (yy / h - .08) / .5, 0, 1) * gm
    xs_ = np.nonzero(gm.max(0) > .5)[0]
    lado = np.clip(1.25 - (xx - xs_.min()) / max(1, xs_.max() - xs_.min()) * .55, .7, 1.25)   # luz modelando: esquerda mais clara
    a2 = E.srgb(E.lin(a2) * (1 + .22 * alto)[..., None] * (1 + (lado - 1) * gm)[..., None])
    Lp = E.luma(a2)[..., None]
    a2 = a2 * (1 - gm[..., None] * .5) + np.clip(Lp + (a2 - Lp) * 1.0 + (a2 - .45) * .18, 0, 1) * gm[..., None] * .5   # contraste na pessoa
    det = a2 - np.dstack([E.blur(a2[..., c], w * .006) for c in range(3)])
    a2 = a2 + det * (.45 * gm * (1 - .85 * sk) + .10 * sk)[..., None]
    hsv = cv2.cvtColor((np.clip(a2, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    H_, S_, V_ = hsv[..., 0] / 255 * 360, hsv[..., 1] / 255, hsv[..., 2] / 255
    verm = np.clip(1 - np.minimum(np.abs(H_), np.abs(H_ - 360)) / 18, 0, 1) * np.clip((S_ - .35) / .2, 0, 1) * gm * (1 - sk)
    V_ = V_ * (1 - .16 * verm)
    S_ = S_ * (1 - .05 * verm)
    hsv = np.stack([H_ / 360 * 255, np.clip(S_, 0, 1) * 255, np.clip(V_, 0, 1) * 255], -1).astype(np.uint8)
    a2 = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB_FULL).astype(np.float32) / 255
    # contraluz de cima: borda superior da cabeça/ombros (gradiente da máscara apontando para cima)
    gy = cv2.Sobel(gm, cv2.CV_32F, 0, 1, ksize=7)
    topo = np.clip(gy / (np.percentile(gy[gy > 0], 97) + 1e-6) if (gy > 0).any() else gy, 0, 1)
    borda = np.clip(gm - cv2.erode(gm, np.ones((7, 7), np.uint8)), 0, 1)
    rim = E.blur(topo * borda, 1.5) * np.clip(1.1 - yy / h * 1.6, 0, 1)
    a2 = E.tela(a2, rim[..., None] * np.array([.85, .90, 1.0]) * .30)

    # 4) acabamento
    L = E.luma(a2)[..., None]
    ws, wh = (1 - L) ** 2 * .40, L ** 2 * .30
    a2 = a2 * (1 - ws) + np.clip(a2 * np.array([.88, .98, 1.06]), 0, 1) * ws
    a2 = a2 * (1 - wh) + np.clip(a2 * np.array([1.05, 1.0, .93]), 0, 1) * wh
    a2 = a2 + (a2 - a2 * a2) * (a2 - .5) * .8
    a2 = a2 * .975 + .015
    v = np.hypot((xx - w * .5) / (w * .7), (yy - h * .45) / (h * .65))
    a2 = a2 * (1 - .40 * np.clip(v - .45, 0, 1) ** 1.2)[..., None]
    a2 = a2 + (a2 - np.dstack([E.blur(a2[..., c], 1.1) for c in range(3)])) * .22
    g = np.random.default_rng(3).standard_normal((h, w)).astype(np.float32)
    a2 = a2 + E.blur(g, .7)[..., None] * .016 * (1 - np.abs(L - .5))
    out = Image.fromarray((np.clip(a2, 0, 1) * 255).astype(np.uint8))
    out.save(saida, quality=95)
    # 4:5 com a cabeça dentro
    fh = int(w * 5 / 4)
    ys = np.nonzero(m.max(1) > .5)[0]
    y0 = int(np.clip(ys.min() - fh * .05, 0, h - fh))
    out.crop((0, y0, w, y0 + fh)).resize((1080, 1350), Image.LANCZOS).save(saida.replace('.jpg', '_feed.jpg'), quality=95)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('foto')
    ap.add_argument('saida')
    ap.add_argument('--queimar', action='append', default=[])
    ap.add_argument('--excluir', action='append', default=[])
    o = ap.parse_args()
    principal(o.foto, o.saida, [tuple(int(v) for v in r.split(',')) for r in o.queimar],
              [tuple(int(v) for v in r.split(',')) for r in o.excluir])
    print(o.saida)
