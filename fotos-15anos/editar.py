"""Edição profissional das fotos dos 15 anos. Cada foto é medida e ajustada sozinha (nada de preset por cima).
Ordem: balanço de branco parcial → exposição pela luz das pessoas → curva de tons → cor (rosa do vestido, pele protegida)
→ ruído conforme o ISO → rostos levemente clareados → pessoas sobre o fundo → contraste local/nitidez → vinheta.
--ensaio: ambiente controlado; fundo mais recuado e pele suavizada sem apagar textura.
Metadados originais mantidos (câmera, data, lente, exposição); só orientação e miniatura acompanham a imagem nova.
uso: editar.py <pasta_originais> <pasta_saida> <lista.txt: nome [ensaio] [ev=+0.2] [wb=0.5] [cor=1] [destaque=1] [luzrosto=1]> [parte total]
"""
import io, os, sys, time
import cv2, numpy as np, piexif
from PIL import Image, ImageOps
cv2.setNumThreads(1)
Yc = np.array([.2126, .7152, .0722], np.float32)
M = os.path.expanduser('~/.cache/modelos/')
_s = {}


def sessao(nome):
    if nome not in _s:
        import onnxruntime as ort
        from rembg import new_session
        o = ort.SessionOptions(); o.intra_op_num_threads = 1; o.inter_op_num_threads = 1
        _s[nome] = new_session(nome, sess_options=o)
    return _s[nome]


def pessoas(rgb8, W, H):
    from rembg import remove
    e = 1024 / max(W, H)
    p = Image.fromarray(cv2.resize(rgb8, (int(W * e), int(H * e)), interpolation=cv2.INTER_AREA))
    return np.asarray(remove(p, session=sessao('u2net_human_seg'), only_mask=True)).astype(np.float32) / 255


def rostos(rgb8, W, H):
    if 'det' not in _s:
        _s['det'] = cv2.FaceDetectorYN.create(M + 'yunet.onnx', '', (320, 320), .75, .3, 5000)
    e = 1600 / max(W, H)
    p = cv2.resize(rgb8, None, fx=e, fy=e, interpolation=cv2.INTER_AREA)
    _s['det'].setInputSize((p.shape[1], p.shape[0]))
    _, f = _s['det'].detect(cv2.cvtColor(p, cv2.COLOR_RGB2BGR))
    return [] if f is None else [tuple(r[:4] / e) for r in f]


def lin(x):
    return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32)


def srgb(x):
    return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-6), 1 / 2.4) - .055).astype(np.float32)


def rampa(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def editar(ent, sai, ensaio=False, ev=0., wb=.45, cor=1., destaque=1., luzrosto=1.):
    src = Image.open(ent); ex = src.info.get('exif'); icc = src.info.get('icc_profile')
    e = piexif.load(ex) if ex else None
    iso = (e or {}).get('Exif', {}).get(34855, 800); iso = iso[0] if isinstance(iso, tuple) else iso
    im8 = np.asarray(ImageOps.exif_transpose(src).convert('RGB')); H, W = im8.shape[:2]
    masc = pessoas(im8, W, H); fs = rostos(im8, W, H)
    k = 1200 / max(H, W)                                                   # tudo o que é medição/máscara roda pequeno
    pq = cv2.resize(im8, None, fx=k, fy=k, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    h, w = pq.shape[:2]; mp = cv2.resize(masc, (w, h))
    Lp = lin(pq); Y = Lp @ Yc
    ycc = cv2.cvtColor(pq, cv2.COLOR_RGB2YCrCb)
    pele = (rampa(ycc[..., 1], .525, .56) * rampa(-ycc[..., 1], -.70, -.66) * rampa(-ycc[..., 2], -.49, -.46) * rampa(ycc[..., 0], .12, .22))
    # balanço de branco: neutros de meio-tom, correção parcial (mantém o calor da festa)
    sat = (Lp.max(2) - Lp.min(2)) / (Lp.max(2) + 1e-4)
    ne = (sat < .35) & (Y > .05) & (Y < .75) & (pele < .3)
    g = np.ones(3, np.float32)
    if ne.mean() > .01:
        m = Lp[ne].mean(0); g = np.clip(m.mean() / m, .8, 1.25)
        g = 1 + wb * (g - 1)
    g = g * np.array([1.012, 1, .985], np.float32); g = (g / (g @ Yc)).astype(np.float32)
    # exposição: rostos mandam; sem rosto, pessoas; sem pessoas, a cena
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    mf = np.zeros((h, w), np.float32); vals = []
    for (x, y, fw, fh) in fs:
        cx, cy = (x + fw / 2) * k, (y + fh / 2) * k
        d = ((xx - cx) / (fw * k * .5)) ** 2 + ((yy - cy) / (fh * k * .5)) ** 2
        vals.append((float(np.median(Y[d < .6])) if (d < .6).any() else .1, fw * fh))
        mf = np.maximum(mf, np.exp(-d * .9))
    if vals:
        v = np.array(vals); med = float(np.exp((np.log(v[:, 0] + 1e-3) * v[:, 1]).sum() / v[:, 1].sum())); alvo = .27
    elif mp.mean() > .06:
        med = float(np.median(Y[mp > .6])) if (mp > .6).any() else .15; alvo = .24
    else:
        med = float(np.exp(np.log(Y + 5e-3).mean())); alvo = .13
    auto = np.clip(np.log2(alvo / max(med, 1e-3)) * .7, -.5, 1.6)         # 70%: pele escura continua escura
    gente = Y[mp > .6] if (mp > .6).mean() > .02 else Y
    teto = min(np.log2(1.7 / max(float(np.percentile(Y, 98.5)), .05)), np.log2(1.15 / max(float(np.percentile(gente, 95)), .05)))         # e não estoura roupa branca
    ev_t = float(min(auto, max(teto, -.35)) + ev)
    ganho = g * 2 ** ev_t
    # curva (na luminância; metade preservando a cor, para não alaranjar a pele)
    Yt = srgb(np.clip(Y * 2 ** ev_t, 0, 4))
    lo = min(float(np.percentile(Yt, .5)) * .85, .07)

    def tons(v):
        v = np.maximum(v - lo, 0) / (1 - lo)
        c = np.clip(v, 0, 1); v = v + .34 * c * (1 - c) * (c - .42)        # S suave
        j = .74; t = np.maximum(v - j, 0)
        return np.where(v > j, j + (1 - j) * (1 - np.exp(-t / (1 - j))), v).astype(np.float32)   # ombro: branco com detalhe

    s = srgb(lin(np.arange(256, dtype=np.float32) / 255)[im8] * ganho)
    Ys = np.maximum(s @ Yc, 1e-4)
    s = .5 * tons(s) + .5 * s * (tons(Ys) / Ys)[..., None]
    s = np.clip(s, 0, 1); del Ys
    G = lambda m: cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    peleG = G(cv2.GaussianBlur(pele, (0, 0), 2))
    # cor
    hsv = cv2.cvtColor(s, cv2.COLOR_RGB2HSV); Hd, S = hsv[..., 0], hsv[..., 1]
    dist = np.abs((Hd - 338 + 180) % 360 - 180)
    rosa = (1 - rampa(dist, 14, 34)) * rampa(S, .07, .18) * (1 - .7 * peleG)
    f = 1 + cor * ((.34 * (1 - S)) * (1 - .75 * peleG) + .36 * rosa)
    hsv[..., 1] = np.clip(S * f, 0, 1)
    alta = np.maximum(hsv[..., 1] - .55, 0) * peleG * rampa(-np.abs(Hd - 22), -22, -12)
    hsv[..., 1] -= alta * .55                                              # segura pele laranja
    s = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB); del hsv, S, Hd, dist, rosa, f, alta
    # ruído conforme o ISO
    r = float(np.clip(np.log2(max(iso, 100) / 400), 0, 4) / 4)
    yc = cv2.cvtColor(s, cv2.COLOR_RGB2YCrCb); y = yc[..., 0].copy()
    for c in (1, 2):
        yc[..., c] = cv2.ximgproc.guidedFilter(y, yc[..., c], int(4 + 10 * r), 6e-4)
    y = y + (cv2.ximgproc.guidedFilter(y, y, 3, float(2e-4 + 1.4e-3 * r)) - y) * (.35 + .5 * r)
    # rostos: tom de pele igual no álbum todo e mancha de luz de festa amenizada (só no rosto; a luz do salão fica)
    for (x, y0, fw, fh) in fs:
        X0, X1 = max(0, int(x - fw * .5)), min(W, int(x + fw * 1.5)); Y0, Y1 = max(0, int(y0 - fh * .5)), min(H, int(y0 + fh * 1.5))
        z = yc[Y0:Y1, X0:X1]; cx, cy = x + fw / 2 - X0, y0 + fh / 2 - Y0
        gy, gx = np.mgrid[0:z.shape[0], 0:z.shape[1]].astype(np.float32)
        d = np.sqrt(((gx - cx) / (fw * .5)) ** 2 + ((gy - cy) / (fh * .5)) ** 2)
        nu = d < .7
        if nu.sum() < 400 or (peleG[Y0:Y1, X0:X1][nu] > .3).mean() < .25:
            continue                                                       # balão, nuca ou rosto todo na luz colorida: não mexe
        r0, b0 = float(np.median(z[..., 1][nu])) - .5, float(np.median(z[..., 2][nu])) - .5
        ang, croma = np.degrees(np.arctan2(r0, -b0)), np.hypot(r0, b0)
        if croma < .05:
            continue
        cr, cb = z[..., 1] - .5, z[..., 2] - .5
        longe = np.hypot(cr - r0, cb - b0)
        w1 = luzrosto * .6 * rampa(longe, .09, .20) * (1 - rampa(d, .85, 1.15)) * rampa(z[..., 0], .08, .2)
        w1 = cv2.GaussianBlur(w1.astype(np.float32), (0, 0), max(1., fw * .012))
        cr, cb = cr + (r0 - cr) * w1, cb + (b0 - cb) * w1
        dif = 55 - ang
        if 3 < abs(dif) < 25:
            t = np.radians(np.sign(dif) * min((abs(dif) - 3) * .7, 10)) * (1 - rampa(d, .8, 1.5)) * (.25 + .75 * peleG[Y0:Y1, X0:X1])
            co, si = np.cos(t), np.sin(t)                                  # gira a cor em torno do cinza, sem mudar luz nem força
            cr, cb = cr * co - cb * si, cr * si + cb * co
        z[..., 1], z[..., 2] = cr + .5, cb + .5
    # rostos: clareia só um pouco, com transição larga
    luz = .16 * mf if vals else np.zeros((h, w), np.float32)
    # pessoas × fundo
    mb = cv2.GaussianBlur(np.clip(mp * 1.2, 0, 1), (0, 0), w * .022)
    fr = 0 if mp.mean() < .04 else destaque * (1.9 if ensaio else 1.0)
    luz = luz + fr * (.05 * mb - .20 * (1 - mb))
    rr = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
    luz = luz - .17 * rampa(rr, .5, 1.05)
    if ensaio:                                                             # pele: suaviza manchas, devolve o poro
        y = y.astype(np.float32); a1 = cv2.GaussianBlur(y, (0, 0), 3); a2 = cv2.ximgproc.guidedFilter(a1, a1, int(W * .006), 1.6e-3)
        y = y - (a1 - a2) * .55 * peleG * G(np.clip(mp * 1.2, 0, 1))
    b1 = cv2.resize(cv2.GaussianBlur(cv2.resize(y, (w, h), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H))
    nit = 1 - .6 * peleG
    y = y + (y - b1) * .10 * nit + (y - cv2.GaussianBlur(y, (0, 0), 1.3)) * (.55 - .25 * r) * nit
    yc[..., 0] = np.clip(y, 0, 1)
    if fr:
        q = (1 - .10 * fr * (1 - G(mb)))
        for c in (1, 2):
            yc[..., c] = .5 + (yc[..., c] - .5) * q
    s = cv2.cvtColor(yc, cv2.COLOR_YCrCb2RGB); del yc, y, b1, nit, peleG
    s = np.clip(s * G(2 ** luz)[..., None], 0, 1)
    j = .93; s = np.where(s > j, j + (s - j) * .75, s)                     # último respiro nas altas
    out = Image.fromarray((s * 255 + .5).astype(np.uint8))
    kw = dict(quality=95, subsampling=0)
    if e:
        t = out.copy(); t.thumbnail((160, 160)); b = io.BytesIO(); t.save(b, 'JPEG', quality=85); e['thumbnail'] = b.getvalue()
        if 274 in e['0th']: e['0th'][274] = 1
        e['Exif'][40962], e['Exif'][40963] = W, H
        e['Exif'].pop(41729, None)
        try: kw['exif'] = piexif.dump(e)
        except Exception:
            e['Exif'].pop(37500, None); kw['exif'] = piexif.dump(e)
    if icc: kw['icc_profile'] = icc
    out.save(sai + '.tmp', 'JPEG', **kw); os.replace(sai + '.tmp', sai)
    return f'ev {ev_t:+.2f} iso {iso} rostos {len(fs)}'


if __name__ == '__main__':
    ori, dst, lista = sys.argv[1:4]
    parte, total = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 1)
    os.makedirs(dst, exist_ok=True)
    for i, l in enumerate([l.split() for l in open(lista) if l.strip()]):
        if i % total != parte or os.path.exists(f'{dst}/{l[0]}'):
            continue
        op = {a.split('=')[0]: float(a.split('=')[1]) for a in l[1:] if '=' in a}
        t = time.time()
        try: print(l[0], editar(f'{ori}/{l[0]}', f'{dst}/{l[0]}', ensaio='ensaio' in l, **op), f'{time.time() - t:.0f}s', flush=True)
        except Exception as x: print('ERRO', l[0], repr(x), flush=True)
