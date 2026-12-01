"""FALTAM 2 — Expansão Camp (2/12). Vertical 1080×1920, 30 fps, ~25 s. Plano: camp/contagem/faltam2/PLANO.md
Ideia única: O "2" É UMA JANELA. Quadro 0: um "2" gigante (placa com espessura) e as lembranças passando DENTRO dele;
a câmera atravessa o número e cai dentro da foto. No fim a câmera recua e a última imagem volta a caber no "2" da cartela
(o fim chama o começo: replay). Entre um e outro: ORAR · CANTAR · (2024 | 2025 em tela dividida) · JUNTOS.
Reaproveita a cor, a tipografia e os efeitos do Faltam 3 (faltam3.py), para a série ter a mesma cara.
uso: python3 camp/contagem/faltam2/faltam2.py saida.mp4 [audio.wav]   |   PREVIA=0.1,3.5 → PNGs
"""
import importlib.util
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageFilter

_sp = importlib.util.spec_from_file_location('f3', 'camp/contagem/faltam3/faltam3.py')
f3 = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(f3)
f3.MK = 'camp/contagem/faltam2/recortes/'
W, H, FPS, P, bt = f3.W, f3.H, f3.FPS, f3.P, f3.bt
OUT = sys.argv[1]
AUD = sys.argv[2] if len(sys.argv) > 2 else None
CART = bt(48)
DUR = CART + 6.4
NF = int(DUR * FPS)
CRE, LAR, NAVY, PRE = f3.CRE, f3.LAR, f3.NAVY, f3.PRE
xx, yy = f3.xx, f3.yy
expo, sstep = f3.expo, f3.sstep

# ---------------- o "2" (lettering em placa) ----------------
G = f3.tm('2', 1500, 0)                                   # máscara do algarismo (alta resolução)
GH, GW = G.shape
G_IMG = Image.fromarray((G * 255).astype(np.uint8))
FAL = f3.tm('FALTAM', 150, -.02)
FAL_IMG = Image.fromarray((FAL * 255).astype(np.uint8))
FAL_OFF = (8, -FAL.shape[0] - 46)                          # FALTAM em cima do 2, alinhado à esquerda (no plano do 2)
A = np.array([GW * .52, GH * .9])                         # ponto de entrada: a barra de baixo do 2 (parte mais grossa)
C0 = np.array([(W - GW) / 2 + A[0], 330 + 140 + A[1]])    # 2 centrado (topo em ~470 px)
# cartela: "2" + "DIAS" desenhados separados (o 2 é a janela que vira letra)
S_CART = 300 / 1500
G_CART = f3.tm('2', 300, 0)
DIAS = f3.tm('DIAS', 300, -.03)
GAP = 64
X_CART = (W - (G_CART.shape[1] + GAP + DIAS.shape[1])) // 2
Y_CART = 900
C_CART = np.array([X_CART + A[0] * S_CART, Y_CART + A[1] * S_CART])


def warp(img, s, C, off=(0, 0)):
    """plano do 2 → tela: tela = C + s·(q − A), q no plano (com deslocamento off)."""
    a = 1 / s
    c = A[0] - C[0] / s - off[0]
    f = A[1] - C[1] / s - off[1]
    return np.asarray(img.transform((W, H), Image.AFFINE, (a, 0, c, 0, a, f), Image.BILINEAR)).astype(np.float32) / 255


def janela(foto_img, s, C, tempo_txt=1.0, blur_s=None, extr=1.0):
    """compõe: fundo escuro + luz que vaza da janela + lateral da placa + foto dentro do 2 + aresta de luz + FALTAM."""
    if blur_s:                                            # borrão de movimento no zoom: média de algumas escalas
        face = sum(warp(G_IMG, si, Ci) for si, Ci in blur_s) / len(blur_s)
    else:
        face = warp(G_IMG, s, C)
    bg = np.zeros((H, W, 3), np.float32) + np.array([.035, .055, .07])
    bg = bg + np.clip(1 - np.sqrt(((xx - W / 2) / 900) ** 2 + ((yy - C[1]) / 1100) ** 2), 0, 1)[..., None] * np.array([.02, .05, .065])
    # luz que sai da janela e cai no fundo (a fonte é a própria foto)
    small = Image.fromarray((np.clip(foto_img * face[..., None], 0, 1) * 255).astype(np.uint8)).resize((W // 8, H // 8))
    halo = np.asarray(small.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    bg = 1 - (1 - bg) * (1 - halo * .55)
    # espessura da placa: cópias deslocadas para baixo/direita, mais escuras quanto mais fundo
    if extr > 0:
        lado = np.zeros((H, W), np.float32)
        d = max(1.0, 2.4 * min(s, 2.5))
        for i in range(14, 0, -1):
            sh = np.roll(np.roll(face, int(i * d * .55 * extr), 1), int(i * d * extr), 0)
            lado = np.maximum(lado, sh * (1 - i / 18))
        lado = lado * (1 - face)
        cor_l = np.array([.09, .13, .17]) + np.array([.10, .07, .05]) * (1 - np.clip(lado, 0, 1))[..., None] * 0
        bg = bg * (1 - (lado > 0)[..., None] * .92) + cor_l * lado[..., None]
    img = bg * (1 - face[..., None]) + foto_img * face[..., None]
    # aresta de luz fina na borda de cima/esquerda da face (vidro pegando a luz da foto)
    if not blur_s:                                        # no zoom a aresta faria linhas-fantasma: só com o 2 parado
        aresta = np.clip(face - np.roll(np.roll(face, 3, 0), 2, 1), 0, 1)
        img = 1 - (1 - img) * (1 - aresta[..., None] * CRE * .75)
    if tempo_txt > 0:
        t_ = warp(FAL_IMG, s, C, FAL_OFF) * tempo_txt
        img = img * (1 - t_[..., None]) + CRE * t_[..., None]
    return img


# ---------------- material ----------------
RAJ = [('y057', .42), ('a044', .5), ('y219', .72), ('a063', .5), ('y074', .4), ('a031', .35), ('y060', .3), ('y172', .45),
       ('a050', .5), ('y097', .6), ('a032', .4)]
PAR = [('y077', 'a031'), ('y136', 'a043'), ('y074', 'a044'), ('y172', 'a050'), ('y218', 'a032'), ('y060', 'a063'),
       ('y097', 'a008'), ('y153', 'a010'), ('y167', 'a033'), ('y147', 'a005')]
# (k0, k1, tipo, nome, opções)
SEG = [(8, 12, 'foto', 'y226', dict(cx=.3, cy=.45)),          # ORAR (o zoom do 2 cai aqui)
       (12, 14, 'foto', 'y225', dict(cx=.36, cy=.45)),
       (14, 16, 'foto', 'y224', dict(cx=.62, cy=.4)),
       (16, 18, 'video', 'L3', dict(t0=1.2)),                                         # CANTAR
       (18, 20, 'foto', 'y057', dict(cx=.42, cy=.45, atras='CANTAR.', ty=300)),
       (20, 22, 'foto', 'y119', dict(cx=.5, cy=.5, sil=True)),
       (22, 24, 'foto', 'y138', dict(cx=.5, cy=.45)),
       (32, 36, 'foto', 'y212', dict(cx=.5, cy=.55, sil=True)),   # JUNTOS (drop)
       (36, 38, 'foto', 'y213', dict(cx=.5, cy=.5)),
       (38, 40, 'foto', 'y218', dict(cx=.78, cy=.5, zoom=1.35)),
       (40, 42, 'video', 'L2', dict(t0=6.5)),                                         # refrão
       (42, 43, 'foto', 'y074', dict(cx=.4)),
       (43, 44, 'foto', 'a044', dict(cx=.5)),
       (44, 45, 'video', 'L1', dict(t0=4.0)),
       (45, 46, 'foto', 'y060', dict(cx=.3)),
       (46, 48, 'foto', 'a031', dict(cx=.35, cy=.5))]                                  # a câmera recua até o 2 da cartela


def seg_at(k):
    for s in SEG:
        if s[0] <= k < s[1]:
            return s
    return None


def img_foto(nome, o, u, z0=1.0):
    arr, box, size, dp = f3.foto(nome, o.get('cx', .5), o.get('cy', .45), o.get('zoom', 1.0))
    z = z0 * (1.0 + .05 * u)
    m = None
    if o.get('atras') or o.get('sil'):
        m = f3.mascara(nome, box, size)
        if m.shape[:2] != arr.shape[:2]:
            m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((arr.shape[1], arr.shape[0]))).astype(np.float32) / 255
    if dp is not None:
        src = arr if m is None else np.concatenate([arr, m[..., None]], -1)
        r = f3.warp25(src, dp, u, z)
    else:
        src = arr if m is None else np.concatenate([arr, m[..., None]], -1)
        r = f3.enquadra(src, z) if m is None else np.concatenate([f3.enquadra(arr, z), f3.enquadra(np.repeat(m[..., None], 3, -1), z)[..., :1]], -1)
    if m is None:
        return r, None
    return r[..., :3], r[..., 3]


def img_seg(s, t):
    k0, k1, tipo, nome, o = s
    tl = t - bt(k0)
    dur = bt(k1) - bt(k0)
    if tipo == 'video':
        fr = f3.video(nome, o.get('t0', 0), dur)
        a = f3.look(fr[min(int(tl * FPS), len(fr) - 1)].astype(np.float32) / 255)
        return f3.enquadra(a, 1 + .04 * tl / max(dur, .1)), None
    return img_foto(nome, o, tl / dur)


# ---------------- tela dividida 2024 | 2025 ----------------
PCACHE = {}


def painel(nome, cx=.5):
    if nome not in PCACHE:
        im = Image.open(f3.A + ('a2025/' if nome[0] == 'a' else 'y2024/') + nome + '.jpg').convert('RGB')
        w, h = im.size
        ch = h
        cw = ch * W / (H / 2)
        if cw > w:
            cw = w; ch = cw * (H / 2) / W
        x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = (h - ch) * .45
        c = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((int(W * 1.06), int(H / 2 * 1.06)), Image.LANCZOS)
        PCACHE[nome] = f3.look(np.asarray(c).astype(np.float32) / 255)
    return PCACHE[nome]


def dividida(t):
    k = t / P
    # trocas: 24..28 a cada batida, 28..30.5 a cada meia batida
    if k < 28:
        i = int(k - 24); k_ini = 24 + i
    else:
        i = 4 + int((k - 28) / .5); k_ini = 28 + (i - 4) * .5
    i = min(i, len(PAR) - 1)
    top, bot = PAR[i]
    dt = t - bt(k_ini)
    abre = expo((t - bt(24)) / .22)                        # a linha de luz se abre em duas telas
    fecha = 1 - sstep((t - bt(30.5)) / (bt(31) - bt(30.5)))  # e fecha de volta na linha
    hh = int(H / 2 * abre * fecha)
    img = np.zeros((H, W, 3), np.float32) + PRE * .5
    for j, nome in enumerate((top, bot)):
        p = painel(nome)
        ph, pw = p.shape[:2]
        u = min(1, dt / .4)
        ox = int((pw - W) / 2 + (pw - W) / 2 * (.6 - u * .6) * (1 if j == 0 else -1))
        cut = p[(ph - H // 2) // 2:(ph - H // 2) // 2 + H // 2, ox:ox + W]
        sl = int((1 - expo(dt / .12)) * 140) * (1 if j == 0 else -1) if dt < .12 and i > 0 else 0   # entra deslizando
        cut = np.roll(cut, sl, 1)
        if sl:
            cut = f3.hblur(cut, abs(sl) // 3)
        if hh > 0:
            if j == 0:
                img[H // 2 - hh:H // 2] = cut[H // 2 - hh:]
            else:
                img[H // 2:H // 2 + hh] = cut[:hh]
    # rótulos
    if hh > 120:
        img = f3.pequeno(img, '2024', 40, 46, H // 2 - hh + 40, .9)
        img = f3.pequeno(img, '2025', 40, 46, H // 2 + 40, .9)
    # a linha de luz (fonte de luz real do quadro)
    img = linha(img, H // 2, 1.0)
    return img


def linha(img, y, forca, x0=0, x1=W):
    g = np.exp(-((yy - y) / 2.2) ** 2) + np.exp(-((yy - y) / 26) ** 2) * .35 + np.exp(-((yy - y) / 120) ** 2) * .1
    g = g * ((xx >= x0) & (xx <= x1))
    return 1 - (1 - img) * (1 - (g * forca)[..., None] * np.array([1, .93, .84]))


def ponto(img, t):
    """31–32: a linha encolhe até um ponto de luz e some (o vácuo antes do refrão)."""
    u = sstep((t - bt(31)) / (bt(31.75) - bt(31)))
    meia = (1 - u) * W / 2
    img = linha(img, H // 2, 1 - .3 * u, W / 2 - meia, W / 2 + meia)
    r = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2)
    pt = np.exp(-(r / (6 + 30 * u)) ** 2) * u * (1 - sstep((t - bt(31.8)) / (bt(32) - bt(31.8))))
    return 1 - (1 - img) * (1 - pt[..., None] * np.array([1, .9, .8]))


# ---------------- quadro ----------------
def foto_raj(i, u):
    nome, cx = RAJ[i] if i < len(RAJ) else ('y226', .3)
    arr, box, size, dp = f3.foto(nome, cx, .45 if nome != 'y226' else .45)
    return f3.enquadra(arr, 1.04 - .03 * u)


def raj_idx(k):
    if k < 4:
        return int(k / .5), (k % .5) / .5
    if k < 7:
        return 8 + int(k - 4), k - int(k)
    return len(RAJ), (k - 7)


def frame(fi):
    t = fi / FPS
    k = t / P
    if k < 8:                                                         # ---- O 2 JANELA ----
        i, u = raj_idx(k)
        if i >= len(RAJ):                                             # última: a foto de ORAR (o zoom cai nela)
            dentro, _ = img_foto('y226', SEG[0][4], 0)
        else:
            dentro = foto_raj(i, u)
            if u * (.5 if k < 4 else 1) * P < 1 / FPS and i > 0:      # flash curtinho no corte, só dentro do 2
                dentro = np.clip(dentro * 1.3 + .06, 0, 1)
        e_push = k / 7
        s_base = 1.0 + .06 * sstep(e_push)
        if k < 7:
            img = janela(dentro, s_base, C0)
        else:                                                          # atravessa o 2
            def sc(kk):
                v = min(1.0, max(0.0, kk - 7)) ** 1.8               # acelera até a batida 8 (zoom exponencial)
                return s_base * math.exp(math.log(14) * v), C0 + (np.array([W / 2, H / 2]) - C0) * sstep(v)
            ks = [k - j * .018 for j in range(7)]
            s1, C1 = sc(k)
            img = janela(dentro, s1, C1, tempo_txt=1 - expo((k - 7) / .5), blur_s=[sc(kk) for kk in ks],
                         extr=0 if k > 7.08 else 1.0)
        if k < 1.2:                                                   # o 2 acende no quadro 0 (já visível, só brilha)
            img = 1 - (1 - img) * (1 - (1 - k / 1.2) * .12)
        img = f3.marca(img)
        s = None
    elif t < CART:
        s = seg_at(k)
        if 24 <= k < 31:
            img = dividida(t)
        elif 31 <= k < 32:
            img = np.zeros((H, W, 3), np.float32) + PRE * .5
            img = ponto(img, t)
        else:
            img, m = img_seg(s, t)
            o = s[4]
            tl = t - bt(s[0])
            # texto
            if o.get('atras'):
                cor = f3.CRE if o['atras'] == 'JUNTOS.' else None
                base = img.copy()
                y_ = o.get('ty', 200)
                lado = 'cima' if y_ < 900 else 'baixo'
                img = f3.empilha(img, o['atras'], 200 if len(o['atras']) < 7 else 178, bt(s[0]), t, y_, n=3, lado=lado, cor=cor,
                                 apaga_meio=(o['atras'] == 'JUNTOS.'))
                if m is not None:                                    # a pessoa fica NA FRENTE da palavra
                    img = img * (1 - m[..., None]) + base * m[..., None]
                img = f3.pequeno(img, '2 DIAS PRA', 40, 50, (y_ - 60) if lado == 'cima' else y_ - 60, .9)
            elif 8 <= k < 16:
                img = f3.pequeno(img, '2 DIAS PRA', 40, 50, 110, .9)
                img = f3.empilha(img, 'ORAR.', 200, bt(8), t, 170, n=3, lado='cima')
            elif 16 <= k < 24:
                img = f3.pequeno(img, '2 DIAS PRA', 40, 50, 240, .9)
                img = f3.empilha(img, 'CANTAR.', 178, bt(16), t, 300, n=3, lado='cima')
            elif 32 <= k < 40:
                img = f3.pequeno(img, '2 DIAS', 40, 50, 1120, .9)
                img = f3.empilha(img, 'JUNTOS.', 200, bt(32), t, 1180, n=3, apaga_meio=True, cor=CRE)
            elif 40 <= k < 46:
                img = f3.empilha(img, 'EXPANSÃO CAMP', 112, bt(40), t, 150, n=3, lado='cima', eco=.06)
            # silhueta branca nos 3 primeiros quadros
            if o.get('sil') and tl < 3 / FPS and m is not None:
                img = img * (1 - m[..., None]) + m[..., None]
            # corte: flash curto
            if tl < 1 / FPS and not o.get('sil') and s[0] not in (8, 16, 40, 46):
                img = np.clip(img * 1.2 + .06, 0, 1)
            # 46–48: a câmera recua e a imagem volta a caber no "2" da cartela
            if s[0] == 46:
                v = expo((k - 46) / 2.0)
                s_ = 12 * (1 - v) + S_CART * v
                s_ = math.exp(math.log(12) * (1 - v) + math.log(S_CART) * v)
                C_ = np.array([W / 2, H / 2]) + (C_CART - np.array([W / 2, H / 2])) * v
                img = janela(img, s_, C_, tempo_txt=0, extr=min(1, v * 1.5) * .6)
        # cortina de luz (troca de seção 16 e 40): linha clara varrendo, a cena nova vem atrás dela
        for kb, vert in ((16, False), (40, True)):
            dq = t - bt(kb)
            if -1 / FPS <= dq < 5 / FPS:
                p = sstep((dq + 1 / FPS) / (6 / FPS))
                img = linha(img, int(H * p), 1.2) if not vert else img
        # refrão: impacto (depois da silhueta)
        dd = t - bt(32) - 3 / FPS
        if 0 <= dd < .35:
            img = f3.soco(img, .14 * (1 - dd / .35))
            img = np.roll(img, int(22 * math.exp(-dd / .07) * math.sin(dd * 80)), 0)
        img = f3.risco(img, (t - bt(40)) / .5, 1240)
        if s is None or not (s[4].get('sil') and t - bt(s[0]) < 3 / FPS):
            img = f3.halacao(img)
        if not (s is not None and s[0] == 46 and k > 46.6):
            img = f3.marca(img)
    else:
        img = cartela(t - CART)
    if t > DUR - .9:
        img = img * max(0, (DUR - t) / .9)
    img = img * f3.VIG + f3.GRAIN[fi % 8]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


# ---------------- cartela (mesma da série; o 2 chega da janela e vira letra) ----------------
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
        ULT, _ = img_foto('a031', SEG[-1][4], 1.0)
    img = CBG.copy()
    # o 2: no começo ainda mostra a foto (janela), em 0,4 s vira creme
    a2 = f3.place(G_CART, X_CART, Y_CART)
    vira = sstep(td / .4)
    dentro = ULT * (1 - vira) + CRE * vira
    img = img * (1 - a2[..., None]) + dentro * a2[..., None]
    p = expo((td - .05) / .35)
    d = DIAS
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
            '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(NF):
        p.stdin.write(frame(fi).tobytes())
        if fi % 150 == 0:
            print(f'{fi}/{NF}', flush=True)
    p.stdin.close()
    p.wait()
    print('pronto', OUT, round(DUR, 2))
