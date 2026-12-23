"""Retoque fino, foto por foto, com marcações feitas à mão (retoques.json). Não muda forma de corpo nem de rosto.
uso: retocar.py <pasta_editadas> <pasta_saida> <retoques.json> [nome ...]
Coordenadas na foto reduzida a 1800 px no lado maior. Operações, em ordem:
 tinta  [x,y,rx,ry, refx,refy, forca, limiar, 'pessoa' ou contorno, opcional]  tira mancha de luz colorida: leva a cor para a da pele/tecido em (refx,refy)
 apaga  [x,y,rx,ry]        some com ponto de luz/objeto sobre fundo liso
 luz    [x,y,rx,ry, ev, alvo]  clareia/escurece com borda macia; alvo: pessoa | fundo | tudo
 brilho [x,y,rx,ry, forca] baixa o brilho do flash na pele, mantendo o poro
 alisa  [x,y,rx,ry, forca, piso=.72]  apaga sombra/risco de luz na pele, mantendo o poro
 fundo  ev                 fundo inteiro
 gira   graus   corte [x0,y0,x1,y1]
"""
import io, json, os, sys
import cv2, numpy as np, piexif
from PIL import Image
from editar import pessoas, rampa


def retocar(ent, sai, ops):
    src = Image.open(ent); ex = src.info.get('exif'); icc = src.info.get('icc_profile')
    im = np.asarray(src.convert('RGB')); H, W = im.shape[:2]; k = max(H, W) / 1800
    s = im.astype(np.float32) / 255
    mp = cv2.resize(np.clip(cv2.GaussianBlur(pessoas(im, W, H), (0, 0), 1.5) * 1.15, 0, 1), (W, H))

    g = cv2.resize(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), (W // 3, H // 3), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    mf = np.clip(cv2.resize(cv2.ximgproc.guidedFilter(g, cv2.resize(mp, (W // 3, H // 3)), 14, 1e-4), (W, H)), 0, 1)   # borda colada na pessoa: sem halo

    def jan(x, y, rx, ry, mg=1.8):
        X0, X1 = int(max(0, (x - rx * mg) * k)), int(min(W, (x + rx * mg) * k)); Y0, Y1 = int(max(0, (y - ry * mg) * k)), int(min(H, (y + ry * mg) * k))
        yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
        d = np.sqrt(((xx / k - x) / rx) ** 2 + ((yy / k - y) / ry) ** 2)
        return (slice(Y0, Y1), slice(X0, X1)), d

    for op, *a in ops:
        if op == 'tinta':
            x, y, rx, ry, qx, qy, f, lim, *al = a; q, d = jan(x, y, rx, ry, 1.3)
            yc = cv2.cvtColor(s[q], cv2.COLOR_RGB2YCrCb)
            r = int(7 * k); cy, cx = int(qy * k), int(qx * k)
            ref = np.median(cv2.cvtColor(s[cy - r:cy + r, cx - r:cx + r], cv2.COLOR_RGB2YCrCb).reshape(-1, 3), 0)
            alvo = (ref[1:] - .5) * np.clip(yc[..., :1] / ref[0], .25, 1.15) ** .8 + .5      # cor acompanha a luz do ponto
            longe = cv2.GaussianBlur(np.hypot(*(yc[..., 1:] - alvo).transpose(2, 0, 1)), (0, 0), 1.2 * k)
            if al and al[0] != 'pessoa':                                   # contorno exato [[x,y],...]
                pm = np.zeros((H, W), np.uint8); cv2.fillPoly(pm, [np.int32(np.array(al[0]) * k)], 255)
                mq = cv2.GaussianBlur(pm[q], (0, 0), .7 * k).astype(np.float32) / 255
            else: mq = mf[q] if al else 1
            w = f * rampa(longe, lim, lim * 2.2) * (1 - rampa(d, .85, 1.15)) * rampa(yc[..., 0], .1, .22) * mq
            w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), .8 * k)[..., None]
            yc[..., 1:] += (alvo - yc[..., 1:]) * w
            s[q] = np.clip(cv2.cvtColor(yc, cv2.COLOR_YCrCb2RGB), 0, 1)
        elif op == 'apaga':
            x, y, rx, ry = a; q, d = jan(x, y, rx, ry, 2.2)
            p = s[q]; e = 8; pp = cv2.resize(p, None, fx=1 / e, fy=1 / e, interpolation=cv2.INTER_AREA)
            m = (cv2.resize(d, (pp.shape[1], pp.shape[0])) < 1.15).astype(np.uint8)
            z = cv2.inpaint((pp * 255).astype(np.uint8), m, 6, cv2.INPAINT_TELEA).astype(np.float32) / 255
            z = cv2.GaussianBlur(z, (0, 0), 4); z = cv2.resize(z, (p.shape[1], p.shape[0]), interpolation=cv2.INTER_CUBIC)
            z += np.random.default_rng(1).normal(0, .006, p.shape[:2]).astype(np.float32)[..., None]
            w = (1 - rampa(d, .85, 1.12))[..., None]; s[q] = np.clip(p * (1 - w) + z * w, 0, 1)
        elif op == 'luz':
            x, y, rx, ry, ev, al = a; q, d = jan(x, y, rx, ry)
            w = 1 - rampa(d, .35, 1.6)
            if al != 'tudo': w = w * (mf[q] if al == 'pessoa' else 1 - mf[q])
            t = s[q] * 2 ** (ev * w)[..., None]; s[q] = np.where(t > .85, .85 + .15 * (1 - np.exp(-(t - .85) / .15)), t) if ev > 0 else t
        elif op == 'brilho':
            x, y, rx, ry, f = a; q, d = jan(x, y, rx, ry)
            yc = cv2.cvtColor(s[q], cv2.COLOR_RGB2YCrCb); Y = yc[..., 0]
            b = cv2.GaussianBlur(Y, (0, 0), 3 * k); nu = (d < 1) & (Y > .2)
            teto = np.percentile(b[nu], 72); ex_ = np.maximum(b - teto, 0)
            sk = rampa(yc[..., 1], .515, .55) * (1 - rampa(yc[..., 1] - .5 - (.5 - yc[..., 2]) * 1.6, .03, .09))  # pele, não lábio
            w = f * (1 - rampa(d, .8, 1.2)) * cv2.GaussianBlur(sk, (0, 0), 2 * k)
            yc[..., 0] = Y - ex_ * w; s[q] = np.clip(cv2.cvtColor(yc, cv2.COLOR_YCrCb2RGB), 0, 1)
        elif op == 'alisa':
            x, y, rx, ry, f, *l = a; l = l[0] if l else .72; q, d = jan(x, y, rx, ry, 1.6)
            yc = cv2.cvtColor(s[q], cv2.COLOR_RGB2YCrCb); Y = yc[..., 0]
            b = cv2.GaussianBlur(Y, (0, 0), 2.2 * k); med = np.median(b[d < .9])
            ok = (rampa(b, med * l, med * (l + .14))).astype(np.float32)                    # cabelo e sobrancelha ficam de fora
            gg = lambda v: cv2.GaussianBlur(v, (0, 0), 14 * k)
            base = gg(b * ok) / (gg(ok) + 1e-3)
            w = f * (1 - rampa(d, .75, 1.1)) * cv2.GaussianBlur(ok, (0, 0), 1.5 * k)
            yc[..., 0] = Y + (base - b) * w; s[q] = np.clip(cv2.cvtColor(yc, cv2.COLOR_YCrCb2RGB), 0, 1)
        elif op == 'fundo':
            s *= 2 ** (a[0] * (1 - mf))[..., None]
        elif op == 'gira':
            c, si = abs(np.cos(np.radians(a[0]))), abs(np.sin(np.radians(a[0]))); z = max(c + si * H / W, c + si * W / H)
            s = cv2.warpAffine(s, cv2.getRotationMatrix2D((W / 2, H / 2), a[0], z), (W, H), flags=cv2.INTER_LANCZOS4)
        elif op == 'corte':
            x0, y0, x1, y1 = [int(v * k) for v in a]; s = s[y0:y1, x0:x1]; break
    out = Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8)); kw = dict(quality=95, subsampling=0)
    if ex:
        e = piexif.load(ex); t = out.copy(); t.thumbnail((160, 160)); b = io.BytesIO(); t.save(b, 'JPEG', quality=85); e['thumbnail'] = b.getvalue()
        e['Exif'][40962], e['Exif'][40963] = out.size
        kw['exif'] = piexif.dump(e)
    if icc: kw['icc_profile'] = icc
    out.save(sai + '.tmp', 'JPEG', **kw); os.replace(sai + '.tmp', sai)


if __name__ == '__main__':
    a, b, j, *so = sys.argv[1:]; os.makedirs(b, exist_ok=True)
    for n, ops in json.load(open(j)).items():
        if not so or n in so: retocar(f'{a}/{n}', f'{b}/{n}', ops); print(n, len(ops), 'ajustes', flush=True)
