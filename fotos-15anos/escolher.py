"""Junta grupos.txt com as medições e ordena cada grupo: olhos abertos e foco nos rostos. A palavra final é a olho.
uso: escolher.py <medidas.jsonl (partes .0 .1 …)> <saida.json>
"""
import glob, json, sys
import numpy as np
from grupos import ler
M = {}
for a in glob.glob(sys.argv[1] + '.*'):
    for l in open(a):
        d = json.loads(l); M[d['nome']] = d


def nota(d, ref):
    R = d['rostos']
    if not R:
        return d['foco'] / ref
    area = np.array([r['cx'][2] * r['cx'][3] for r in R], float); G = area > area.max() * .25
    pf = sum(r['foco'] * a for r, a, g in zip(R, area, G) if g) / area[G].sum()
    fech = [max(0, min(r['olhos'][:2]) - .45) for r, g in zip(R, G) if g and r['olhos']]
    return pf / ref - 1.2 * sum(fech) + .04 * int(G.sum())


saida = []
for n, F in ler():
    f0 = [np.mean([r['foco'] for r in M[f]['rostos']]) if M[f]['rostos'] else M[f]['foco'] for f in F]
    ref = max(f0) + 1e-6
    o = sorted(((round(float(nota(M[f], ref)), 2), f) for f in F), reverse=True)
    saida.append(dict(n=n, ordem=[f for _, f in o], notas=[x for x, _ in o]))
json.dump(saida, open(sys.argv[2], 'w'))
print(len(saida), 'grupos')
