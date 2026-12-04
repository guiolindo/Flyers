"""O QUE LEVAR NO CAMP (04/12) — versão profissional do TikTok de referência ("o que levar no retiro").
Material: 12 vídeos gravados pelo grupo (assets/camp/10_videos_levar, do álbum que o Guilherme mandou). v04 (rapaz no sofá)
fica de fora (pedido). v12 = "cola e tinta" (Guilherme: "parece ser cola e tinta").
Edição (aprendizado do "cara de IA"): filmagem real, cor natural, corte no GESTO (o item cai na mesa / o cobertor tampa a
câmera), soco de zoom só quando algo bate na mesa, tipografia de lista (número + item) em vez de efeito.
Trilha própria: compor_levar.py (110 BPM; 1 batida = 0,545 s; um item a cada 4 batidas).
uso: python3 camp/levar/levar.py saida.mp4 [audio.wav]   |   PREVIA=0.5,3 → PNGs
"""
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
AUD = sys.argv[2] if len(sys.argv) > 2 else None
W, H, FPS = 1080, 1920, 30
P = 60 / 110.0
DUR = 42 * P
NF = int(DUR * FPS)
VD = 'assets/camp/10_videos_levar/'
F = os.path.expanduser('~/.local/share/fonts/')
BRANCO = np.array([1.0, 1.0, 1.0])
LAR = np.array([226, 99, 42]) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def bt(k):
    return k * P


def sstep(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def back(t):
    """entrada com leve passada (overshoot) — o 'pop' do texto."""
    t = min(max(t, 0.0), 1.0)
    c = 1.7
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


# (batida, clipe, t0 no clipe, batidas de golpe no clipe [s], título, subtítulo)
SEG = [(0, 'v05', .2, [], None, None),
       (4, 'v02', .9, [1.0], None, None),
       (8, 'v06', .32, [1.7], 'ROUPA DE CAMA', 'travesseiro e cobertor'),
       (12, 'v07', .36, [2.0], 'ROUPAS CONFORTÁVEIS', None),
       (16, 'v08', .4, [.8, 2.4], 'BÍBLIA', None),
       (20, 'v10', 0.0, [.75], 'PRODUTOS DE HIGIENE', None),
       (24, 'v12', .9, [1.4, 2.0], 'COLA E TINTA', None),
       (28, 'v11', .15, [1.0, 3.0], None, None)]
ITENS = [s for s in SEG if s[4]]
FIM_V11 = 36


# ---------------- vídeo ----------------
VC = {}


def clip(nome):
    if nome not in VC:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', VD + nome + '.mp4', '-vf',
                              f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        VC[nome] = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return VC[nome]


def cor(a):
    """cor natural: nivela, curva S leve, um pouco de vida. Nada de filtro."""
    lo, hi = np.percentile(a[::8, ::8], .5), np.percentile(a[::8, ::8], 99.7)
    a = np.clip((a - lo) / max(hi - lo, .3), 0, 1)
    a = a + (a - a * a) * .3 * (a - .5) * 2
    L = (a * [.3, .59, .11]).sum(-1, keepdims=True)
    return np.clip(L + (a - L) * 1.1, 0, 1)


def zoom(img, z, cy=.45):
    if z <= 1.001:
        return img
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    cw, ch = W / z, H / z
    x0, y0 = (W - cw) / 2, (H - ch) * cy
    return np.asarray(im.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)).astype(np.float32) / 255


# ---------------- tipografia ----------------
def fnt(nome, s, v=None):
    f = ImageFont.truetype(F + nome, int(s))
    if v:
        f.set_variation_by_name(v)
    return f


MC = {}


def mask(txt, s, peso='Black', track=0, fonte='Montserrat[wght].ttf'):
    k = (txt, s, peso, track, fonte)
    if k not in MC:
        f = fnt(fonte, s, peso)
        d = ImageDraw.Draw(Image.new('L', (1, 1)))
        ws = [d.textlength(ch, font=f) for ch in txt]
        bb = d.textbbox((0, 0), txt, font=f)
        m = Image.new('L', (int(sum(ws) + track * max(len(txt) - 1, 0)) + 80, bb[3] + 80), 0)
        dm = ImageDraw.Draw(m)
        x = 40
        for ch, cw in zip(txt, ws):
            dm.text((x, 30), ch, font=f, fill=255)
            x += cw + track
        MC[k] = np.asarray(m.crop(m.getbbox())).astype(np.float32) / 255
    return MC[k]


def arco(txt, s, raio, peso='ExtraBold', track=4):
    """texto em arco (como o título da referência): cada letra girada ao longo de um círculo."""
    k = ('arco', txt, s, raio)
    if k not in MC:
        f = fnt('Montserrat[wght].ttf', s, peso)
        d = ImageDraw.Draw(Image.new('L', (1, 1)))
        ws = [d.textlength(ch, font=f) + track for ch in txt]
        tot = sum(ws)
        cv = Image.new('L', (int(tot * 1.3) + 200, int(s * 3) + 200), 0)
        cx, cy = cv.width / 2, raio + s + 60
        ang = -tot / 2 / raio
        for ch, cw in zip(txt, ws):
            a = ang + cw / 2 / raio
            g = Image.new('L', (int(cw * 2) + 40, int(s * 1.6)), 0)
            ImageDraw.Draw(g).text((g.width / 2 - (cw - track) / 2, 0), ch, font=f, fill=255)
            g = g.rotate(-math.degrees(a), resample=Image.BICUBIC, expand=True)
            px, py = cx + raio * math.sin(a), cy - raio * math.cos(a)
            cv.paste(g, (int(px - g.width / 2), int(py - g.height / 2)), g)
            ang += cw / raio
        MC[k] = np.asarray(cv.crop(cv.getbbox())).astype(np.float32) / 255
    return MC[k]


def colar(img, m, x, y, cor_=BRANCO, a=1.0, sombra=True, escala=1.0):
    if a <= 0:
        return img
    if abs(escala - 1) > .01:
        h0, w0 = m.shape
        im = Image.fromarray((m * 255).astype(np.uint8)).resize((max(1, int(w0 * escala)), max(1, int(h0 * escala))), Image.BICUBIC)
        m2 = np.asarray(im).astype(np.float32) / 255
        x, y = int(x + (w0 - m2.shape[1]) / 2), int(y + (h0 - m2.shape[0]) / 2)
        m = m2
    h, w = m.shape
    y0, y1, x0, x1 = max(y, 0), min(y + h, H), max(x, 0), min(x + w, W)
    if y1 <= y0 or x1 <= x0:
        return img
    al = m[y0 - y:y1 - y, x0 - x:x1 - x] * a
    if sombra:
        pad = 30
        sy0, sy1, sx0, sx1 = max(y0 - pad, 0), min(y1 + pad + 8, H), max(x0 - pad, 0), min(x1 + pad, W)
        sh = np.zeros((sy1 - sy0, sx1 - sx0), np.float32)
        oy, ox = y0 - sy0 + 6, x0 - sx0
        sh[oy:oy + al.shape[0], ox:ox + al.shape[1]] = al[:sh.shape[0] - oy, :sh.shape[1] - ox]
        sh = np.asarray(Image.fromarray((sh * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))).astype(np.float32) / 255
        img[sy0:sy1, sx0:sx1] *= (1 - sh[..., None] * .55)
    reg = img[y0:y1, x0:x1]
    img[y0:y1, x0:x1] = reg * (1 - al[..., None]) + cor_ * al[..., None]
    return img


def etiqueta(img, txt, x, y, a, s=38):
    """o número do item (1/5) num bloco laranja arredondado."""
    if a <= 0:
        return img
    m = mask(txt, s, 'ExtraBold', 2)
    h, w = m.shape
    bx0, by0, bx1, by1 = x, y, x + w + 36, y + h + 26
    blk = Image.new('L', (W, H), 0)
    ImageDraw.Draw(blk).rounded_rectangle((bx0, by0, bx1, by1), radius=(by1 - by0) // 2, fill=255)
    b = np.asarray(blk).astype(np.float32)[..., None] / 255 * a
    img[:] = img * (1 - b) + LAR * b
    return colar(img, m, x + 18, y + 13, BRANCO, a, sombra=False)


def centro(m):
    return (W - m.shape[1]) // 2


# ---------------- quadro ----------------
def seg_at(k):
    r = SEG[0]
    for s in SEG:
        if s[0] <= k:
            r = s
    return r


def frame(fi):
    t = fi / FPS
    k = t / P
    if k < FIM_V11:
        s = seg_at(k)
        tc = s[2] + bt(k - s[0])
        fr = clip(s[1])
        img = cor(fr[min(int(tc * FPS), len(fr) - 1)].astype(np.float32) / 255)
        # soco de zoom só quando algo bate na mesa (o gesto), e um leve na entrada de cada corte
        z = 1.0
        for g in s[3]:
            if tc >= g:
                z = max(z, 1 + .06 * math.exp(-(tc - g) / .16))
        z = max(z, 1 + .04 * math.exp(-bt(k - s[0]) / .12)) if s[0] > 0 else z
        img = zoom(img, z)
    else:                                                              # final: congela no joinha e aproxima devagar
        fr = clip('v11')
        img = cor(fr[-2].astype(np.float32) / 255)
        img = zoom(img, 1 + .05 * sstep((k - FIM_V11) / 6))
    img = img.copy()

    # ---- títulos ----
    if k < 7.6:                                                       # O QUE LEVAR NO / CAMP
        a1 = back((k - .5) / .5); a2 = back((k - 1.0) / .45)
        sai = sstep((7.6 - k) / .35)
        m = arco('O QUE LEVAR NO', 74, 900)
        img = colar(img, m, centro(m), 170, BRANCO, min(1, a1 * 3) * sai, escala=.7 + .3 * a1)
        m = mask('CAMP', 250, 'Black', -6)
        img = colar(img, m, centro(m), 300, BRANCO, min(1, a2 * 3) * sai, escala=.6 + .4 * a2)
        if k >= 4:                                                    # no drop, a data pequena entra
            m = mask('4 · 5 · 6 DE DEZEMBRO', 36, 'Bold', 6)
            img = colar(img, m, centro(m), 300 + 270, BRANCO, sstep((k - 4.2) / .3) * sai)
    s = seg_at(k)
    if s[4] and k < s[0] + 4:
        i = ITENS.index(s) + 1
        ent = back((k - s[0] - .05) / .4); sai = sstep((s[0] + 4 - k) / .2)
        m = mask(s[4], 96 if len(s[4]) < 14 else 78, 'Black', -2)
        y = 190
        img = etiqueta(img, f'{i}/{len(ITENS)}', centro(mask(f'{i}/{len(ITENS)}', 38, "ExtraBold", 2)) - 18, y - 90,
                       min(1, ent * 2) * sai)
        img = colar(img, m, centro(m), y + int(40 * (1 - min(ent, 1))), BRANCO, min(1, ent * 2) * sai)
        if s[5]:
            m2 = mask(s[5], 40, 'SemiBold', 1)
            img = colar(img, m2, centro(m2), y + m.shape[0] + 26, BRANCO, sstep((k - s[0] - .4) / .3) * sai)
    if k >= 28:                                                       # TE ESPERAMOS NO / CAMP
        a1 = back((k - 28.1) / .45); a2 = back((k - 28.6) / .45)
        m = arco('TE ESPERAMOS NO', 70, 900)
        img = colar(img, m, centro(m), 170, BRANCO, min(1, a1 * 3), escala=.7 + .3 * a1)
        m = mask('CAMP', 250, 'Black', -6)
        img = colar(img, m, centro(m), 300, BRANCO, min(1, a2 * 3), escala=.6 + .4 * a2)
        m = mask('4, 5 e 6 de dezembro', 44, 'Bold', 2)
        img = colar(img, m, centro(m), 575, BRANCO, sstep((k - 30) / .4))
        m = mask('SÍTIO RETIRO DAS PEDRAS  ·  RAVENA, SABARÁ/MG', 26, 'SemiBold', 3)
        img = colar(img, m, centro(m), 645, BRANCO, sstep((k - 30.4) / .4) * .9)
        if k >= 36:
            m = mask('@expansao_nova_contagem', 40, 'Bold', 1)
            img = etiqueta(img, '@expansao_nova_contagem', centro(mask('@expansao_nova_contagem', 38, 'ExtraBold', 2)) - 18, 1660,
                           sstep((k - 36.2) / .3))
    if t > DUR - .5:
        img = img * max(0, (DUR - t) / .5)
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


if __name__ == '__main__':
    if os.environ.get('PREVIA'):
        for s_ in os.environ['PREVIA'].split(','):
            Image.fromarray(frame(int(float(s_) * FPS))).save(f'{OUT}_{s_}.png')
        sys.exit()
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if AUD:
        cmd += ['-i', AUD, '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-b:v', '11M', '-maxrate', '14M', '-bufsize', '22M', '-preset', 'slow', '-pix_fmt', 'yuv420p',
            '-g', '30', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(NF):
        p.stdin.write(frame(fi if fi else int(1.5 * FPS)).tobytes())   # quadro 0 = capa (título já na tela)
        if fi % 150 == 0:
            print(f'{fi}/{NF}', flush=True)
    p.stdin.close()
    p.wait()
    print('pronto', OUT, round(DUR, 2))
