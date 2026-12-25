"""Preto e branco das especiais de luz (acompanha o corte da receita). uso: especiais2.py <originais> <pasta das coloridas> <peles> <saida> nomes..."""
import sys, os, cv2, numpy as np
from PIL import Image
from pb import pb
from luz import RECEITA
from visual import grava
e, c, pp, s, *so = sys.argv[1:]; os.makedirs(s, exist_ok=True)
for n in so:
    v = np.asarray(Image.open(f'{c}/IMG_{n}.JPG').convert('RGB')); pm = cv2.imread(f'{pp}/IMG_{n}.png'); k = RECEITA.get(n, {}).get('corte') if n != '7324' else None
    if k: h, w = pm.shape[:2]; pm = pm[int(k[1] * h):int(k[3] * h), int(k[0] * w):int(k[2] * w)]
    r = pb(v, cv2.resize(pm, v.shape[1::-1]).astype(np.float32) / 255); f = f'{s}/IMG_{n}_especial_PB.JPG'
    for q in (95, 93, 91, 89, 86):
        grava(r, f'{e}/IMG_{n}.JPG', f, q)
        if os.path.getsize(f) < 7.25e6: break
    print(n, flush=True)
