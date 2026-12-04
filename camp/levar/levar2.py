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
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import levar as L  # noqa: E402

OUT = sys.argv[1]
AUD = sys.argv[2] if len(sys.argv) > 2 else None
W, H, FPS = L.W, L.H, L.FPS
BRANCO, sstep, back, centro = L.BRANCO, L.sstep, L.back, L.centro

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
    return L.cor(fr[min(max(int(tc * FPS), 0), len(fr) - 1)].astype(np.float32) / 255)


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

    if t < SEG[1][0]:                                               # O QUE LEVAR NO / CAMP
        a1 = back((t - .15) / .27); a2 = back((t - .45) / .25)
        sai = sstep((SEG[1][0] - t) / .15)
        m = L.arco('O QUE LEVAR NO', 74, 900)
        img = L.colar(img, m, centro(m), 170, BRANCO, min(1, a1 * 3) * sai, escala=.7 + .3 * a1)
        m = L.mask('CAMP', 250, 'Black', -6)
        img = L.colar(img, m, centro(m), 300, BRANCO, min(1, a2 * 3) * sai, escala=.6 + .4 * a2)
        # (a data fica só na cartela final: na abertura ela caía sobre o rosto)
    if s[4]:
        i = ITENS.index(s) + 1
        f = fim_seg(s)
        ent = back((t - s[0] - .03) / .22); sai = sstep((f - t) / .1)
        m = L.mask(s[4], 96 if len(s[4]) < 14 else 78, 'Black', -2)
        y = 190
        tag = f'{i}/{len(ITENS)}'
        img = L.etiqueta(img, tag, centro(L.mask(tag, 38, 'ExtraBold', 2)) - 18, y - 90, min(1, ent * 2) * sai)
        img = L.colar(img, m, centro(m), y + int(40 * (1 - min(ent, 1))), BRANCO, min(1, ent * 2) * sai)
        if s[5]:
            m2 = L.mask(s[5], 40, 'SemiBold', 1)
            img = L.colar(img, m2, centro(m2), y + m.shape[0] + 26, BRANCO, sstep((t - s[0] - .25) / .2) * sai)
    t0 = SEG[-1][0]
    if t >= t0:                                                     # TE ESPERAMOS NO / CAMP
        a1 = back((t - t0 - .05) / .25); a2 = back((t - t0 - .3) / .25)
        m = L.arco('TE ESPERAMOS NO', 70, 900)
        img = L.colar(img, m, centro(m), 170, BRANCO, min(1, a1 * 3), escala=.7 + .3 * a1)
        m = L.mask('CAMP', 250, 'Black', -6)
        img = L.colar(img, m, centro(m), 300, BRANCO, min(1, a2 * 3), escala=.6 + .4 * a2)
        m = L.mask('4, 5 e 6 de dezembro', 44, 'Bold', 2)
        img = L.colar(img, m, centro(m), 575, BRANCO, sstep((t - t0 - .8) / .25))
        m = L.mask('SÍTIO RETIRO DAS PEDRAS  ·  RAVENA, SABARÁ/MG', 26, 'SemiBold', 3)
        img = L.colar(img, m, centro(m), 645, BRANCO, sstep((t - t0 - 1.0) / .25) * .9)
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


def erros(t):
    tt = t - T_ERR
    acc = 0
    for nome, a, b in ERROS:
        d = b - a
        if tt < acc + d or nome == ERROS[-1][0]:
            img = quadro(nome, a + min(tt - acc, d - .04))
            break
        acc += d
    img = img.copy()
    # rótulo fixo: ERROS DE GRAVAÇÃO
    m = L.mask('ERROS DE GRAVAÇÃO', 64, 'Black', 0)
    ent = back(tt / .22)
    img = L.colar(img, m, centro(m), 190 + int(30 * (1 - min(ent, 1))), BRANCO, min(1, ent * 2))
    # REC piscando
    if int(tt * 2) % 2 == 0:
        rm = L.mask('REC', 34, 'Bold', 2)
        cy, cx = 110 + rm.shape[0] // 2, W // 2 - rm.shape[1] // 2 - 30
        d = ((xx_ - cx) ** 2 + (yy2_ - cy) ** 2) < 13 ** 2
        img[d] = np.array([.9, .12, .1])
        img = L.colar(img, rm, cx + 26, 110, BRANCO, 1, sombra=True)
    t_tag = DUR - FIM - .6
    if t >= t_tag:
        tag = '@expansao_nova_contagem'
        img = L.etiqueta(img, tag, centro(L.mask(tag, 38, 'ExtraBold', 2)) - 18, 1660, sstep((t - t_tag) / .25))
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
