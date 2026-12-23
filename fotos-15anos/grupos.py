"""Lê grupos.txt → lista de (quantas, [nomes de arquivo]). Uso como módulo ou: grupos.py <lista.json> (confere)."""
import os, sys, json


def nome(t):
    return f'DSCN{int(t[1:]):04d}.JPG' if t[0] == 'D' else f'IMG_{t}.JPG'


def ler():
    G = []
    for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grupos.txt')):
        if l.startswith('#'):
            continue
        for tok in l.split():
            n, fs = tok.split(':')
            F = []
            for p in fs.split(','):
                if '-' in p:
                    a, b = p.split('-')
                    pre = 'D' if a[0] == 'D' else ''
                    F += [nome(f'{pre}{i}') for i in range(int(a.lstrip('D')), int(b.lstrip('D')) + 1)]
                else:
                    F.append(nome(p))
            G.append((int(n), F))
    return G


if __name__ == '__main__':
    L = json.load(open(sys.argv[1])); L = L if isinstance(L, list) else L['arquivos']
    N = {f['nome']: f for f in L if f['album'] == '0Marianna' and f['tipo'].startswith('image')}
    G = ler(); T = [x for _, g in G for x in g]
    print(len(G), 'grupos', sum(n for n, _ in G), 'escolhas', len(T), 'candidatas', round(sum(N[x]['bytes'] for x in T) / 1e9, 2), 'GB')
    print('repetidas', len(T) - len(set(T)), 'fora:', ' '.join(sorted(x[4:-4] for x in N if x not in T and x >= 'IMG_6702')))
