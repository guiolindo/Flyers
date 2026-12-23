"""Seleção de fotos de evento (15 anos da Marianna): agrupa as fotos em CENAS e escolhe a melhor de cada uma.
Cena = fotos seguidas no tempo E parecidas na imagem (mesmo lugar, mesmas pessoas, mesmo enquadramento).
Uma cena nova começa quando o intervalo passa de GAP segundos ou a imagem muda demais.
Nota de cada foto (miniatura): nitidez (variância do Laplaciano), exposição (meio-tom), contraste. A escolha final de
cada cena é conferida a olho nas folhas de miniaturas (expressão, olhos abertos, enquadramento).
uso: python3 fotos-15anos/cenas.py <lista.json> <pasta_miniaturas> <saida.json>
"""
import json
import os
import sys
import numpy as np
from PIL import Image

LISTA, MINI, SAIDA = sys.argv[1:4]
GAP = 25.0          # s
DIF = 0.32          # distância visual (0..1) acima da qual é outra cena

L = json.load(open(LISTA))
L = L if isinstance(L, list) else L.get('arquivos', L)
F = sorted([f for f in L if f.get('album') == '0Marianna' and f['tipo'].startswith('image')], key=lambda f: (f['data'], f['nome']))


def assinatura(caminho):
    im = Image.open(caminho).convert('RGB')
    peq = np.asarray(im.resize((24, 16), Image.BILINEAR)).astype(np.float32) / 255
    hsv = np.asarray(im.convert('HSV').resize((48, 32))).astype(np.float32)
    hist = np.histogram2d(hsv[..., 0].ravel(), hsv[..., 2].ravel(), bins=(12, 6), range=((0, 256), (0, 256)))[0].ravel()
    hist /= hist.sum() + 1e-6
    g = np.asarray(im.convert('L')).astype(np.float32)
    lap = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    nit = float(lap.var())
    media = float(g.mean() / 255)
    contraste = float(g.std() / 255)
    return peq, hist, nit, media, contraste


itens = []
for f in F:
    c = os.path.join(MINI, f"{f['h']}.jpg")
    if not os.path.exists(c):
        continue
    peq, hist, nit, media, contraste = assinatura(c)
    itens.append(dict(h=f['h'], nome=f['nome'], t=f['data'] / 1000, w=f['w'], a=f['a'], bytes=f['bytes'],
                      peq=peq, hist=hist, nit=nit, media=media, contraste=contraste))


def dist(a, b):
    d1 = np.abs(a['peq'] - b['peq']).mean() * 2.2                         # layout/cores no lugar
    d2 = .5 * np.abs(a['hist'] - b['hist']).sum()                          # paleta geral
    orient = 0 if (a['w'] > a['a']) == (b['w'] > b['a']) else .35          # deitada × em pé = outro enquadramento
    return min(1.0, .55 * d1 + .45 * d2 + orient)


cenas = []
for it in itens:
    if cenas:
        ult = cenas[-1]
        ref = ult[-1]
        d = min(dist(it, x) for x in ult[-3:])                             # compara com as 3 últimas da cena
        if it['t'] - ref['t'] <= GAP and d < DIF:
            ult.append(it)
            continue
    cenas.append([it])


def nota(it, cena):
    nits = np.array([x['nit'] for x in cena])
    n_nit = (it['nit'] - nits.min()) / (np.ptp(nits) + 1e-6) if len(cena) > 1 else 1
    expo = 1 - min(1, abs(it['media'] - .45) / .35)
    return .65 * n_nit + .25 * expo + .10 * min(1, it['contraste'] / .25)


saida = []
for i, cena in enumerate(cenas):
    notas = [nota(x, cena) for x in cena]
    best = int(np.argmax(notas))
    saida.append(dict(cena=i, inicio=cena[0]['t'], n=len(cena), fotos=[x['h'] for x in cena], nomes=[x['nome'] for x in cena],
                      notas=[round(v, 3) for v in notas], escolhida=cena[best]['h'], escolhida_nome=cena[best]['nome']))
json.dump(saida, open(SAIDA, 'w'), indent=1)
tam = [len(c) for c in cenas]
print(f'{len(itens)} fotos → {len(cenas)} cenas  (média {np.mean(tam):.1f} fotos/cena, maior {max(tam)}; cenas de 1 foto: {sum(1 for t in tam if t == 1)})')
