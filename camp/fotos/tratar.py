"""Tratamento PROFISSIONAL das fotos do Expansão Camp (Nikon P510 via Ponte Câmera) — v2, nível "fotógrafo editou".
Baseado no fluxo de edição de eventos (Lightroom/Photoshop) pesquisado:
  1. REDUÇÃO DE RUÍDO primeiro (P510 = sensor pequeno, JPEG; ruído de cor some, textura fica) — nitidez só no fim.
  2. FUSÃO DE EXPOSIÇÃO de uma foto só (Mertens): simula -1/0/+1/+2 EV e funde o que está bem exposto em cada uma →
     recupera rosto em contraluz e céu estourado sem cara de HDR (misturado com o original para manter contraste).
  3. DODGE & BURN por máscara: pessoas (segmentação u2net_human_seg) e ROSTOS (detector YuNet) ganham luz;
     fundo perde um pouco. É o que mais separa "foto de celular" de "foto editada".
  4. ROSTO/PELE: exposição do rosto levada a um alvo que respeita pele escura (não "embranquece"), sem clareza na pele.
  5. CLAREZA (contraste local de média frequência com filtro guiado, sem halo) fora da pele.
  6. COR: balanço de branco parcial que nunca esfria; vibração com proteção de pele; céu azul mais denso;
     verde do sítio vivo e levemente para o amarelo (natural, não neon).
  7. NITIDEZ de saída no tamanho final.
Nada de teal/laranja, halação ou vinheta pesada (diretriz "cara de IA"). v1 (só ajustes globais): tratar_v1.py.

uso:
  python3 camp/fotos/tratar.py foto.jpg [...] --saida pasta [--recorte x0,y0,x1,y1] [--forca 1.0]
  python3 camp/fotos/tratar.py --folha pasta folha.jpg
Requer: opencv-contrib-python-headless, rembg (baixa u2net_human_seg), ~/.cache/modelos/yunet.onnx
(https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx)
"""
import argparse
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

FONTE = os.path.expanduser('~/.local/share/fonts/Montserrat[wght].ttf')
YUNET = os.path.expanduser('~/.cache/modelos/yunet.onnx')
_SESS = {}


def lin(a):
    return np.where(a <= .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4)


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)


def luma(a):
    return a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114


def suave(m, r):
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), max(1.0, r / 3))


def borda_real(m, img, r=None):
    """máscara que acompanha a borda da foto (filtro guiado) — evita o halo/brilho em volta das pessoas."""
    r = r or max(4, int(max(img.shape[:2]) * .004))
    return np.clip(cv2.ximgproc.guidedFilter(img.astype(np.float32), m.astype(np.float32), r, 1e-4), 0, 1)


def ruido_sigma(u8):
    g = cv2.cvtColor(u8, cv2.COLOR_RGB2GRAY).astype(np.float32)
    hp = g - cv2.GaussianBlur(g, (0, 0), 1.2)
    return float(np.median(np.abs(hp)) * 1.4826)


# ---------------- máscaras ----------------
def mascara_pessoas(u8):
    try:
        from rembg import new_session, remove
        if 'p' not in _SESS:
            _SESS['p'] = new_session('u2net_human_seg')
        h, w = u8.shape[:2]
        s = 640 / max(h, w)
        peq = Image.fromarray(u8).resize((int(w * s), int(h * s)), Image.BILINEAR)
        m = np.asarray(remove(peq, session=_SESS['p'], only_mask=True)).astype(np.float32) / 255
        return cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    except Exception as e:
        print('aviso: sem máscara de pessoas', e)
        return None


def rostos(u8):
    if not os.path.exists(YUNET):
        return []
    h, w = u8.shape[:2]
    s = min(1.0, 1280 / max(h, w))
    peq = cv2.resize(cv2.cvtColor(u8, cv2.COLOR_RGB2BGR), (int(w * s), int(h * s)))
    det = cv2.FaceDetectorYN.create(YUNET, '', (peq.shape[1], peq.shape[0]), .6, .3, 5000)
    _, f = det.detect(peq)
    if f is None:
        return []
    return [tuple(v / s for v in r[:4]) for r in f if r[-1] > .6]


def mascara_rostos(shape, faces):
    h, w = shape[:2]
    m = np.zeros((h, w), np.float32)
    for x, y, fw, fh in faces:
        cv2.ellipse(m, (int(x + fw / 2), int(y + fh * .52)), (int(fw * .62), int(fh * .78)), 0, 0, 360, 1, -1)
    return suave(m, max(9, float(np.median([f[2] for f in faces])) * .5)) if faces else m


# ---------------- etapas ----------------
def denoise(u8):
    sg = ruido_sigma(u8)
    if sg < 1.2:
        return u8, sg
    bgr = cv2.cvtColor(u8, cv2.COLOR_RGB2BGR)
    out = cv2.fastNlMeansDenoisingColored(bgr, None, float(np.clip(sg * 1.6, 3, 10)), float(np.clip(sg * 2.6, 5, 16)), 7, 21)
    out = cv2.addWeighted(out, .85, bgr, .15, 0)                 # devolve um pouco de textura (não fica "plástico")
    return cv2.cvtColor(out, cv2.COLOR_BGR2RGB), sg


def fusao(a):
    """fusão de exposição de uma foto só (Mertens) a partir de exposições simuladas em luz linear."""
    L = lin(a)
    exps = []
    for ev in (-1.0, 0.0, 1.0, 1.9):
        x = L * 2 ** ev
        x = x / (1 + .18 * x) * 1.18                             # ombro suave (não corta branco seco)
        exps.append(cv2.cvtColor((srgb(x) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    f = cv2.createMergeMertens(1.0, .7, 1.0).process(exps)
    return cv2.cvtColor(np.clip(f, 0, 1).astype(np.float32), cv2.COLOR_BGR2RGB)


def niveis(a, lo_p=.25, hi_p=99.8):
    s = a[::6, ::6]
    lo, hi = np.percentile(s, lo_p), np.percentile(s, hi_p)
    return np.clip((a - lo) / max(hi - lo, .25), 0, 1)


def balanco(a, forca=.3):
    s = a[::8, ::8]
    L = luma(s)
    meio = s[(L > .15) & (L < .9)]
    if len(meio) < 200:
        return a
    m = meio.mean(0)
    g = (m.mean() / np.maximum(m, 1e-3)) ** forca
    g[2] = min(g[2], 1.0)
    return np.clip(a * g, 0, 1)


def clareza(a, protege, quanto=.35):
    g = luma(a).astype(np.float32)
    r = max(8, int(max(a.shape[:2]) * .012))
    base = cv2.ximgproc.guidedFilter(g, g, r, 1e-3)
    meio = np.clip(1 - np.abs(g - .5) * 1.7, 0, 1)
    return np.clip(a + ((g - base) * quanto * meio * (1 - protege))[..., None], 0, 1)


def cor(a, pele):
    hsv = cv2.cvtColor((np.clip(a, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    H, S, V = hsv[..., 0] / 255 * 360, hsv[..., 1] / 255, hsv[..., 2] / 255
    tom_pele = np.clip(1 - np.abs(H - 22) / 22, 0, 1) * np.clip((.75 - S) / .2, 0, 1)
    pele = np.maximum(pele, tom_pele * .8)
    S = S + (1 - S) * S * .45 * (1 - .75 * pele) * np.clip((S - .06) / .08, 0, 1)   # vibração (pele e quase-neutros protegidos)
    S = S * (1 - .14 * pele)                                     # pele não fica laranja
    ceu = np.clip(1 - np.abs(H - 212) / 28, 0, 1) * (V > .45) * np.clip((S - .12) / .1, 0, 1)   # só céu de verdade (parede quase branca não)
    S = S + ceu * .12 * (1 - S)
    V = V - ceu * .05 * V
    verde = np.clip(1 - np.abs(H - 110) / 35, 0, 1)
    H = H - verde * 6
    S = S + verde * .06 * (1 - S)
    hsv = np.stack([np.mod(H, 360) / 360 * 255, np.clip(S, 0, 1) * 255, np.clip(V, 0, 1) * 255], -1).astype(np.uint8)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB_FULL).astype(np.float32) / 255


def pele_cor(a):
    """probabilidade SUAVE de pele (distância ao centro da pele em CrCb). Limiar binário deixava buracos no braço,
    e a vibração subia só neles: manchas laranja."""
    ycc = cv2.cvtColor((np.clip(a, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2YCrCb).astype(np.float32)
    cr, cb = ycc[..., 1], ycc[..., 2]
    d = np.hypot((cr - 152) / 20, (cb - 106) / 18)
    m = np.clip(1.6 - d, 0, 1) * np.clip((ycc[..., 0] - 25) / 20, 0, 1)
    return np.clip(suave(m, 15) * 1.25, 0, 1)


def tratar(im, forca=1.0, log=False):
    im = ImageOps.exif_transpose(im).convert('RGB')
    u8, sg = denoise(np.asarray(im))
    a = balanco(u8.astype(np.float32) / 255)
    a = a * (1 - .62 * forca) + fusao(a) * .62 * forca
    a = niveis(a)
    gente = mascara_pessoas(u8)
    faces = rostos(u8)
    mr = mascara_rostos(a.shape, faces)
    if faces:
        mr = borda_real(mr * (gente if gente is not None else 1), a) if gente is not None else mr
    pele = np.maximum(pele_cor(a) * (gente if gente is not None else 1), mr * .8)
    if gente is not None and gente.mean() > .01:                 # dodge nas pessoas, burn leve no fundo
        gs = borda_real(gente, a) * np.clip(1.15 - luma(a) * 1.3, 0, 1)   # só as partes escuras da pessoa sobem
        Lg = np.median(luma(a)[gente > .5]) if (gente > .5).any() else .4
        Lb = np.median(luma(a)[gente < .2]) if (gente < .2).any() else .5
        gg = np.clip((max(Lb, .35) * .95 / max(Lg, .05)) ** .35, 1.0, 1.35)
        gg = 1 + (gg - 1) * forca
        a = srgb(lin(a) * (1 + (gg ** 2.2 - 1) * gs[..., None]))
        a = a * (1 - .05 * forca * (1 - gs)[..., None])
    if faces:                                                     # rosto: só sobe o que está escuro
        Lf = np.median(luma(a)[mr > .6]) if (mr > .6).any() else .45
        alvo = max(Lf, .40)
        gf = 1 + (np.clip((alvo / max(Lf, .04)) ** .6, 1.0, 1.4) - 1) * forca
        a = srgb(lin(a) * (1 + (gf ** 2.2 - 1) * mr[..., None]))
    a = clareza(a, pele, .38 * forca)
    a = cor(a, pele)
    a = niveis(a, .1, 99.9)
    if log:
        print(f'  ruído σ={sg:.1f}  rostos={len(faces)}  pessoas={"sim" if gente is not None and gente.mean() > .01 else "não"}')
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


# ---------------- saídas ----------------
def nitidez(img):
    return img.filter(ImageFilter.UnsharpMask(radius=1.0, percent=80, threshold=3))


def feed(img, caixa=None):
    W, H = 1080, 1350
    if caixa:
        img = img.crop(caixa)
    else:
        w, h = img.size
        if w / h > W / H:
            nw = int(h * W / H)
            img = img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(w * H / W)
            img = img.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    return nitidez(img.resize((W, H), Image.LANCZOS))


def story(img):
    W, H = 1080, 1920
    fundo = ImageOps.fit(img, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    fundo = Image.blend(fundo, Image.new('RGB', (W, H), (11, 13, 16)), .45)
    f = img.copy()
    f.thumbnail((W, H), Image.LANCZOS)
    fundo.paste(nitidez(f), ((W - f.width) // 2, (H - f.height) // 2))
    return fundo


def folha(pasta, saida, lado=300, col=6):
    arqs = sorted(x for x in os.listdir(pasta) if x.lower().endswith(('.jpg', '.jpeg', '.png')))
    fl = Image.new('RGB', (col * lado, ((len(arqs) + col - 1) // col) * (lado + 30)), (20, 20, 20))
    d = ImageDraw.Draw(fl)
    ft = ImageFont.truetype(FONTE, 20)
    for i, n in enumerate(arqs):
        im = ImageOps.exif_transpose(Image.open(os.path.join(pasta, n))).convert('RGB')
        im.thumbnail((lado - 6, lado - 6))
        x, y = (i % col) * lado, (i // col) * (lado + 30)
        fl.paste(im, (x + (lado - im.width) // 2, y + (lado - im.height) // 2))
        d.text((x + 6, y + lado + 2), n, font=ft, fill=(240, 200, 120))
    fl.save(saida, quality=88)
    print('folha', saida, len(arqs), 'fotos')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('fotos', nargs='*')
    ap.add_argument('--saida', default='camp/fotos/saida')
    ap.add_argument('--recorte', default=None)
    ap.add_argument('--forca', type=float, default=1.0)
    ap.add_argument('--folha', nargs=2, metavar=('PASTA', 'SAIDA'))
    o = ap.parse_args()
    if o.folha:
        folha(*o.folha)
    for p in o.fotos:
        base = os.path.splitext(os.path.basename(p))[0]
        os.makedirs(o.saida, exist_ok=True)
        print(base)
        t = tratar(Image.open(p), o.forca, log=True)
        nitidez(t).save(f'{o.saida}/{base}_tratada.jpg', quality=94)
        cx = tuple(int(v) for v in o.recorte.split(',')) if o.recorte else None
        feed(t, cx).save(f'{o.saida}/{base}_feed.jpg', quality=94)
        story(t).save(f'{o.saida}/{base}_story.jpg', quality=94)
