"""Olho vermelho do flash: acha a pupila (YuNet) e so mexe no que esta mais vermelho que a pele da propria pessoa.
O achado automatico erra muito (palpebra, bochecha): so aplica os olhos conferidos a mao em olhos.json {foto: [indices]}; "ver" = mostra tudo na prova.
uso: olhos.py <entrada> <saida> <prova.jpg> [ver] [nomes...]"""
import cv2, glob, json, os, sys, numpy as np, piexif
from PIL import Image
from multiprocessing import Pool
cv2.setNumThreads(1); OK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'olhos.json'))); VER = 'ver' in sys.argv; r_ = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)


def um(a):
    f, sd = a; src = Image.open(f); im = np.asarray(src.convert('RGB')); h, w = im.shape[:2]; q = 1400 / max(h, w); p = cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA)[..., ::-1]
    r = cv2.FaceDetectorYN.create(os.path.expanduser('~/.cache/modelos/yunet.onnx'), '', (p.shape[1], p.shape[0]), .75).detect(np.ascontiguousarray(p))[1]; s = None; P = []; ach = -1; pode = OK.get(os.path.basename(f)[:-4][-4:], [])
    for b in (r if r is not None else []):
        b = b / q; L = b[2]
        if L * q < 20: continue
        fx = cv2.cvtColor(im[int(max(0, b[1] + b[3] * .25)):int(b[1] + b[3] * .85), int(max(0, b[0] + L * .2)):int(b[0] + L * .8)], cv2.COLOR_RGB2YCrCb).reshape(-1, 3)
        if len(fx) < 50: continue
        cr = np.median(fx[:, 1])
        if not 134 < cr < 172: continue                                  # rosto banhado de luz colorida: nao decide aqui
        for ex, ey in ((b[4], b[5]), (b[6], b[7])):
            R = max(6, L * .11); x0, y0, x1, y1 = [int(v) for v in (max(0, ex - R), max(0, ey - R), min(w, ex + R), min(h, ey + R))]; c = im[y0:y1, x0:x1].astype(np.float32)
            if min(c.shape[:2]) < 6: continue
            yc = cv2.cvtColor(c / 255, cv2.COLOR_RGB2YCrCb); yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.hypot(xx - ex, yy - ey) / L
            v = r_(yc[..., 1] * 255 - cr, 5, 12) * (1 - r_(d, .055, .085)) * r_(c[..., 0], 45, 75)
            n, lab, st, ct = cv2.connectedComponentsWithStats((v > .4).astype(np.uint8)); ok = np.zeros(v.shape, np.uint8)
            for i in range(1, n):
                A = st[i, 4] / L ** 2; bw, bh = st[i, 2], st[i, 3]
                if 2.5e-4 < A < 5e-3 and .45 < bw / bh < 2.2 and st[i, 4] / (bw * bh) > .5: ok |= (lab == i).astype(np.uint8)
            if not ok.any(): continue
            ach += 1
            if not VER and ach not in pode: continue
            g = max(1., L * .006); mk = np.clip(cv2.GaussianBlur(cv2.dilate(ok, np.ones((3, 3), np.uint8), iterations=max(1, int(g))).astype(np.float32), (0, 0), g), 0, 1)[..., None]
            if s is None: s = im.astype(np.float32)
            e = np.minimum(c[..., 1], c[..., 2])[..., None]; br = r_(e, 150, 200)      # o brilhinho branco do olho fica
            novo = (e * .62) * np.float32([1.22, 1, .84]) * (1 - br) + c * br; s[y0:y1, x0:x1] = s[y0:y1, x0:x1] * (1 - mk) + novo * mk; P.append((ex, ey, L))
    if s is None: return f, []
    o = (np.clip(s, 0, 255) + .5).astype(np.uint8); k = dict(quality=97, subsampling=0); ex = src.info.get('exif'); icc = src.info.get('icc_profile')
    if ex: k['exif'] = ex
    if icc: k['icc_profile'] = icc
    Image.fromarray(o).save(f'{sd}/{os.path.basename(f)}', **k); pr = []
    for x, y, L in P:
        t = int(max(20, L * .2)); pd = lambda z: cv2.resize(cv2.copyMakeBorder(z, t, t, t, t, cv2.BORDER_CONSTANT)[int(y):int(y) + 2 * t, int(x):int(x) + 2 * t], (150, 150)); a = np.hstack([pd(im), pd(o)]); cv2.putText(a, f[-8:-4], (3, 14), 0, .45, (255, 255, 0), 1); pr.append(a)
    return f, pr


if __name__ == '__main__':
    e, sd, pv, *so = [a for a in sys.argv[1:] if a != 'ver']; os.makedirs(sd, exist_ok=True); T = []; N = []
    with Pool(3) as P:
        for f, pr in P.imap(um, [(f, sd) for f in sorted(glob.glob(e + '/*.JPG')) if (os.path.basename(f) in so if so else VER or os.path.basename(f)[:-4][-4:] in OK)]):
            if pr: N.append(os.path.basename(f)[-8:-4]); T += pr
    print(len(N), 'fotos,', len(T), 'olhos:', *N)
    while len(T) % 6 or not T: T.append(np.zeros((150, 300, 3), np.uint8))
    Image.fromarray(np.vstack([np.hstack(T[i:i + 6]) for i in range(0, len(T), 6)])).save(pv, quality=90)
