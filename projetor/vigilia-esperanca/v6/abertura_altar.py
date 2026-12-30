"""Abertura SOBRIA, para o altar (9 s, 60 qps): a estrela acende devagar, uma linha fina de ouro escreve o nome, a luz dela preenche as letras de cima para baixo
e o dia nasce atras do povo. Sem raio, sem tremor, sem clarao, sem falha: nada muda de repente.   uso: abertura_altar.py quadro <s> <png> ... | video <mp4>"""
import sys, subprocess, numpy as np, cv2
import abertura as ab, cena
from abertura import S, G, W, H, FPS, DUR, f32, C, A, LG, ru2, fios
OURO = f32([1, .64, .24]); xx, yy = np.meshgrid(np.arange(W, dtype=f32), np.arange(H, dtype=f32)); RS = np.hypot((xx - cena.CX) * .80, yy - cena.CY)
SU = lambda t, a, b: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(float(np.clip((t - a) / (b - a), 0, 1)))                        # entrada e saida bem macias
for c in C: d = float(np.hypot(*(c['p'][0] - ab.PAV))); alto = c['p'][:, 1].mean() < 480; c['a0'] = (2.1 if alto else 2.9) + d / 950; c['du'] = min(1.0 + c['per'] / 1500, 1.9)
def linha(t):
    b = np.zeros((H, W), f32)
    for q, c in enumerate(C):
        u = (t - c['a0']) / c['du']
        if u <= 0: continue
        u = min(u, 1.); u = u * (2 - u); p, n = c['p'], len(c['p']); m = int(u * n / 2); L = c['per'] / n
        for sg in (1, -1):
            k = np.arange(0, m + 1, 2)
            if len(k) < 3: continue
            ix = (sg * k) % n; ate = (m - k) * L; v = .50 + .14 * ru2(k * L + q * 517, t * .8, 110) + 1.0 * np.exp(-ate / 70.) * (1 - SU(t, c['a0'] + c['du'] - .3, c['a0'] + c['du'] + .5)); fios(b, p[ix], np.clip(v, .2, 1.5), 2)
    return b
def quadro(t):
    km = SU(t, 6.2, 8.7); tc = (t - DUR) % 24; mx = lambda m: cena.mistura(m, km); o = cena.LOGO * SU(t, 7.0, 8.4)
    frente = 60 + 1150 * SU(t, 4.0, 7.0); a = np.clip((frente - RS) / 260, 0, 1) if t > 3.9 else np.zeros((H, W), f32); a = (a * a * (3 - 2 * a)).astype(f32); Aa = (A * a)[..., None]; o = o * (1 - Aa) + cena.letras(tc) * Aa      # a luz da estrela desce e preenche
    if t > 4.0:
        k = SU(t, 4.2, 5.8) * (1 - SU(t, 6.4, 8.6)) * .30
        if k > .002: T = cena.letras(tc) * Aa; o = o + (G(T, 26) * .7 + G(T, 80) * .5) * k * mx(cena.VPT)
    if t > 2.0:
        b = linha(t) * (1 - a * .96)
        if b.max() > .01: X = b[..., None] * OURO * 1.05 + (G(b, 3) * .9 + G(b, 11) * .8 + G(b, 38) * .7)[..., None] * f32([1, .50, .14]); o = o + X
    lz = .55 * SU(t, .9, 3.6) + .45 * SU(t, 4.6, 7.4); vd = SU(t, 4.8, 8.8)
    if lz > .002: m = np.maximum(A * a, LG * SU(t, 7.0, 8.4))[..., None]; o = o + cena.fundo(tc, lz, vd, km) * (1 - m)
    o = cena.estrela(o, tc, SU(t, .25, 2.6), A * a)
    e = 1 + .035 * (1 - SU(t, 1.0, 8.8))
    if e > 1.0003: o = cv2.warpAffine(o, f32([[e, 0, 960 * (1 - e)], [0, e, 545 * (1 - e)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if t < 8.4: mm = 1 - SU(t, 7.0, 8.4); p = o.max(2, keepdims=True); q = np.where(p > .8, .8 + .2 * (1 - np.exp(-(p - .8) / .5)), p); o = o * (1 - mm) + o * q / np.maximum(p, 1e-4) * mm
    return cena.fecha(o, SU(t, 7.0, 8.4), km)
def _b(i): return quadro(i / FPS).tobytes()
if __name__ == '__main__':
    v = [x for x in sys.argv[1:] if x]
    if v[0] == 'quadro':
        for t, n in zip(v[1::2], v[2::2]): cv2.imwrite(n, quadro(float(t))[..., ::-1])
    else:
        from multiprocessing import Pool
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-g', '240', '-video_track_timescale', '15360', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', v[1]], stdin=subprocess.PIPE)
        with Pool(4) as p:
            for i, b in enumerate(p.imap(_b, range(int(DUR * FPS)), chunksize=4)):
                ff.stdin.write(b)
                if i % 60 == 0: print(i, flush=True)
        ff.stdin.close(); ff.wait(); print('ok')
