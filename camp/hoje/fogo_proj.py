"""Projeta o ponto de apoio das letras (mesma conta do blender_hoje_drone.py) em cada quadro do drone.
Gera camp/hoje/fogo_proj.json: u, v (px da placa 1280×720) e escala relativa, para o recorte 9:16 seguir as letras
e para a luz da brasa na grama ser posta no lugar certo. uso: python3 camp/hoje/fogo_proj.py U V WPX PLATE0 NF"""
import json, sys
import numpy as np
U, V, WPX = map(float, sys.argv[1:4]); PLATE0, NF = int(sys.argv[4]), int(sys.argv[5])
d = json.load(open('camp/hoje/track_drone.json')); W, H, FX = d['w'], d['h'], d['fx']; P = d['poses']; pr = P[d['ref']]
Kinv = np.array([[1 / FX, 0, -W / 2 / FX], [0, 1 / FX, -H / 2 / FX], [0, 0, 1]])
dc = Kinv @ [U, V, 1]; dc = np.array([dc[0], -dc[1], -dc[2]])
dw = np.array(pr['rot']) @ dc; C = np.array(pr['loc']); A = C + (-C[2] / dw[2]) * dw
d0 = np.linalg.norm(A - C)
out = []
for f in range(NF):
    R = np.array(P[min(PLATE0 + f, len(P) - 1)]['rot']); L = np.array(P[min(PLATE0 + f, len(P) - 1)]['loc'])
    pc = R.T @ (A - L)
    out.append({'u': W / 2 + FX * pc[0] / (-pc[2]), 'v': H / 2 - FX * pc[1] / (-pc[2]), 's': d0 / np.linalg.norm(A - L)})
json.dump({'U': U, 'V': V, 'WPX': WPX, 'PLATE0': PLATE0, 'band': [560, 1180], 'q': out}, open('camp/hoje/fogo_proj.json', 'w'))
print(out[0], out[-1])
