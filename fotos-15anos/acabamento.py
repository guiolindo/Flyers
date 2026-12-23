"""Segunda etapa (acabamento), por cima da foto ja revelada e limpa: luz nas pessoas, parede sem amarelo, volume e enquadramento.
Sem recorte: toda mascara e larga e macia, para nunca aparecer sombra em volta da cabeca.
uso: acabamento.py <entrada> <mascaras> <saida> <ajustes.json> [lado_max] [nomes...]   (lado_max 0 = tamanho cheio)
ajustes por foto (tudo opcional): rosto (claridade alvo do rosto, L 0..100), fundo (EV longe das pessoas), parede (0..1 tira o amarelo), tom (EV so da parede, pela cor dela), volume, cor, sombra (abre os pretos), pele (tira o vermelho do flash), corte ('auto' | 0 | [x0,y0,x1,y1] em 0..1)"""
import json, os, sys, cv2, numpy as np
from PIL import Image
from visual import grava, bl
cv2.setNumThreads(2)
PAD = dict(rosto=66, fundo=-.30, parede=.50, tom=-.55, volume=.12, cor=.08, sombra=.10, pele=.6, corte=0, minimo=.84)
r_ = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
B = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)


def rostos(p):
    d = cv2.FaceDetectorYN.create(os.path.expanduser('~/.cache/modelos/yunet.onnx'), '', (p.shape[1], p.shape[0]), .75).detect(p[..., ::-1].copy())[1]
    return [] if d is None else [q[:4] for q in d]


def enquadra(m, fs, W, H, mi):
    """corte na mesma proporcao, so onde sobra espaco; quem esta na foto continua na foto"""
    if not fs: return None
    M = (m > .5); ys, xs = np.where(M)
    if len(xs) < 500: return None
    h, w = m.shape; a0, a1 = np.percentile(xs, [.3, 99.7]) / w; b0, b1 = np.percentile(ys, [.3, 99.7]) / h
    for x, y, u, v in fs: a0, a1, b0, b1 = min(a0, (x - .7 * u) / w), max(a1, (x + 1.7 * u) / w), min(b0, (y - .9 * v) / h), max(b1, (y + 1.6 * v) / h)
    a0, a1, b0, b1 = max(0, a0 - .035), min(1, a1 + .035), max(0, b0 - .07), min(1, b1 + .025)
    t = max(a1 - a0, b1 - b0, mi)
    if t > .955: return None
    x = np.clip((a0 + a1) / 2 - t / 2, 0, 1 - t); y = np.clip(b0 - max(0, t - (b1 - b0)) * .55, 0, 1 - t)   # a folga maior fica em cima; o pe nao e cortado
    if b1 > .97: y = 1 - t
    return [float(x), float(y), float(x + t), float(y + t)]


def acaba(im, m, **o):
    o = {**PAD, **o}; H, W = im.shape[:2]; k = max(H, W) / 900; w, h = int(W / k), int(H / k)
    p = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; fs = rostos(p)
    lab = cv2.cvtColor(p.astype(np.float32) / 255, cv2.COLOR_RGB2LAB); L = lab[..., 0]
    up = lambda a: cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    # luz: mapa de EV largo. rosto sobe ate o alvo (limitado), longe das pessoas desce
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); ev = np.zeros((h, w), np.float32); soma = np.full((h, w), 1e-3, np.float32); reg = np.zeros((h, w), np.float32)
    for x, y, u, v in fs:
        c = L[max(0, int(y + .25 * v)):int(y + .8 * v), max(0, int(x + .22 * u)):int(x + .78 * u)]
        if not c.size: continue
        l = float(np.percentile(c, 60)); g = float(np.clip((o['rosto'] - l) / 26, -.10, .30))
        d = np.exp(-(((xx - x - u / 2) / (u * 1.5)) ** 2 + ((yy - y - v * .8) / (v * 2.0)) ** 2)); ev += g * d; soma += d
        reg = np.maximum(reg, np.exp(-(((xx - x - u / 2) / (u * 1.1)) ** 2 + ((yy - y - v / 2) / (v * 1.1)) ** 2) ** 2))
    ev = ev / np.maximum(soma, 1)
    gente = np.maximum(m, reg); perto = np.clip(B(gente, 110) * 1.5, 0, 1)   # queda de luz bem larga
    d = np.hypot((xx - w / 2) / (w * .6), (yy - h * .5) / (h * .62)); esc = float(r_(np.median(L[perto < .4]) if (perto < .4).sum() > 500 else 0, 10, 38))
    ev = ev + o['fundo'] * esc * (1 - perto) - .22 * r_(d, .75, 1.4)
    x = im.astype(np.float32) / 255; lin = x ** 2.2 * (2 ** up(B(ev, 6)))[..., None]; Y = lin @ np.float32([.2126, .7152, .0722])
    lin *= (np.where(Y > .55, .55 + .45 * (1 - np.exp(-(Y - .55) / .45)), Y) / np.maximum(Y, 1e-4))[..., None]       # nada estoura
    x = np.clip(lin, 0, 1) ** (1 / 2.2)
    # parede: acha a parede pela cor onde ha certeza e estende ate a borda por semelhanca com a parede vizinha (sem fio amarelo em volta da roupa)
    lab = cv2.cvtColor(x.astype(np.float32), cv2.COLOR_RGB2LAB); W2, H2 = 2 * w, 2 * h; z = lambda a: cv2.resize(a.astype(np.float32), (W2, H2), interpolation=cv2.INTER_AREA)
    q2 = z(lab); a, b = B(q2[..., 1], 1.6), B(q2[..., 2], 1.6); a5, b5 = B(a, 4), B(b, 4); an = np.degrees(np.arctan2(b5, a5)); cr = np.hypot(a5, b5); m2, rg2 = cv2.resize(m, (W2, H2)), cv2.resize(reg, (W2, H2))
    longe = 1 - cv2.dilate((m2 > .12).astype(np.uint8), np.ones((9, 9)))
    certo = r_(an, 60, 70) * (1 - r_(an, 104, 114)) * r_(cr, 6, 12) * longe * (1 - rg2)
    certo = cv2.morphologyEx(certo.astype(np.float32), cv2.MORPH_OPEN, np.ones((41, 41)))          # so area grande: fita, balao e enfeite ficam de fora
    n = bl(certo, 70) + 1e-4; wa, wb = bl(a * certo, 70) / n, bl(b * certo, 70) / n
    c1, c0 = np.hypot(a, b), np.hypot(wa, wb) + 1e-3; dh = np.degrees(np.arccos(np.clip((a * wa + b * wb) / (c1 * c0 + 1e-3), -1, 1)))
    wl = (1 - r_(dh, 14, 26)) * r_(c1 / c0, .42, .68) * (1 - r_(c1 / c0, 1.4, 1.75)) * r_(n, .03, .12)     # mais amarelo que a parede = balao/fita dourada: fica * r_(q2[..., 0], 8, 20)
    dentro = cv2.erode((m2 > .95).astype(np.uint8), np.ones((7, 7))).astype(np.float32); wl = wl * (1 - B(dentro, 1.5))
    if o.get('mesa'):                               # [[x,y],...] em 1800, contorno de cima da mesa: abaixo dele nao e parede
        ll = np.interp(np.arange(W2) * 1800 / max(W2, H2), *zip(*o['mesa'])).astype(np.float32)[None] * max(W2, H2) / 1800; wl = wl * (1 - r_(np.mgrid[0:H2, 0:W2][0], ll - 4, ll + 4))
    wl = np.clip(up(B(wl.astype(np.float32), .8)), 0, 1); an = np.degrees(np.arctan2(B(lab[..., 2], 1.2 * k), B(lab[..., 1], 1.2 * k))); cr = np.hypot(lab[..., 1], lab[..., 2])
    bb = lab[..., 2]; lab[..., 2] = bb - np.maximum(bb - 9, 0) * (.35 + .8 * o['parede']) * wl; lab[..., 1] += np.maximum(1.5 - lab[..., 1], 0) * .6 * wl
    # volume: contraste medio na luz (sem mexer em ruido fino); no rosto quase nada
    l = lab[..., 0]; l *= 1 - (1 - 2 ** (o['tom'] / 2.4)) * wl * r_(l, 30, 62)          # parede clara desce; a que ja e escura fica
    sk = r_(an, 18, 28) * (1 - r_(an, 66, 76)) * r_(cr, 9, 15) * up(reg); fl = sk * (1 - r_(an, 42, 56)) * o['pele']; lab[..., 1] *= 1 - .16 * fl; lab[..., 2] *= 1 + .10 * fl
    q = cv2.resize(l, (w, h), interpolation=cv2.INTER_AREA); gf = cv2.ximgproc.guidedFilter(q, q, 22, 90.); f = cv2.ximgproc.guidedFilter(q, q, 3, 12.)
    l = l + up(f - gf) * o['volume'] * 2 * (1 - .75 * up(reg)); t = np.clip(l / 100, 0, 1); l = 100 * (t + o['sombra'] * t * (1 - t) ** 3 * 1.6); lab[..., 0] = np.clip(l, 0, 100)
    s = 1 + o['cor'] * (1 - .8 * sk) * (1 - wl) * (1 - r_(cr, 50, 75)); lab[..., 1] *= s; lab[..., 2] *= s
    x = np.clip(cv2.cvtColor(lab.astype(np.float32), cv2.COLOR_LAB2RGB), 0, 1)
    c = o['corte']; c = enquadra(m, fs, W, H, o['minimo']) if c == 'auto' else c or None
    if c: x = x[int(c[1] * H):int(c[3] * H), int(c[0] * W):int(c[2] * W)]
    return (x * 255 + .5).astype(np.uint8), c


if __name__ == '__main__':
    e, mm, sd, j, lado, *so = sys.argv[1:]; A = json.load(open(j)); os.makedirs(sd, exist_ok=True)
    for n in so:
        i = Image.open(f'{e}/{n}').convert('RGB')
        if int(lado): i.thumbnail((int(lado),) * 2, Image.LANCZOS)
        x, c = acaba(np.asarray(i), np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L')), **A.get(n, {}))
        grava(x, f'{e}/{n}', f'{sd}/{n}'); print(n, 'corte' if c else '', flush=True)
