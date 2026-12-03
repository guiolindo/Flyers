"""FALTAM 1 — Expansão Camp (3/12). Vertical 1080×1920, 30 fps, ~25 s. Mesma série do Faltam 2 (faltam2.py).
Ideia única (v2, "troque a fórmula"): MERGULHO CONTÍNUO — cada foto traz a próxima dentro de um quadro de luz; a câmera para e mergulha, sem corte, até o refrão, que PARA de vez. (v1 era o 1-porta.) Quadro 0 em diante: um "1" gigante em placa com as lembranças passando dentro; na batida 7
a haste do 1 se ABRE para os lados (a porta abre) e entramos. Fotos: só grupos (regra: pessoa sozinha só no microfone/instrumento).
24–31: rajada com o contador da série 4 · 3 · 2 · 1 no alto. 31–32: tudo vira uma linha VERTICAL de luz (o 1) e some.
32: AMANHÃ. No fim a câmera recua até o "1" da cartela FALTAM 1 DIA.
uso: python3 camp/contagem/faltam1/faltam1.py saida.mp4 [audio.wav]   |   PREVIA=0.1,3.5 → PNGs
"""
import importlib.util
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageFilter

OUT = sys.argv[1]
AUD = sys.argv[2] if len(sys.argv) > 2 else None
sys.argv = [sys.argv[0], '/dev/null']
_sp = importlib.util.spec_from_file_location('f2', 'camp/contagem/faltam2/faltam2.py')
f2 = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(f2)
f3 = f2.f3
f3.MK = 'camp/contagem/faltam1/recortes/'
W, H, FPS, P, bt = f3.W, f3.H, f3.FPS, f3.P, f3.bt
CRE, LAR, PRE = f3.CRE, f3.LAR, f3.PRE
xx, yy, expo, sstep = f3.xx, f3.yy, f3.expo, f3.sstep
CART = bt(48)
DUR = CART + 6.4
NF = int(DUR * FPS)

# ---------------- o "1" ----------------
G = f3.tm('1', 1750, 0)
GH, GW = G.shape
G_IMG = Image.fromarray((G * 255).astype(np.uint8))
col = G.sum(0)
haste = np.where(col > col.max() * .9)[0]
A = np.array([haste.mean(), GH * .62])                          # centro da haste (eixo da porta)
C0 = np.array([W / 2 + 40 + (A[0] - GW / 2), 400 + A[1]])           # 1 centrado (oticamente um pouco à direita), topo em ~400
FAL = f3.tm('FALTAM', 150, -.02)
FAL_IMG = Image.fromarray((FAL * 255).astype(np.uint8))
FAL_OFF = (A[0] - FAL.shape[1] / 2 - 40, -FAL.shape[0] - 46)    # FALTAM centrado sobre o 1
S_CART = 300 / 1750
G_CART = f3.tm('1', 300, 0)
DIA = f3.tm('DIA', 300, -.03)
GAP = 64
X_CART = (W - (G_CART.shape[1] + GAP + DIA.shape[1])) // 2
Y_CART = 900
C_CART = np.array([X_CART + A[0] * S_CART, Y_CART + A[1] * S_CART])


def warp(img, sx, sy, C, off=(0, 0)):
    return np.asarray(img.transform((W, H), Image.AFFINE,
                                    (1 / sx, 0, A[0] - C[0] / sx - off[0], 0, 1 / sy, A[1] - C[1] / sy - off[1]),
                                    Image.BILINEAR)).astype(np.float32) / 255


def janela(foto_img, sx, sy, C, tempo_txt=1.0, extr=1.0, aresta_on=True, amostras=None):
    face = sum(warp(G_IMG, a, b, c) for a, b, c in amostras) / len(amostras) if amostras else warp(G_IMG, sx, sy, C)
    bg = np.zeros((H, W, 3), np.float32) + np.array([.035, .055, .07])
    bg = bg + np.clip(1 - np.sqrt(((xx - W / 2) / 900) ** 2 + ((yy - C[1]) / 1100) ** 2), 0, 1)[..., None] * np.array([.02, .05, .065])
    small = Image.fromarray((np.clip(foto_img * face[..., None], 0, 1) * 255).astype(np.uint8)).resize((W // 8, H // 8))
    halo = np.asarray(small.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    bg = 1 - (1 - bg) * (1 - halo * .6)
    if extr > 0:
        lado = np.zeros((H, W), np.float32)
        d = max(1.0, 2.4 * min(sy, 2.5))
        for i in range(14, 0, -1):
            lado = np.maximum(lado, np.roll(np.roll(face, int(i * d * .55 * extr), 1), int(i * d * extr), 0) * (1 - i / 18))
        lado = lado * (1 - face)
        bg = bg * (1 - (lado > 0)[..., None] * .92) + np.array([.09, .13, .17]) * lado[..., None]
    img = bg * (1 - face[..., None]) + foto_img * face[..., None]
    if aresta_on:
        aresta = np.clip(face - np.roll(np.roll(face, 3, 0), 2, 1), 0, 1)
        img = 1 - (1 - img) * (1 - aresta[..., None] * CRE * .75)
    if tempo_txt > 0:
        t_ = warp(FAL_IMG, sy, sy, C, FAL_OFF) * tempo_txt
        img = img * (1 - t_[..., None]) + CRE * t_[..., None]
    return img


# ---------------- material (só grupos ou gente no microfone/instrumento) ----------------
RAJ = [('a039', .5), ('a007', .45), ('y185', .5), ('a039', .5), ('y196', .4), ('a010', .5), ('y054', .5), ('a013', .55),
       ('y183', .5), ('y049', .5), ('y198', .45)]
RAJ2 = [('a012', .5), ('y055', .5), ('a006', .45), ('y197', .5), ('a014', .45), ('y199', .4), ('a008', .5), ('y229', .5),
        ('a028', .5), ('y227', .5)]
SEG = [(8, 12, 'foto', 'y043', dict(cx=.55, cy=.45)),                   # ADORAR (a porta abre aqui)
       (12, 14, 'foto', 'y041', dict(cx=.4, cy=.45)),
       (14, 16, 'foto', 'y054', dict(cx=.35, cy=.45)),
       (16, 18, 'video', 'L5', dict(t0=3.0)),                            # A PALAVRA
       (18, 20, 'foto', 'a007', dict(cx=.55, cy=.45)),
       (20, 22, 'foto', 'a009', dict(cx=.45, cy=.45)),
       (22, 24, 'foto', 'a011', dict(cx=.55, cy=.45)),
       (32, 36, 'foto', 'y044', dict(cx=.4, cy=.45, sil=True)),           # AMANHÃ (refrão)
       (36, 38, 'foto', 'a041', dict(cx=.4, cy=.45)),
       (38, 40, 'foto', 'y218', dict(cx=.78, cy=.5, zoom=1.35)),
       (40, 42, 'video', 'L2', dict(t0=6.5)),
       (42, 43, 'foto', 'a040', dict(cx=.5)),
       (43, 44, 'foto', 'y184', dict(cx=.5)),
       (44, 45, 'video', 'L1', dict(t0=4.0)),
       (45, 46, 'foto', 'a044', dict(cx=.55)),
       (46, 48, 'foto', 'a043', dict(cx=.42, cy=.45))]                    # recua até o 1 da cartela
f2.SEG = SEG


def seg_at(k):
    for s in SEG:
        if s[0] <= k < s[1]:
            return s
    return None


def foto_cheia(nome, cx, u, push=True):
    arr, box, size, dp = f3.foto(nome, cx, .45)
    return f3.enquadra(arr, (1.04 - .03 * u) if push else 1.0)


def raj_idx(k):
    if k < 4:
        return int(k / .5), (k % .5) / .5
    if k < 7:
        return 8 + int(k - 4), k - int(k)
    return len(RAJ), (k - 7)


def hud(img, k):
    """contador da série no alto: 4 · 3 · 2 · 1 (o atual aceso, os passados apagados)."""
    atual = 4 if k < 26 else 3 if k < 28 else 2 if k < 29.5 else 1
    faixa = np.clip(1 - (yy - 60) / 260, 0, 1)[..., None] * .6               # escurece o alto para o contador ler
    img = img * (1 - faixa)
    x = W // 2 - 200
    for n in (4, 3, 2, 1):
        m = f3.tm(str(n), 92, 0)
        op = 1.0 if n == atual else (.22 if n > atual else .1)
        a = f3.place(m, x, 150) * op
        img = img * (1 - a[..., None]) + (LAR if n == atual else CRE) * a[..., None]
        x += 120
    return img


def linha_v(img, x, forca, y0=0, y1=H):
    g = np.exp(-((xx - x) / 2.2) ** 2) + np.exp(-((xx - x) / 26) ** 2) * .35 + np.exp(-((xx - x) / 120) ** 2) * .1
    g = g * ((yy >= y0) & (yy <= y1))
    return 1 - (1 - img) * (1 - (g * forca)[..., None] * np.array([1, .93, .84]))


# ================= MERGULHO (0–32): cada foto traz a próxima dentro; a câmera para e mergulha =================
R = 3.2                                                           # o quadro de dentro tem 1/R do tamanho
# (nome, cx, palavra baked, batida_ini, batida_fim, fração parada)
PLANOS = [('a039', .5, None, 0, 2, .3), ('a007', .45, None, 2, 4, .3), ('y185', .5, None, 4, 6, .3), ('a040', .45, None, 6, 8, .3),
          ('y043', .55, 'ADORAR.', 8, 12, .55), ('y227', .5, 'ORAR.', 12, 16, .55),
          ('a009', .45, 'APRENDER.', 16, 20, .55), ('y219', .72, 'ESTAR JUNTO.', 20, 24, .55),
          ('a012', .5, None, 24, 25, 0), ('y055', .5, None, 25, 26, 0), ('a006', .45, None, 26, 27, 0), ('y197', .5, None, 27, 28, 0),
          ('a014', .45, None, 28, 28.75, 0), ('y199', .4, None, 28.75, 29.5, 0), ('a008', .5, None, 29.5, 30, 0),
          ('y229', .5, None, 30, 30.5, 0), ('PRETO', .5, None, 30.5, 31, 0)]
PCACHE = {}


def plano(j):
    if j >= len(PLANOS):
        j = len(PLANOS) - 1
    if j not in PCACHE:
        nome, cx, palavra = PLANOS[j][:3]
        if nome == 'PRETO':                                       # o fundo do mergulho: escuro com um ponto de luz
            img = np.zeros((H, W, 3), np.float32) + PRE * .5
            r = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2)
            img = 1 - (1 - img) * (1 - np.exp(-(r / 10) ** 2)[..., None] * np.array([1, .9, .8]))
        else:
            arr = f3.foto(nome, cx, .45)[0]
            img = f3.enquadra(arr, 1.0).copy()
            if palavra:                                            # a palavra mora NA foto: cresce e passa junto com ela
                grad = np.clip((yy - 1150) / 600, 0, 1)[..., None]
                img = img * (1 - grad * .55)
                img = f3.pequeno(img, '1 DIA PRA', 40, 52, 1330, .9)
                m = f3.tm(palavra, 190 if len(palavra) < 8 else 140, -.02)
                a = f3.place(m, 46, 1390)
                img = img * (1 - a[..., None]) + CRE * a[..., None]
        PCACHE[j] = img
    return PCACHE[j]


def z_de(k):
    for j, p in enumerate(PLANOS):
        a, b, hold = p[3], p[4], p[5]
        if a <= k < b:
            u = (k - a) / (b - a)
            if u < hold:
                return j + .05 * (u / hold)
            v = (u - hold) / (1 - hold)
            if hold > 0:
                v = v * v * (3 - 2 * v) * .35 + v * v * .65          # mergulha acelerando
            return j + .05 * (hold > 0) + (1 - .05 * (hold > 0)) * v
    return float(len(PLANOS) - 1)


def escala(img, s):
    """mostra img escalada por s (s ≥ 1: recorta o centro; s < 1: devolve a imagem reduzida e o tamanho)."""
    if s >= 1:
        cw, ch = W / s, H / s
        im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
        im = im.transform((W, H), Image.EXTENT, ((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2), Image.BILINEAR)
        return np.asarray(im).astype(np.float32) / 255
    w2, h2 = max(2, int(W * s)), max(2, int(H * s))
    return np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((w2, h2), Image.BILINEAR)).astype(np.float32) / 255


def mergulho(z):
    j = int(math.floor(z)); f = z - j
    img = escala(plano(j), R ** f)
    for jn in (j + 1, j + 2):
        if jn >= len(PLANOS):
            break
        sn = R ** (z - jn)
        aberto = np.clip((z - (jn - 1) - .06) / .1, 0, 1)        # o quadro de dentro só abre quando a câmera começa a mergulhar
        if sn * W < 8 or aberto <= 0:
            break
        peq = escala(plano(jn), sn)
        h2, w2 = peq.shape[:2]
        y0, x0 = (H - h2) // 2, (W - w2) // 2
        reg = img[y0:y0 + h2, x0:x0 + w2]
        img[y0:y0 + h2, x0:x0 + w2] = reg * (1 - aberto) + peq * aberto
        # borda de luz fina do quadro (a fonte de luz do mergulho)
        bw = max(1, int(3 * min(1, sn * 2)))
        borda = np.zeros((H, W), np.float32)
        borda[max(y0 - bw, 0):y0 + h2 + bw, max(x0 - bw, 0):x0 + w2 + bw] = 1
        borda[y0:y0 + h2, x0:x0 + w2] = 0
        brilho = np.asarray(Image.fromarray((borda * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255
        luz = np.clip(borda + brilho * .8, 0, 1) * aberto * (1 - np.clip((sn - .8) / .2, 0, 1))
        img = 1 - (1 - img) * (1 - luz[..., None] * np.array([1, .9, .78]) * .9)
    return img


def frame(fi):
    t = fi / FPS
    k = t / P
    s = None
    if k < 31:                                                        # ---- MERGULHO contínuo ----
        z = z_de(k)
        img = mergulho(z)
        dz = z_de(k + .1) - z
        if dz > .02:                                                  # borrão radial proporcional à velocidade
            img = f3.soco(img, min(.18, dz * .9))
        if k < 8:                                                     # gancho: FALTAM 1 já no quadro 0
            img = f3.empilha(img, 'FALTAM 1', 170, -1.0, t, 1300, n=3, cor=CRE)
        if 24 <= k < 31:
            img = hud(img, k)
        if k >= 30.5:                                                 # o ponto de luz é tudo que sobra
            img = img * (1 - sstep((k - 30.85) / .15) * .0)
        img = f3.halacao(img)
        img = f3.marca(img)
    elif k < 32:                                                      # vácuo: o ponto de luz some
        img = plano(len(PLANOS) - 1).copy()
        u = sstep((k - 31) / .9)
        r = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2)
        img = np.zeros((H, W, 3), np.float32) + PRE * .5
        img = 1 - (1 - img) * (1 - np.exp(-(r / (10 + 20 * u)) ** 2)[..., None] * (1 - u) * np.array([1, .9, .8]))
    elif t < CART:
        s = seg_at(k)
        img, m = f2.img_seg(s, t)
        o = s[4]
        tl = t - bt(s[0])
        if 32 <= k < 40:
            img = f3.empilha(img, 'AMANHÃ.', 200, bt(32), t, 1300, n=3, apaga_meio=True, cor=CRE)
        elif 40 <= k < 46:
            img = f3.empilha(img, 'EXPANSÃO CAMP', 112, bt(40), t, 150, n=3, lado='cima', eco=.06)
        if o.get('sil') and tl < 3 / FPS and m is not None:
            img = img * (1 - m[..., None]) + m[..., None]
        if tl < 1 / FPS and not o.get('sil') and s[0] not in (46,):
            img = np.clip(img * 1.2 + .06, 0, 1)
        if s[0] == 46:
            v = expo((k - 46) / 2.0)
            s_ = math.exp(math.log(12) * (1 - v) + math.log(S_CART) * v)
            C_ = np.array([W / 2, H / 2]) + (C_CART - np.array([W / 2, H / 2])) * v
            img = janela(img, s_, s_, C_, tempo_txt=0, extr=min(1, v * 1.5) * .6)
        dd = t - bt(32) - 3 / FPS
        if 0 <= dd < .35:
            img = f3.soco(img, .14 * (1 - dd / .35))
            img = np.roll(img, int(22 * math.exp(-dd / .07) * math.sin(dd * 80)), 0)
        if not (o.get('sil') and tl < 3 / FPS):
            img = f3.halacao(img)
        if not (s[0] == 46 and k > 46.6):
            img = f3.marca(img)
    else:
        img = cartela(t - CART)
    if t > DUR - .9:
        img = img * max(0, (DUR - t) / .9)
    img = img * f3.VIG + f3.GRAIN[fi % 8]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


CBG = None
ULT = None


def cartela(td):
    global CBG, ULT
    if CBG is None:
        bg = np.zeros((H, W, 3), np.float32) + np.array([.04, .08, .1])
        g = np.clip(1 - np.sqrt(((xx - W / 2) / 900) ** 2 + ((yy - 900) / 900) ** 2), 0, 1)[..., None]
        bg = bg + g * np.array([.03, .09, .11])
        for y in (60, 330, 600):
            a = f3.place(f3.tm('CAMP', 330, -.03), -20, y)
            bg = bg * (1 - a[..., None] * .5) + np.array([.07, .16, .19]) * a[..., None] * .5
        CBG = bg
        ULT, _ = f2.img_foto('a043', SEG[-1][4], 1.0)
    img = CBG.copy()
    a1 = f3.place(G_CART, X_CART, Y_CART)
    vira = sstep(td / .4)
    img = img * (1 - a1[..., None]) + (ULT * (1 - vira) + CRE * vira) * a1[..., None]
    p = expo((td - .05) / .35)
    d = DIA
    if p < .98:
        d = np.asarray(Image.fromarray((d * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur((1 - p) * 18))).astype(np.float32) / 255
    a = f3.place(d, X_CART + G_CART.shape[1] + GAP, Y_CART) * p
    img = img * (1 - a[..., None]) + CRE * a[..., None]
    sm = f3.tm('FALTAM', 92, -.01)
    a = f3.place(sm, X_CART + 6, Y_CART - sm.shape[0] - 14) * p
    img = img * (1 - a[..., None]) + LAR * a[..., None]
    fy = Y_CART + G_CART.shape[0] + 110
    luz = np.exp(-(((xx - W / 2) / 330) ** 6) - ((yy - fy) / 46) ** 2)[..., None]
    luz2 = np.exp(-(((xx - W / 2) / 460) ** 2) - ((yy - fy) / 150) ** 2)[..., None]
    img = 1 - (1 - img) * (1 - (luz * np.array([1, .9, .78]) * .95 + luz2 * LAR * .35) * expo((td - .1) / .5))
    q = expo((td - .35) / .3)
    for txt, s, y, cor in (('EXPANSÃO CAMP  ·  NOVA CONTAGEM', 30, fy + 130, CRE * .8),
                           ('4 · 5 · 6 DE DEZEMBRO', 54, fy + 180, CRE),
                           ('SÍTIO RETIRO DAS PEDRAS  ·  RAVENA, SABARÁ/MG', 26, fy + 262, CRE * .75)):
        m = f3.tmask(txt, f3.fnt('Inter.ttf', s, 'ExtraBold' if s > 40 else 'SemiBold'), 2)
        a = f3.place(m, (W - m.shape[1]) // 2, y) * q
        img = img * (1 - a[..., None]) + cor * a[..., None]
    r = expo((td - 3.0) / .3)
    if r > 0:
        m = f3.tmask('@expansao_nova_contagem', f3.fnt('Inter.ttf', 44, 'Bold'), 1)
        a = f3.place(m, (W - m.shape[1]) // 2, 520) * r
        img = img * (1 - a[..., None]) + CRE * a[..., None]
        m = f3.tmask('manda pra quem vai com você', f3.fnt('InstrumentSerif-Italic.ttf', 54))
        a = f3.place(m, (W - m.shape[1]) // 2, 590) * r
        img = img * (1 - a[..., None]) + LAR * a[..., None]
    return img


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
        p.stdin.write(frame(fi).tobytes())
        if fi % 150 == 0:
            print(f'{fi}/{NF}', flush=True)
    p.stdin.close()
    p.wait()
    print('pronto', OUT, round(DUR, 2))
