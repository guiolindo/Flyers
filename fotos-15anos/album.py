"""Ajuste inicial de cada foto do album para o visual.py, conforme a cena. uso: album.py <originais> <mascaras> <lista> <visual.json> <saida.json>
Rosto de convidado fora do recorte => fundo quase sem desfoque; recorte vazio/duvidoso => foto inteira tratada por igual (m=1)."""
import json, sys
LEVE = dict(leve=1, todos=1, rosa=.1, denso=.04, magenta=.006, contraste=.35, macio=.96, alvo=.30, teto_fundo=.10, pele=.3)   # entrada: versao aprovada (editar.py)
import cv2, numpy as np
from PIL import Image, ImageOps
from visual import rostos
e, mm, li, vj, out = sys.argv[1:]; V = json.load(open(vj)); A = {}
for l in open(li):
    if not l.strip(): continue
    n = l.split()[0]; num = int(n[4:8]) if n.startswith('IMG') else 0
    if n in V: A[n] = V[n]; continue
    im = Image.open(f'{e}/{n}'); im.draft('RGB', (1800, 1800)); im = ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((1800, 1800)); im = np.asarray(im)
    m = cv2.resize(np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L')), im.shape[1::-1]) / 255; fs = rostos(im, 1)
    fora = sum(m[int(y + .2 * h):int(y + .8 * h), int(x + .2 * w):int(x + .8 * w)].mean() < .6 for x, y, w, h in fs)
    o = dict(LEVE)
    if num >= 7355: o.update(leve=0, todos=0, alvo=.30, pele=.55, teto_fundo=None, desfoque=6, fundo_ev=-.6, fundo_sat=1., rosa=.8, denso=.22, magenta=.03, contraste=1.1, macio=.9)
    elif m.mean() < .06 or fora and not len(fs) - fora or fora > 2: o.update(inteira=1, desfoque=0)
    elif fora: o.update(desfoque=1.2, fundo_ev=-.25, fundo_sat=.95)
    else: o.update(desfoque=2.6, fundo_ev=-.5, fundo_sat=.95)
    if num >= 7355 and m.mean() < .06 and not len(fs): o.update(inteira=1, desfoque=0)
    A[n] = o
json.dump(A, open(out, 'w'), indent=0); from collections import Counter; print(Counter((a.get('inteira', 0), a.get('desfoque')) for a in A.values()))
