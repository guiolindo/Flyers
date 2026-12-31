"""Os 10 minutos, mesmo visual de minutos.py, com motor rapido: por segundo, 8 quadros-chave (o resto e fusao), metal por tabela, aro reaproveitado, ceu 2x por segundo.
uso: rapido.py quadro <indice do quadro 0..17699> <png> ... | rapido.py video <pasta>   (4 processos, pedacos de 30 s, retoma)"""
import sys, os, subprocess; ARGR = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np, cv2, minutos as mi
p, cena, v, S, f32 = mi.p, mi.cena, mi.v, mi.S, np.float32; W, H = 1920, 1080; cv2.setNumThreads(1)
FA = list(cena.FA[:70]); GR = cena.GR; cena.FA = []; CH = (0, 1, 2, 3, 4, 8, 15, 29); FPS = 30
# ---- metal por tabela, so nos pixels que existem
_q = np.linspace(0, 3, 12289)[:-1]; TI = p.tiras((_q / .80).astype(np.float64), np.zeros_like(_q), 0.).astype(f32); _l = np.linspace(-.2, 1.6, 4096); OU = np.stack([np.interp(_l, p._OU[0], [c[k] for c in p._OU[1]]) for k in range(3)], 1).astype(f32)
def prepara(m, rel):
    ix = np.flatnonzero(m.ravel() > .002); g = lambda a: np.broadcast_to(a, (H, W)).ravel()[ix].astype(f32); nx, ny, d = (g(a) for a in rel); u = g(p._SX + p._WX) - nx * 1.25; w = g(p._SY + p._WY) - ny * 1.25; lx, ly = p.CX - g(p.xx), p.CY - g(p.yy); q = np.clip(-(nx * lx + ny * ly) / (np.hypot(lx, ly) + 1), 0, 1); fio = np.exp(-((d - 1.4) / 1.1) ** 2)
    return ix, m.ravel()[ix][:, None].astype(f32), u * .80 + w * .62, w * .26, 1 + g(p.GRAO) * .03, ((q * .45 + fio * .22)[:, None] * f32([1, .86, .56])).astype(f32)
def metal(P, tempo, forca=1.): ix, a, q, w, gr, ex = P; l = (TI[((q - tempo) * 4096).astype(np.int64) % 12288] - w) * gr; o = OU[np.clip((l + .2) * (4095 / 1.8), 0, 4095).astype(np.int32)] + ex; return cv2.pow(np.clip(o, 0, 1.12), 2.2) * forca
_an = {}
def aro(i):
    j = min(i, 4)
    if j not in _an: f = (j + .5) / FPS; ro, rel, fin = mi.aro(float(S(f, 0, .14)) if j < 4 else 1.); _an[j] = (prepara(ro[..., 0], rel), fin.astype(f32))
    return _an[j]
_bd = np.exp(-((v.RAD - v.R - 24) / 2.2) ** 2); BI = np.flatnonzero(_bd.ravel() > .002); BB, BA = _bd.ravel()[BI], v.ANG.ravel()[BI]; K = ((mi.BASE * .62)[..., None] * (1 - mi.LA)).astype(f32); KF = np.broadcast_to(K, (H, W, 1)).reshape(-1, 1); LG = cena.LOGO.astype(f32); LA1 = (1 - mi.LA).astype(f32)
_ce = {}
def ceu(k):
    """ceu no meio-segundo k"""
    if k not in _ce:
        if len(_ce) > 3: _ce.pop(min(_ce))
        r = 600 - k * .5; pr = float(np.clip(1 - r / 600, 0, 1)); _ce[k] = (cena.fundo((-r) % 24, .81 + .2 * pr, .04 + .58 * pr ** 1.2) * LA1 + LG).astype(f32)
    return _ce[k]
X0, X1, Y1 = 20, 1900, 640; _s = np.s_[:Y1, X0:X1]; ST, SO, HA_, MI_ = (np.ascontiguousarray(a[_s]).astype(f32) for a in (cena._st, cena._SOL, cena._HA, cena._MI))
def estrela(o, t, f):
    return
    e = f * (1 + .030 * cena.s_(t, 7) + .020 * cena.s_(t, 17, 1.)); cx = cena.CX - X0; M = f32([[e, 0, cx * (1 - e)], [0, e, cena.CY * (1 - e)]]); w = lambda a: cv2.warpAffine(a, M, (X1 - X0, Y1)); vv = min(1., f * 1.6) * (1 + .07 * cena.s_(t, 9, 2.) + .05 * cena.s_(t, 23)); m = w(ST)[..., None] * min(1., f * 3); r = o[_s]; r[:] = (r + w(HA_) * vv) * (1 - m) + w(SO) * m + w(MI_)[..., None] * vv
BOR = np.maximum(cena.mistura(cena.BORDA, 1.), cena._L).astype(f32); DZ = cena._dz.astype(f32) + .5
_nu = {}
def num(s):
    if s not in _nu:
        _nu.clear(); m, sm, rel = mi._num(s); dx = -(p.CEL + p.GAP) / 2 if s < 600 else 0; e, ce, be = mi.fixo(('e', dx), np.maximum(p.estrelinha(960 + dx, p.BD - p.HD * .70, 32, 8), p.estrelinha(960 + dx, p.BD - p.HD * .28, 32, 8))); tx, ct, _ = mi.fixo('tx', np.maximum(p.FALTAM, p.PARA))
        M = m[..., None]; ob = 1 - np.clip(np.maximum(np.maximum(m, tx[..., 0]), np.maximum(e[..., 0], _an[4][1].max(2) > 0)), 0, 1); _nu[s] = dict(P=prepara(m, rel), sm=(1 - .80 * sm)[..., None].astype(f32), mul=((1 - e) * (1 - M) * (1 - tx)).astype(f32), som=((ce * e * 1.1 + be * .5) * (1 - M) * (1 - tx) + ct * tx).astype(f32), be=(be * .8 * (1 - M) * (1 - tx)).astype(f32), hl=((1 - .9 * M) * (1 - tx)).astype(f32), ob=(ob * (1 - .75 * sm)).astype(f32))
    return _nu[s]
def chave(seg, i):
    """seg = segundos ja passados (0..589), i = quadro dentro do segundo"""
    f = (i + .5) / FPS; r = 600 - seg - f; s = 600 - seg; t = (-r) % 24; tempo = -r * .055 - .22 * np.exp(-f * 4); pu = float(np.exp(-f * 5) * S(f, 0, .05)); x = (seg + f) * 2; k = int(x); x -= k; o = cv2.addWeighted(ceu(k), 1 - x, ceu(k + 1), x, 0)
    P, fin = aro(i); O = o.reshape(-1, 3); o += fin * K; ix, a = P[0], P[1] * KF[P[0]]; O[ix] = O[ix] * (1 - a) + metal(P, tempo) * a; g = ((60 - (s % 60 or 60)) + S(f, 0, .14)) * 6.; dg = (g - BA) % 360; O[BI] += (BB * np.where(BA <= g, .30 + 1.6 * np.exp(-dg / 40.), 0.))[:, None] * v.OURO * KF[BI]
    n = num(s); o *= n['sm']; o *= n['mul']; o += n['som']; o += n['be'] * pu; ix, a = n['P'][0], n['P'][1]; c = metal(n['P'], tempo, 1.05) * a; T = np.zeros((H * W, 3), f32); T[ix] = c; O = o.reshape(-1, 3); O[ix] += c * (1 + .16 * pu); b = cv2.resize(T.reshape(H, W, 3), (W // 10, H // 10), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(b, (0, 0), 3); o += cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR) * f32([1, .7, .36]) * (.10 + .30 * pu) * n['hl']
    estrela(o, t, 1 + .10 * pu); O = o.reshape(-1, 3); hi = np.flatnonzero(o.max(2).ravel() > .8); O[hi] = v.tom(O[hi][None])[0]; q = cv2.pow(np.clip(o * BOR, 0, 1), 1 / 2.2) * 255; q += DZ; return np.clip(q, 0, 255).astype(np.uint8)
VP = cena.VPT[..., 0]
def brasas(q, seg, i, ob):
    """as fagulhas do fundo andam em todo quadro"""
    r = 600 - seg - (i + .5) / FPS; t = (-r) % 24; vida = .04 + .58 * float(np.clip(1 - r / 600, 0, 1)) ** 1.2
    for n_, (x, u, n, dx_, ra, br, ph, tw) in enumerate(FA):
        w = (u + n * t / cena.T) % 1; am = br * .7 * vida * np.sin(np.pi * w) ** .6 * (.75 + .45 * cena.s_(t, tw, ph))
        if w * 1.2 >= .75 or am < .004: continue
        X, Y = x + dx_ * w + 16 * np.sin(w * 9 + ph), 1110 - 1140 * w; ix, iy = int(X), int(Y); rr = 14
        if not (rr < ix < W - rr - 1 and rr < iy < H - rr - 1): continue
        s = max(ra * .42, .62) * 2; d = np.arange(-rr, rr + 1); gx, gy = d - (X - ix), d - (Y - iy); g = np.exp(-gy * gy / (2 * s * s))[:, None] * np.exp(-gx * gx / (2 * s * s))[None] + .10 * np.exp(-gy * gy / 56.)[:, None] * np.exp(-gx * gx / 56.)[None]; sl = np.s_[iy - rr:iy + rr + 1, ix - rr:ix + rr + 1]; b = q[sl].astype(f32) / 255
        q[sl] = np.clip((b ** 2.2 + (g * ob[sl] * VP[sl] * am)[..., None] * f32([1, .60, .22])) ** (1 / 2.2) * 255 + .5, 0, 255)
    return q
def segundo(seg):
    Kf = [chave(seg, i) for i in CH]; ob = num(600 - seg)['ob']
    for i in range(FPS):
        j = max(k for k in range(len(CH)) if CH[k] <= i); q = Kf[j].copy() if CH[j] == i else cv2.addWeighted(Kf[j], 1 - (i - CH[j]) / (CH[j + 1] - CH[j]), Kf[j + 1], (i - CH[j]) / (CH[j + 1] - CH[j]), 0); yield brasas(q, seg, i, ob)
def pedaco(a):
    P, n = a; sai = f'{P}/r{n:02d}.mp4'
    if os.path.exists(sai): return n
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,fps=60', '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '1', '-crf', '18', '-g', '120', '-video_track_timescale', '15360', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-f', 'mp4', sai + '.tmp'], stdin=subprocess.PIPE)
    for seg in range(n * 30, min(n * 30 + 30, 590)):
        for q in segundo(seg): ff.stdin.write(q.tobytes())
    ff.stdin.close(); ff.wait(); os.rename(sai + '.tmp', sai); print('feito', n, flush=True); return n
aro(4)
if __name__ == '__main__':
    if ARGR[0] == 'quadro':
        for n, a in zip(ARGR[1::2], ARGR[2::2]):
            for i, q in enumerate(segundo(int(n) // 30)):
                if i == int(n) % 30: cv2.imwrite(a, q[..., ::-1])
    else:
        from multiprocessing import Pool
        os.makedirs(ARGR[1], exist_ok=True)
        with Pool(4) as po: list(po.imap_unordered(pedaco, [(ARGR[1], n) for n in range(20)], chunksize=1))
        print('MINUTOSOK')
