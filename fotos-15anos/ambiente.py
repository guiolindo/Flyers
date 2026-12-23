"""Fotos SEM pessoas (mesas, bolo, balao, lembrancinha, jardim): edicao forte, uma receita por foto em ambiente.json.
Sem recorte: luz desenhada com transicao larga, parede apagada pela cor, brilho do neon, branco limpo. Partida: a original.
uso: ambiente.py <originais> <saida> <lado_max|0> nomes...     coordenadas em 1800 (lado maior), antes do corte
branco [x,y,r] ponto que deve ficar branco (com quanto em 'wb'); quente; ev; sombra (abre sombras); luz [[x,y,rx,ry,ev,calor]]; fora (EV longe das luzes);
parede [ev, resto de cor] so no amarelo; decor [[x,y]..] contorno do que NAO e parede; zona [[x,y]..] unico lugar onde parede e luzes valem; verde (0..1 tira a luz verde do DJ); cor; rosa; contraste; detalhe; brilho [limiar,raio,forca,r,g,b];
luzes [[x,y,raio,forca,r,g,b]] so aparecem onde o fundo e escuro; sol [x,y,raio,forca]; tapa [[x,y,rx,ry,dx,dy]]; corte [x0,y0,x1,y1]; gira; frente = flores/baloes REAIS da festa desfocados na frente (ver visual.frente)"""
import json, os, sys, cv2, numpy as np
from PIL import Image, ImageOps
from visual import frente, grava, disco
from retrato import limpa
cv2.setNumThreads(2)
AQ = os.path.dirname(os.path.abspath(__file__))
PAD = dict(branco=None, wb=.85, quente=.0, ev=0, sombra=.35, luz=[], fora=0, parede=None, decor=None, zona=None, verde=0, cor=1.15, rosa=1., contraste=1., detalhe=.35, brilho=None, luzes=[], sol=None, tapa=[], corte=None, gira=0, preto=.4, ruido=1., vinheta=.35, desfoca=None, frente=None, pasta='')
B = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
r_ = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)).astype(np.float32)
lum = lambda a: a @ np.float32([.2126, .7152, .0722])


def ambiente(im, **o):
    o = {**PAD, **o}; H, W = im.shape[:2]; k = max(H, W) / 1800
    if o['tapa']: im = limpa(np.ascontiguousarray(im), o['tapa'], k)
    if o['gira']:
        a = abs(np.radians(o['gira'])); es = np.cos(a) + max(W / H, H / W) * np.sin(a); im = cv2.warpAffine(im, cv2.getRotationMatrix2D((W / 2, H / 2), o['gira'], es), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    yc = cv2.cvtColor(im, cv2.COLOR_RGB2YCrCb).astype(np.float32) / 255; Y = yc[..., 0]                          # ruido: cor bem limpa, luz conforme a sombra
    for c in (1, 2): yc[..., c] = cv2.ximgproc.guidedFilter(Y, yc[..., c], int(7 * k), 4e-4)
    n = cv2.ximgproc.guidedFilter(Y, Y, max(2, int(1.6 * k)), 3e-4 * o['ruido']); yc[..., 0] = Y + (n - Y) * (1 - .5 * r_(Y, .3, .7))
    s = np.clip(cv2.cvtColor(yc, cv2.COLOR_YCrCb2RGB), 0, 1) ** 2.2; h, w = int(H / k), int(W / k)
    z = lambda a: cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA); up = lambda a: cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); g = np.ones(3, np.float32)
    if o['branco']:
        x, y, r = o['branco']; p = z(s)[y - r:y + r, x - r:x + r].reshape(-1, 3); m = np.median(p, 0); g = (lum(m) / m) ** o['wb']
    g = g * np.float32([1 + .10 * o['quente'], 1, 1 - .16 * o['quente']]); s = s * (g / lum(g)) * 2 ** o['ev']
    # luz desenhada + queda fora dela; sombra aberta sem achatar
    ev, on = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); ca = np.zeros((h, w), np.float32)
    for x, y, rx, ry, e, c in o['luz']:
        d = np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2)); ev += e * d; ca += c * d; on = np.maximum(on, d)
    ev += o['fora'] * (1 - np.clip(on * 1.4, 0, 1)); ev -= o['vinheta'] * r_(np.hypot((xx - w / 2) / (w * .6), (yy - h / 2) / (h * .6)), .6, 1.4)
    L = np.log2(np.maximum(z(lum(s)), 1e-4)); base = cv2.ximgproc.guidedFilter(L, L, 40, .4); ev += o['sombra'] * np.clip(-2.3 - base, 0, 3) * r_(base, -9, -5) - .30 * np.clip(base + 1.3, 0, 3)
    s = s * (2 ** up(ev))[..., None]; c = up(np.clip(ca, -1, 1.5))[..., None]; s = s * (1 + c * np.float32([.09, .0, -.15]))
    lab = cv2.cvtColor(np.clip(s, 0, 4).astype(np.float32) ** (1 / 2.2), cv2.COLOR_RGB2LAB); A = np.degrees(np.arctan2(B(lab[..., 2], 2 * k), B(lab[..., 1], 2 * k))) % 360; C = np.hypot(B(lab[..., 1], 2 * k), B(lab[..., 2], 2 * k))
    zo = np.ones((h, w), np.float32)                # onde a parede existe: fora daqui nada escurece nem recebe luzinha
    if o['zona'] or o['decor']:
        q = np.zeros((h, w), np.uint8); cv2.fillPoly(q, [np.int32(o['zona'] or o['decor'])], 1); q = q if o['zona'] else 1 - q; zo = B(cv2.erode(q, np.ones((9, 9), np.uint8)).astype(np.float32), 9)
    if o['parede']:
        e, resto = o['parede']; m = r_(A, 58, 72) * (1 - r_(A, 112, 130)) * r_(C, 5, 11) * up(B(zo, 45) if o['zona'] else zo)
        if o['decor']:
            q = np.zeros((h, w), np.uint8); cv2.fillPoly(q, [np.int32(o['decor'])], 1); m = np.maximum(m, .85 * (1 - r_(C, 28, 40))) * up(1 - np.clip(B(cv2.dilate(q, np.ones((41, 41), np.uint8)).astype(np.float32), 75) * 1.15, 0, 1))
        m = np.clip(B(m.astype(np.float32), 1.5 * k), 0, 1); lab[..., 0] *= 1 - (1 - 2 ** (e / 2.4)) * m; lab[..., 1] += (lab[..., 1] * resto + 1.5 - lab[..., 1]) * m; lab[..., 2] += (lab[..., 2] * resto + 2 - lab[..., 2]) * m
    if o['verde']:
        m = r_(A, 115, 140) * (1 - r_(A, 215, 235)) * r_(C, 4, 9) * o['verde']; m = B(m, 3 * k); lab[..., 1] += (3 - lab[..., 1]) * m; lab[..., 2] += (3 - lab[..., 2]) * m; lab[..., 0] *= 1 - .22 * m
    # cor: vibracao (o que ja e forte sobe menos) e rosa com corpo
    a, b = lab[..., 1], lab[..., 2]; c = np.hypot(a, b); ro = (r_(A, 300, 325) + 1 - r_(A, 20, 40)) * r_(c, 5, 12); f = 1 + (o['cor'] - 1) * (1 - r_(c, 45, 75)) + (o['rosa'] - 1) * np.clip(ro, 0, 1) * (1 - r_(c, 40, 65)); lab[..., 1], lab[..., 2] = a * f, b * f
    # tons: preto firme, meio limpo, branco com detalhe; detalhe em duas escalas
    l = lab[..., 0] / 100; q = z(l); g1, g2 = cv2.ximgproc.guidedFilter(q, q, 24, .02), cv2.ximgproc.guidedFilter(q, q, 5, .004); l = l + up(g2 - g1) * o['detalhe'] + (l - B(l, 1.1 * k)) * .7 * o['detalhe'] * r_(l, .10, .3)
    p0 = float(np.percentile(z(l), .5)) * o['preto']; l = np.maximum(l - p0, 0) / (1 - p0); l = l + .05 * o['contraste'] * np.sin((np.clip(l, 0, 1) - .5) * 2 * np.pi); l = np.where(l > .76, .76 + .22 * (1 - np.exp(-(l - .76) / .22)), l); lab[..., 0] = np.clip(l, 0, 1) * 100
    x = np.clip(cv2.cvtColor(lab.astype(np.float32), cv2.COLOR_LAB2RGB), 0, 1) ** 2.2
    if o['desfoca']:                                # fundo mais fundo: [y0,y1,raio] cresce acima de y1; ou elipse [x,y,rx,ry,raio]
        x0, y0, rx, ry, R = o['desfoca']; m = r_(np.hypot((xx - x0) / rx, (yy - y0) / ry), .85, 1.5)[..., None]; q = disco(R); q /= q.sum(); p = z(x); v = cv2.filter2D(p * (1 + 2 * r_(lum(p), .3, .8))[..., None], -1, q); x = x * (1 - up(m)[..., None]) + up(v) * up(m)[..., None]
    if o['frente']: x = frente(x.astype(np.float32), k, o['pasta'], o['frente'])
    p = z(x); esc = (1 - r_(B(lum(p), 2), .03, .10)) * zo
    if o['luzes']:                                  # luzinhas desfocadas atras: so onde o fundo e escuro, entao cadeira e flor passam na frente
        ad = np.zeros((h, w, 3), np.float32)
        for u, v, r, fo, *c in o['luzes']:
            q = disco(r, .3); t = q.shape[0] // 2; u, v = int(u), int(v)
            if not (-t < u < w + t and -t < v < h + t): continue
            y0, y1, x0, x1 = max(0, v - t), min(h, v + t + 1), max(0, u - t), min(w, u + t + 1); ad[y0:y1, x0:x1] += q[y0 - v + t:y1 - v + t, x0 - u + t:x1 - u + t, None] * np.float32(c) * fo
        x = x + np.maximum(up(B(ad, 1.2) * esc[..., None]), 0) * .8 + np.maximum(up(B(ad, 30) * esc[..., None]), 0) * .35
    if o['brilho']:
        t, r, fo, *c = o['brilho']; q = np.maximum(p - t, 0); x = x + up(B(q, r) + .6 * B(q, r * 3.5)) * fo * np.float32(c)
    if o['sol']:
        u, v, r, fo = o['sol']; d = np.exp(-(np.hypot(xx - u, yy - v) / r) ** 1.3); x = x + up(d)[..., None] * fo * np.float32([1., .72, .38]) * (1 - .5 * x)
    x = np.where(x > .8, .8 + .2 * (1 - np.exp(-(x - .8) / .2)), x); x = np.clip(x, 0, 1) ** (1 / 2.2); x = x + np.random.default_rng(1).normal(0, .006, (H, W, 1)).astype(np.float32) * (1 - .5 * x)
    if o['corte']: c = [int(v * k) for v in o['corte']]; x = x[c[1]:c[3], c[0]:c[2]]
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)


if __name__ == '__main__':
    e, sd, lado, *so = sys.argv[1:]; A = json.load(open(f'{AQ}/ambiente.json')); os.makedirs(sd, exist_ok=True)
    for n in so or A:
        i = ImageOps.exif_transpose(Image.open(f'{e}/{n}')).convert('RGB')
        if int(lado): i.thumbnail((int(lado),) * 2, Image.LANCZOS)
        x = ambiente(np.asarray(i), pasta=e, **A[n]); grava(x, f'{e}/{n}', f'{sd}/{n}'); print(n, x.shape, flush=True)
