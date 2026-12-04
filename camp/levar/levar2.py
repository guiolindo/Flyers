"""O QUE LEVAR NO CAMP — v2: na MÚSICA ORIGINAL do TikTok de referência + ERROS DE GRAVAÇÃO no final.
Cortes nos mesmos tempos da referência (2,29 / 4,36 / 5,86 / 8,03 / 10,26 / 12,63 s), que já caem no ritmo da música.
Final: "TE ESPERAMOS!" → logo do Camp grande na tela (encerramento, música ecoando) → some → um erro de gravação
curtinho em P&B com o som original (risada).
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

# MÚSICA ORIGINAL (Victin – "Me Cuida", 110 BPM): começa em 24,043 s da faixa, o mesmo ponto do TikTok.
# Batida = 0,5455 s; a 1ª batida de compasso cai em 0,379 s do vídeo; o DROP da música (44,06 s da faixa) cai em 20,02 s.
# Cada vídeo ganha as batidas que a AÇÃO precisa (ex.: o cobertor cobre as duas por inteiro), cortes sempre na batida.
BP = 60 / 110
B0 = 0.379                                      # 1ª batida forte (início de compasso) no tempo do vídeo


def bt_(n):
    return B0 + n * BP


# (início s, clipe, t0 no clipe, golpes no clipe [s], título, subtítulo)      batidas
SEG = [(0.00, 'v05', 1.1, [], None, None),                                      # 0 → 4  : a mão passa na câmera
       (bt_(4), 'v06', 1.35, [1.75, 2.45], 'ROUPA DE CAMA', 'travesseiro e cobertor'),  # 4 : já soltando o travesseiro, cobertor cobre
       (bt_(8), 'v07', 1.6, [2.05], 'ROUPAS CONFORTÁVEIS', None),               # 3 : roupa desce da cabeça direto pra mesa
       (bt_(11), 'v08', .55, [.9, 2.3], 'BÍBLIA', None),                        # 4 : coloca e abre a Bíblia
       (bt_(15), 'v10', .45, [.75], 'PRODUTOS DE HIGIENE', None),               # 4 : solta na mesa e guarda na nécessaire
       (bt_(19), 'v12', 1.9, [2.5], 'ITENS PARA FANTASIA', 'ex.: cola e tinta'),         # 3 : já baixando os frascos pra mesa
       (bt_(22), 'v11', .65, [.9, 3.0], None, None)]                            # 6 : bolsa, aperto de mão, JOINHA
# (Rafaella: "elas ficam paradas um tempão segurando em cima" → cada vídeo entra já no movimento de jogar pra baixo)
ITENS = [s for s in SEG if s[4]]
T_LOGO = bt_(28)                              # logo final entra NO DROP da música
T_ERR = bt_(32)                               # depois de 1 compasso o logo some → erros de gravação
ERROS = [('v01', 2.15, 3.75), ('v02', 2.4, 3.99)]   # dois erros curtos (risada; óculos)
FIM = 0.0
DUR = T_ERR + sum(b - a for _, a, b in ERROS)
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
    return SEG[i + 1][0] if i + 1 < len(SEG) else T_LOGO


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
        m = L.mask(s[4], 96 if len(s[4]) < 14 else 68, 'Black', -2)
        y = 1655                                                     # baixo o bastante para não tampar o que cai na mesa (Bíblia)
        tag = f'{i}/{len(ITENS)}'
        alt = y + m.shape[0] + (80 if s[5] else 30)
        img = cartao(img, y - 115, alt, min(1, ent * 2) * sai, mx=45)          # cartão: o cobertor/roupa que cai na mesa não cobre o nome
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




def _logo_final():
    lg = Image.open('assets/camp/02_logos/expansao_camp_nova_contagem_laranja.png').convert('RGBA')
    lg = lg.crop(lg.getbbox())
    lw = 880
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    a = np.asarray(lg).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    P = 18
    h, w = al.shape
    cor = np.zeros((h + P, w + P, 3), np.float32); alf = np.zeros((h + P, w + P), np.float32)
    for d in range(P, 0, -1):                                   # espessura (mesmo letreiro da parede)
        sh = .16 + .14 * (1 - d / P)
        cor[d:d + h, d // 2:d // 2 + w] = cor[d:d + h, d // 2:d // 2 + w] * (1 - al[..., None]) + (rgb * .35 + LAR * .65) * sh * al[..., None]
        alf[d:d + h, d // 2:d // 2 + w] = np.maximum(alf[d:d + h, d // 2:d // 2 + w], al)
    luz = np.linspace(1.1, .94, h)[:, None, None]
    cor[:h, :w] = cor[:h, :w] * (1 - al[..., None]) + np.clip(rgb * luz, 0, 1) * al[..., None]
    alf[:h, :w] = np.maximum(alf[:h, :w], al)
    return cor, alf


LCOR, LALF = _logo_final()


def logo_final(t):
    """encerramento: o fundo desfoca e escurece, o letreiro do Camp entra grande no centro, com o @; depois some."""
    u = t - T_LOGO
    base = principal(min(t, T_LOGO + .3))
    rb = min(1, u / .3)
    im = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6 + 34 * sstep(rb)))
    bg = np.asarray(im).astype(np.float32) / 255
    fundo = bg * (1 - .62 * sstep(rb)) + np.array([.07, .05, .1]) * .3 * sstep(rb)
    img = base * (1 - sstep(rb)) + fundo * sstep(rb)
    ent = back((u + .02) / .3)                   # 'pop' cravado no drop
    sai = sstep((T_ERR - t) / .3)
    esc = (.72 + .28 * min(ent, 1.08)) * (1 + .06 * (1 - sai)) * (1 + .03 * u)     # entra com 'pop', respira, sai crescendo
    a = min(1, max(ent, 0) * 2) * sai
    if a > 0:
        hh, ww = LALF.shape
        nw, nh = int(ww * esc), int(hh * esc)
        c = np.asarray(Image.fromarray((LCOR * 255).astype(np.uint8)).resize((nw, nh), Image.BICUBIC)).astype(np.float32) / 255
        m = np.asarray(Image.fromarray((LALF * 255).astype(np.uint8)).resize((nw, nh), Image.BICUBIC)).astype(np.float32) / 255
        x0, y0 = (W - nw) // 2, 760 - nh // 2
        tela = np.zeros((H, W), np.float32)                         # halo na tela inteira (sem borda de caixa)
        tela[y0:y0 + nh, x0:x0 + nw] = m
        halo = np.asarray(Image.fromarray((tela * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(60))).astype(np.float32) / 255
        img = 1 - (1 - img) * (1 - halo[..., None] * LAR * .55 * a)
        reg = img[y0:y0 + nh, x0:x0 + nw]
        img[y0:y0 + nh, x0:x0 + nw] = reg * (1 - m[..., None] * a) + c * m[..., None] * a
    tag = '@expansao_nova_contagem'
    img = L.etiqueta(img, tag, centro(L.mask(tag, 38, 'ExtraBold', 2)) - 18, 1120, sstep((u - .45) / .25) * sai)
    return img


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
    ent = back(tt / .2)
    img = cartao(img, 1530, 1640, min(1, ent * 2), np.array([.93, .93, .93]), 250)
    if int(tt * 2.5) % 2 == 0:                                     # REC piscando (o único vermelho)
        d = ((xx_ - 290) ** 2 + (yy2_ - 1585) ** 2) < 12 ** 2
        img[d] = np.array([.85, .1, .08])
    m = L.mask('erros de gravação', 46, 'ExtraBold', 0)
    img = L.colar(img, m, centro(m) + 30, 1563, np.array([.04, .04, .04]), min(1, ent * 2), sombra=False)
    return img


yy2_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32)


def frame(fi):
    t = fi / FPS
    if t < T_LOGO:
        img = principal(t)
    elif t < T_ERR:
        img = logo_final(t)
    else:
        img = erros(t)
    if t > DUR - .3:
        img = img * max(0, (DUR - t) / .3)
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
