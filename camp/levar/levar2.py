"""O QUE LEVAR NO CAMP — v2: na MÚSICA ORIGINAL do TikTok de referência + ERROS DE GRAVAÇÃO no final.
Cortes nos mesmos tempos da referência (2,29 / 4,36 / 5,86 / 8,03 / 10,26 / 12,63 s), que já caem no ritmo da música.
Depois do "TE ESPERAMOS NO CAMP": rebobina (0,4 s) e entram os erros de gravação com o som original (risadas).
Reaproveita cor, zoom e tipografia do levar.py.
uso: python3 camp/levar/levar2.py saida.mp4 audio.wav   (áudio: audio_levar2.py)   |   PREVIA=0.5,3 → PNGs
"""
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import levar as L  # noqa: E402

OUT = sys.argv[1]
AUD = sys.argv[2] if len(sys.argv) > 2 else None
W, H, FPS = L.W, L.H, L.FPS
BRANCO, sstep, back, centro = L.BRANCO, L.sstep, L.back, L.centro
AZUL, LAR = np.array([29, 42, 56]) / 255, L.LAR
import letreiro as T  # noqa: E402

# (início s, clipe, t0 no clipe, golpes no clipe [s], título, subtítulo)
SEG = [(0.00, 'v05', .2, [], None, None),
       (2.29, 'v06', .32, [1.7], 'ROUPA DE CAMA', 'travesseiro e cobertor'),
       (4.36, 'v07', .9, [2.0], 'ROUPAS CONFORTÁVEIS', None),
       (5.86, 'v08', .4, [.8, 2.4], 'BÍBLIA', None),
       (8.03, 'v10', 0.0, [.75], 'PRODUTOS DE HIGIENE', None),
       (10.26, 'v12', .9, [1.4, 2.0], 'COLA E TINTA', None),
       (12.63, 'v11', .15, [1.0, 3.0], None, None)]
ITENS = [s for s in SEG if s[4]]
T_MUS, T_REW = 15.6, 0.4
ERROS = [('v01', 2.15, 3.75), ('v03', 1.0, 2.39), ('v02', 2.4, 3.99)]
T_ERR = T_MUS + T_REW
FIM = 1.0
DUR = T_ERR + sum(b - a for _, a, b in ERROS) + FIM
NF = int(DUR * FPS)


def quadro(nome, tc):
    if nome not in L.VC:
        L.VC.clear()                              # um clipe por vez na memória
    fr = L.clip(nome)
    return T.aplicar(L.cor(fr[min(max(int(tc * FPS), 0), len(fr) - 1)].astype(np.float32) / 255))   # letreiro na parede


def seg_at(t):
    r = SEG[0]
    for s in SEG:
        if s[0] <= t:
            r = s
    return r


def fim_seg(s):
    i = SEG.index(s)
    return SEG[i + 1][0] if i + 1 < len(SEG) else T_MUS


def principal(t):
    """a lista (0–15,6 s)."""
    s = seg_at(t)
    tc = s[2] + (t - s[0])
    img = quadro(s[1], tc)
    z = 1.0
    for g in s[3]:
        if tc >= g:
            z = max(z, 1 + .06 * math.exp(-(tc - g) / .16))
    if s[0] > 0:
        z = max(z, 1 + .04 * math.exp(-(t - s[0]) / .065))
    img = L.zoom(img, z).copy()

    # tipografia na mesa branca (parte de baixo): nada sobre os rostos; a parede de cima é do letreiro
    if t < SEG[1][0]:                                               # O QUE LEVAR / NO CAMP
        a1 = back((t - .15) / .27); a2 = back((t - .4) / .25)
        sai = sstep((SEG[1][0] - t) / .15)
        m = L.mask('O QUE LEVAR', 118, 'Black', -3)
        img = L.colar(img, m, centro(m), 1450 + int(40 * (1 - min(a1, 1))), AZUL, min(1, a1 * 2) * sai, sombra=False)
        m = L.mask('NO CAMP', 118, 'Black', -3)
        img = L.colar(img, m, centro(m), 1590 + int(40 * (1 - min(a2, 1))), LAR, min(1, a2 * 2) * sai, sombra=False)
    if s[4]:
        i = ITENS.index(s) + 1
        f = fim_seg(s)
        ent = back((t - s[0] - .03) / .22); sai = sstep((f - t) / .1)
        m = L.mask(s[4], 96 if len(s[4]) < 14 else 78, 'Black', -2)
        y = 1530
        tag = f'{i}/{len(ITENS)}'
        img = L.etiqueta(img, tag, centro(L.mask(tag, 38, 'ExtraBold', 2)) - 18, y - 95, min(1, ent * 2) * sai)
        img = L.colar(img, m, centro(m), y + int(40 * (1 - min(ent, 1))), AZUL, min(1, ent * 2) * sai, sombra=False)
        if s[5]:
            m2 = L.mask(s[5], 42, 'SemiBold', 1)
            img = L.colar(img, m2, centro(m2), y + m.shape[0] + 26, AZUL, sstep((t - s[0] - .25) / .2) * sai, sombra=False)
    t0 = SEG[-1][0]
    if t >= t0:                                                     # TE ESPERAMOS!
        a1 = back((t - t0 - .05) / .25)
        img = cartao(img, 1605, 1888, min(1, a1 * 2))
        m = L.mask('TE ESPERAMOS!', 104, 'Black', -3)
        img = L.colar(img, m, centro(m), 1630 + int(40 * (1 - min(a1, 1))), AZUL, min(1, a1 * 2), sombra=False)
        m = L.mask('4, 5 e 6 de dezembro', 50, 'ExtraBold', 1)
        img = L.colar(img, m, centro(m), 1760, LAR, sstep((t - t0 - .6) / .25), sombra=False)
        m = L.mask('SÍTIO RETIRO DAS PEDRAS  ·  RAVENA, SABARÁ/MG', 28, 'Bold', 3)
        img = L.colar(img, m, centro(m), 1838, AZUL, sstep((t - t0 - .85) / .25), sombra=False)
    return img


def cartao(img, y0, y1, a, cor=np.array([246, 236, 220]) / 255, mx=70):
    """cartão claro arredondado atrás do texto (o objeto na mesa não come a leitura)."""
    if a <= 0:
        return img
    from PIL import ImageDraw
    blk = Image.new('L', (W, y1 - y0 + 40), 0)
    ImageDraw.Draw(blk).rounded_rectangle((mx, 20, W - mx, y1 - y0 + 20), radius=36, fill=255)
    b = np.asarray(blk).astype(np.float32)[..., None] / 255 * a
    sh = np.asarray(blk.filter(ImageFilter.GaussianBlur(18))).astype(np.float32)[..., None] / 255 * a * .35
    reg = img[y0 - 20 + 10:y1 + 20 + 10]
    img[y0 - 20 + 10:y1 + 20 + 10] = reg * (1 - sh[:len(reg)])
    reg = img[y0 - 20:y1 + 20]
    img[y0 - 20:y1 + 20] = reg * (1 - b) + cor * b
    return img


def rebobinar(t):
    """0,4 s: o vídeo volta correndo de trás pra frente, com linhas de fita."""
    u = (t - T_MUS) / T_REW
    tv = T_MUS - .05 - u * 9.0                     # volta ~9 s do vídeo em 0,4 s
    img = principal(max(tv, 0))
    desl = int(18 * math.sin(u * 40))
    img = np.roll(img, desl, 1)
    lin = ((yy_ + int(u * 2400)) % 160 < 10)[..., None]
    img = np.where(lin, np.clip(img * .6 + .35, 0, 1), img)
    img[..., 0] = np.roll(img[..., 0], 6, 1)
    return img


yy_ = np.mgrid[0:H, 0:1][0].astype(np.int32)


RNG = np.random.default_rng(7)
RISCOS = [(int(RNG.integers(60, W - 60)), float(RNG.uniform(.3, 1)), int(RNG.integers(0, 99))) for _ in range(40)]


def pb_velho(img, fi):
    """preto e branco 'gravação ruim': contraste lavado, grão grosso, riscos verticais, poeira, tremida e faixa de fita."""
    rng = np.random.default_rng(fi)
    g = (img * [.3, .59, .11]).sum(-1)
    g = np.clip((g - .5) * 1.18 + .5, 0, 1) * (.92 + .08 * rng.random())                   # cintilação
    g = np.roll(g, int(rng.integers(-3, 4)), 0)                                              # tremida
    g = g + (rng.standard_normal((H // 3, W // 3)).repeat(3, 0).repeat(3, 1)) * .055         # grão grosso
    for x, a, s in RISCOS:                                                                    # riscos que vêm e vão
        if (fi + s) % 13 < 3:
            xx = x + int(rng.integers(-6, 7))
            g[:, xx:xx + 2] = g[:, xx:xx + 2] * (1 - .5 * a) + .9 * .5 * a
    for _ in range(int(rng.integers(3, 9))):                                                  # poeira
        cy, cx, r = int(rng.integers(0, H)), int(rng.integers(0, W)), int(rng.integers(2, 6))
        g[max(cy - r, 0):cy + r, max(cx - r, 0):cx + r] = .05 if rng.random() < .6 else .95
    if (fi // 4) % 5 == 0:                                                                    # faixa de tracking
        y = int((fi * 37) % H)
        g[y:y + 26] = np.roll(g[y:y + 26], 20, 1) * .8 + .15
    vig = 1 - .45 * (((xx_ - W / 2) / (W * .75)) ** 2 + ((yy2_ - H / 2) / (H * .7)) ** 2)
    return np.repeat(np.clip(g * vig, 0, 1)[..., None], 3, -1)


def erros(t):
    tt = t - T_ERR
    acc = 0
    for nome, a, b in ERROS:
        d = b - a
        if tt < acc + d or nome == ERROS[-1][0]:
            img = quadro(nome, a + min(tt - acc, d - .04))
            break
        acc += d
    img = pb_velho(img, int(t * FPS))
    ent = back(tt / .22)
    img = cartao(img, 1475, 1650, min(1, ent * 2), np.array([.93, .93, .93]), 70)
    m = L.mask('ERROS DE GRAVAÇÃO', 64, 'Black', 0)
    img = L.colar(img, m, centro(m), 1560 + int(30 * (1 - min(ent, 1))), np.array([.04, .04, .04]), min(1, ent * 2), sombra=False)
    if int(tt * 2) % 2 == 0:                                       # REC piscando (o único vermelho)
        rm = L.mask('REC', 36, 'Bold', 2)
        cy, cx = 1490 + rm.shape[0] // 2, W // 2 - rm.shape[1] // 2 - 30
        d = ((xx_ - cx) ** 2 + (yy2_ - cy) ** 2) < 14 ** 2
        img[d] = np.array([.85, .1, .08])
        img = L.colar(img, rm, cx + 28, 1490, np.array([.04, .04, .04]), 1, sombra=False)
    t_tag = DUR - FIM - .6
    if t >= t_tag:
        tag = '@expansao_nova_contagem'
        img = L.etiqueta(img, tag, centro(L.mask(tag, 38, 'ExtraBold', 2)) - 18, 1720, sstep((t - t_tag) / .25))
    return img


yy2_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32)


def frame(fi):
    t = fi / FPS
    if t < T_MUS:
        img = principal(t)
    elif t < T_ERR:
        img = rebobinar(t)
    else:
        img = erros(t)
    if t > DUR - .4:
        img = img * max(0, (DUR - t) / .4)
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
        p.stdin.write(frame(fi if fi else int(1.2 * FPS)).tobytes())   # quadro 0 = capa (título já na tela)
        if fi % 150 == 0:
            print(f'{fi}/{NF}', flush=True)
    p.stdin.close()
    p.wait()
    print('pronto', OUT, round(DUR, 2))
