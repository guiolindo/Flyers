"""Tira mancha de luz do DJ do rosto: leva so a COR da mancha para a da pele limpa da mesma pessoa (a luz e a textura ficam).
manchas.json: {foto: [[rosto, x,y,rx,ry, refx,refy, forca], ...]}  coordenadas 0..1 no quadro do rosto (o mesmo quadro de rv.py)
uso: manchas.py <entrada> <saida> <prova.jpg> [fotos...]"""
import cv2, glob, json, os, sys, numpy as np
from PIL import Image
r_ = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'manchas.json')))
e, sd, pv, *so = sys.argv[1:]; os.makedirs(sd, exist_ok=True); T = []
for n in so or J:
    f = glob.glob(f'{e}/*{n}.JPG')[0]; src = Image.open(f); im = np.asarray(src.convert('RGB')); h, w = im.shape[:2]; q = 1100 / max(h, w)
    p = np.ascontiguousarray(cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA)[..., ::-1]); r = cv2.FaceDetectorYN.create(os.path.expanduser('~/.cache/modelos/yunet.onnx'), '', (p.shape[1], p.shape[0]), .7).detect(p)[1]
    r = sorted(r, key=lambda b: -b[2] * b[3]); s = im.astype(np.float32) / 255; F = set()
    for i, x, y, rx, ry, qx, qy, fo in J[n]:
        b = r[i]; S = int(max(b[2], b[3]) / q * .72); S = min(max(S, 120), h // 2, w // 2); x0 = int(max(0, min(w - 2 * S, (b[0] + b[2] / 2) / q - S))); y0 = int(max(0, min(h - 2 * S, (b[1] + b[3] / 2) / q - S))); F.add((x0, y0, S))
        c = s[y0:y0 + 2 * S, x0:x0 + 2 * S]; L = 2 * S; yc = cv2.cvtColor(c, cv2.COLOR_RGB2YCrCb); yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]].astype(np.float32) / L
        t = max(3, int(.03 * L)); a, d = int(qy * L), int(qx * L); ref = np.median(yc[a - t:a + t, d - t:d + t].reshape(-1, 3), 0)
        alvo = (ref[1:] - .5) * np.clip(yc[..., :1] / ref[0], .2, 1.15) ** .8 + .5
        lg = cv2.GaussianBlur(np.hypot(*(yc[..., 1:] - alvo).transpose(2, 0, 1)), (0, 0), .006 * L)
        m = fo * r_(lg, .018, .05) * (1 - r_(np.hypot((xx - x) / rx, (yy - y) / ry), .75, 1.15)) * r_(yc[..., 0], .07, .18); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .008 * L)[..., None]
        yc[..., 1:] += (alvo - yc[..., 1:]) * m; s[y0:y0 + 2 * S, x0:x0 + 2 * S] = np.clip(cv2.cvtColor(yc.astype(np.float32), cv2.COLOR_YCrCb2RGB), 0, 1)
    o = (s * 255 + .5).astype(np.uint8); k = dict(quality=97, subsampling=0)
    for c in ('exif', 'icc_profile'):
        if src.info.get(c): k[c] = src.info[c]
    Image.fromarray(o).save(f'{sd}/{os.path.basename(f)}', **k)
    for x0, y0, S in F:
        a = np.hstack([cv2.resize(z[y0:y0 + 2 * S, x0:x0 + 2 * S], (300, 300), interpolation=cv2.INTER_AREA) for z in (im, o)]); cv2.putText(a, n, (4, 18), 0, .55, (255, 255, 0), 2); T.append(a)
while len(T) % 3: T.append(np.zeros((300, 600, 3), np.uint8))
Image.fromarray(np.vstack([np.hstack(T[i:i + 3]) for i in range(0, len(T), 3)])).save(pv, quality=90)
