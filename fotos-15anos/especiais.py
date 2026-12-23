"""Acabamento das 3 especiais com parede amarela. uso: especiais.py <originais> <mascaras> <saida>"""
import json, sys, cv2, numpy as np
from PIL import Image, ImageOps
from visual import visual, grava
from acabamento import acaba
from retrato import limpa
C = json.load(open('criativas.json')); R = json.load(open('retratos.json')); e, mm, sd = sys.argv[1:]
for q in ('quinze_aceso', 'carinho_menina', 'sinuca_cinema'):
    k_ = q if q in C else q + '.JPG'; v = dict(C[k_]); n = v['foto']; n += '' if n.endswith('.JPG') else '.JPG'; c = v.pop('corte', None)
    im = np.ascontiguousarray(np.asarray(ImageOps.exif_transpose(Image.open(f'{e}/{n}')).convert('RGB'))); k = max(im.shape) / 1800; m = np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L'))
    f = dict(corte=0, fundo=0)
    if q == 'sinuca_cinema': im = limpa(im, R[n]['limpa'], k); f.update(R[n]['final'])
    x = acaba(visual(im, m, **{'pasta': e, **v}), m, **f)[0]
    if c: a, b, p, t = [int(u * k) for u in c]; x = x[b:t, a:p]
    grava(x, f'{e}/{n}', f'{sd}/{q}.JPG'); print(q, x.shape)
