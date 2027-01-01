"""Fundo para letra de musica (Holyrics): o mesmo ceu da Vigilia, sem nome nem simbolo; centro escuro para a letra branca; estrelas passando. Laco de 96 s sem emenda.
uso: musica.py quadro <s> <png> ... | video <pasta>"""
import sys, os, subprocess, numpy as np, cv2, fundo as F, cena
f32 = np.float32; W, H, FPS = 1920, 1080, 30; xx, yy = F.xx, F.yy; SU = lambda a, p, q: (lambda u: u * u * (3 - 2 * u))(np.clip((a - p) / (q - p), 0, 1))
_r = np.sqrt(((xx - 960) / 860) ** 2 + ((yy - 500) / 360) ** 2); CENTRO = (.50 + .50 * SU(_r, .45, 1.15)).astype(f32)                    # area da letra mais escura
F.VP[:] = 1.; F.OCU = (np.clip((F.MON - .06) / .94, 0, 1) * (.42 + .58 * SU(_r, .5, 1.1))).astype(f32); _e = np.clip(np.minimum(np.minimum(xx, W - 1 - xx) / 190, np.minimum(yy, H - 1 - yy) / 120), 0, 1); F.OCU *= (np.clip(1.25 - np.sqrt(((xx - 960) / 960) ** 2 + ((yy - 540) / 560) ** 2), 0, 1) ** .6 * _e).astype(f32)
_d = np.sqrt(((xx - 960) / 930) ** 2 + ((yy - 535) / 540) ** 2); _n = cv2.resize(cv2.GaussianBlur(np.random.default_rng(6).normal(0, 1, (68, 120)).astype(f32), (0, 0), 9), (W, H), interpolation=cv2.INTER_CUBIC); _u = np.clip(1 - _d * (1 + .05 * np.clip(_n / _n.std(), -1.2, 1.2)), 0, 1); MASC = (np.clip(_u * 1.55, 0, 1) ** 2.2 * _e * _e * (3 - 2 * _e)).astype(f32)      # degrade longo ate o preto, sem contorno
def base(t): o = cena.fundo(t, .9, .74, 0.); o = o * (1.25 - .62 * SU(yy, 520, 800))[..., None] * (CENTRO * MASC)[..., None] * 1.0; q = np.clip(o, 0, 1) ** (1 / 2.2) * 255; return np.clip(q + cena._dz * (q > .6) + .5, 0, 255).astype(np.uint8)
def quadro(t, b=None): return F.estrelas((base(t % 24) if b is None else b).copy(), t)
def _bs(a): P, i = a; f = f'{P}/m{i:03d}.png'; os.path.exists(f) or cv2.imwrite(f, base(i / FPS)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])
def _pd(a):
    P, k = a; ff = F._ff(f'{P}/p{k:02d}.mp4')
    for i in range(180 * k, 180 * k + 180): ff.stdin.write(quadro(i / FPS, cv2.imread(f'{P}/m{i % 720:03d}.png')[..., ::-1]).tobytes())
    ff.stdin.close(); ff.wait()
if __name__ == '__main__':
    if sys.argv[1] == 'quadro':
        for s, n in zip(sys.argv[2::2], sys.argv[3::2]): cv2.imwrite(n, quadro(float(s))[..., ::-1])
    else:
        from multiprocessing import Pool
        P = sys.argv[2]; os.makedirs(P, exist_ok=True)
        with Pool(4) as po: po.map(_bs, [(P, i) for i in range(720)], chunksize=6); print('base', flush=True); po.map(_pd, [(P, k) for k in range(16)], chunksize=1)
        open(f'{P}/l.txt', 'w').write(''.join(f"file 'p{k:02d}.mp4'\n" for k in range(16))); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{P}/l.txt', '-c', 'copy', '-movflags', '+faststart', f'{P}/musica.mp4'], check=True); print('MUSICAOK')
