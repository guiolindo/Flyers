"""As fotos dela sozinha (jardim, deck, sinuca): cada uma com ajuste proprio em retratos.json. Nao muda corpo, rosto nem roupa.
uso: retrato.py <originais> <mascaras> <saida> <album.json> <lado_max|0> nomes...
retratos.json: {foto: {limpa: [[x,y,rx,ry,dx,dy]] copia parede de (x+dx,y+dy) por cima da marca, visual: {ajustes do visual.py},
  luz: [[x,y,rx,ry,ev]], pele: 0..1, final: {ajustes do acabamento.py}, sombra: [[x,y,rx,ry,ev]], tapa: [[contorno],dx,dy], corte: [x0,y0,x1,y1]}}   coordenadas em 1800"""
import json, os, sys, cv2, numpy as np
from PIL import Image, ImageOps
from visual import visual, grava
from acabamento import acaba, r_
AQ = os.path.dirname(os.path.abspath(__file__))


def limpa(im, L, k):
    for x, y, rx, ry, dx, dy in L:
        X, Y, a, b, u, v = [int(t * k) for t in (x, y, rx, ry, dx, dy)]; H, W = im.shape[:2]
        x0, x1, y0, y1 = max(1, X - a), min(W - 1, X + a), max(1, Y - b), min(H - 1, Y + b)
        src = im[y0 + v:y1 + v, x0 + u:x1 + u].copy(); ms = np.zeros(src.shape[:2], np.uint8)
        cv2.ellipse(ms, (X - x0, Y - y0), (int(a * .93), int(b * .93)), 0, 0, 360, 255, -1); ms[[0, -1]] = 0; ms[:, [0, -1]] = 0
        ys, xs = np.where(ms); c = (x0 + (xs.min() + xs.max()) // 2, y0 + (ys.min() + ys.max()) // 2)
        im = cv2.seamlessClone(src, im, ms, (int(c[0]), int(c[1])), cv2.NORMAL_CLONE)
    return im


def pele(x, m, f):
    """pele alaranjada pelo flash volta ao tom natural: segura o excesso de cor e aproxima o tom, sem clarear nem alisar"""
    lab = cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_RGB2LAB); a, b = lab[..., 1], lab[..., 2]; c = np.hypot(a, b); h = np.degrees(np.arctan2(b, a))
    w = r_(h, 32, 42) * (1 - r_(h, 74, 82)) * r_(c, 12, 20) * m; w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), max(1, max(x.shape) / 1200)) * f
    c2 = np.where(c > 27, 27 + (c - 27) * .45, c); h2 = h + (58 - h) * .35; c = c + (c2 - c) * w; h = np.radians(h + (h2 - h) * w)
    lab[..., 1], lab[..., 2] = c * np.cos(h), c * np.sin(h)
    return (np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB), 0, 1) * 255 + .5).astype(np.uint8)


if __name__ == '__main__':
    e, mm, sd, j, lado, *so = sys.argv[1:]; R = json.load(open(f'{AQ}/retratos.json')); A = json.load(open(j)); os.makedirs(sd, exist_ok=True)
    for n in so or R:
        o = R[n]; i = ImageOps.exif_transpose(Image.open(f'{e}/{n}')).convert('RGB')
        if int(lado): i.thumbnail((int(lado),) * 2, Image.LANCZOS)
        im = np.ascontiguousarray(np.asarray(i)); H, W = im.shape[:2]; k = max(H, W) / 1800; m = np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L'))
        for pol, dx, dy in o.get('tapa', []):            # objeto encostado nela: fundo vizinho por cima, so dentro do contorno
            w = np.zeros((H, W), np.uint8); cv2.fillPoly(w, [np.int32(np.array(pol) * k)], 255); w = cv2.GaussianBlur(w, (0, 0), .5 * k)
            f = w[..., None] / 255.; im = (im * (1 - f) + np.roll(im, (-int(dy * k), -int(dx * k)), (0, 1)) * f + .5).astype(np.uint8); im = np.ascontiguousarray(im)
            m = (m * (1 - cv2.resize(w, m.shape[::-1]) / 255.)).astype(np.uint8)
        im = limpa(im, o.get('limpa', []), k); v = {**({} if o.get('zera') else A[n]), **o.get('visual', {})}; c = v.pop('corte', None); c = o.get('corte', c)
        x = visual(im, m, **{'pasta': e, **v}); M = cv2.resize(m, (W, H)).astype(np.float32) / 255
        for a, b, p, q, ev in o.get('sombra', []):       # escurece um canto do fundo, sem tocar nela
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / k
            x = (x * 2 ** (ev / 2.2 * (1 - M) * np.exp(-(((xx - a) / p) ** 2 + ((yy - b) / q) ** 2)))[..., None] + .5).astype(np.uint8)
        if o.get('luz'):
            f = x.astype(np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / k
            for a, b, p, q, ev in o['luz']: f = np.clip(f, 0, 1) * 2 ** (ev / 2.2 * M * np.exp(-(((xx - a) / p) ** 2 + ((yy - b) / q) ** 2)))[..., None]
            f = np.where(f > .85, .85 + .15 * (1 - np.exp(-(f - .85) / .15)), f); x = (np.clip(f, 0, 1) * 255 + .5).astype(np.uint8)
        if o.get('final') is not None: x = acaba(x, m, **{'corte': 0, **o['final']})[0]
        x = pele(x, M, o.get('pele', .8))
        if c: a, b, p, q = [int(t * k) for t in c]; x = x[b:q, a:p]
        grava(x, f'{e}/{n}', f'{sd}/{n}'); print(n, flush=True)
