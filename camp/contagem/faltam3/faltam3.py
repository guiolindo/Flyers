"""FALTAM 3 — Expansão Camp (1/12). Vertical 1080×1920, 30 fps, ~25 s.
Linguagem da contagem do evento nacional (referencias/expansao-nacional/ANALISE-CONTAGEM-NACIONAL.md):
rajadas de microcortes de FOTOS (câmera boa) alternadas com rostos segurados; poucas frases empilhadas em grotesca pesada,
cortadas pela borda, na cor da cena; silhueta branca no tempo forte; imagem escura e dessaturada (azul × laranja) com grão;
cartela final parada em silêncio. Conceito do Guilherme: REBOBINAR as lembranças (retiros de 2024/2025) até hoje.
Música: TRILHA PRÓPRIA (camp/contagem/musica/compor_trilha.py), sem corte seco: o acorde final se desfaz no reverb.
uso: python3 camp/contagem/faltam3/faltam3.py saida.mp4 [audio.wav]   |   PREVIA=0.1,3.5 → PNGs
"""
import json
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
AUD = sys.argv[2] if len(sys.argv) > 2 else None
W, H, FPS = 1080, 1920, 30
B = json.load(open('camp/hoje/beats_hoje.json'))
P = B['beats_rel'][1] - B['beats_rel'][0]                # período da batida (~0,392 s)
K0 = 32                                                  # a música começa na batida 32 (início da subida)
def bt(k):
    return k * P
CART = bt(48)                                            # cartela
DUR = CART + 6.4
NF = int(DUR * FPS)
F = os.path.expanduser('~/.local/share/fonts/')
A = 'assets/camp/07_albuns/'
VD = 'assets/camp/08_videos_pc/retiro_'
MK = 'camp/contagem/faltam3/recortes/'
LAR, CRE, NAVY, PRE = np.array([226, 99, 42]) / 255, np.array([246, 236, 220]) / 255, np.array([29, 42, 56]) / 255, np.array([11, 13, 16]) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rng = np.random.default_rng(3)


def sstep(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def expo(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - 2 ** (-10 * t) if t < 1 else 1.0


# ---------- cor: escuro, dessaturado, sombra azul × luz laranja, verde de parede neutralizado ----------
def look(a):
    mx, mn = a.max(-1), a.min(-1)
    sat = (mx - mn) / (mx + 1e-6)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    verde = np.clip((g - np.maximum(r, b)) / .1, 0, 1) * np.clip(sat / .2, 0, 1)
    L = (a * [.3, .59, .11]).sum(-1, keepdims=True)
    a = a * (1 - verde[..., None] * .85) + L * np.array([1.0, .97, .9]) * verde[..., None] * .85
    a = L + (a - L) * .72                                                       # dessatura
    a = np.clip((a - .5) * 1.18 + .44, 0, 1)                                     # contraste, tudo mais escuro
    sh = np.clip(1 - L / .42, 0, 1) ** 1.3
    a = a * (1 - sh * .32) + np.array([.07, .13, .19]) * sh * .32                 # sombras azul-petróleo
    hi = np.clip((L - .45) / .55, 0, 1) ** 1.5
    a = a + hi * (np.array([1.0, .78, .56]) - .85) * .22                         # luzes quentes
    a = a * .9 + .025                                                           # preto levantado (filme)
    return np.clip(a, 0, 1)


def crop916(im, cx=.5, cy=.45, zoom=1.0, rot=0):
    if rot:
        im = im.rotate(rot, expand=True)
    w, h = im.size
    ch = h / zoom
    cw = ch * 9 / 16
    if cw > w:
        cw = w / zoom
        ch = cw * 16 / 9
    x0 = min(max(cx * w - cw / 2, 0), w - cw)
    y0 = min(max(cy * h - ch / 2, 0), h - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))), (x0, y0, cw, ch)


CACHE = {}


def foto(nome, cx=.5, cy=.45, zoom=1.0, rot=0, push=.06):
    """foto pronta em ~1,12× (para o push-in), já com a cor."""
    key = (nome, cx, cy, zoom, rot)
    if key not in CACHE:
        im = Image.open(A + ('a2025/' if nome[0] == 'a' else 'y2024/') + nome + '.jpg').convert('RGB')
        c, box = crop916(im, cx, cy, zoom, rot)
        c = c.resize((int(W * (1 + push)), int(H * (1 + push))), Image.LANCZOS)
        dp = None
        pp = MK + nome + '_prof.png'
        if os.path.exists(pp) and not rot:
            dm = Image.open(pp).resize(im.size, Image.BICUBIC)
            x0, y0, cw, ch = box
            dm = dm.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC)
            dp = np.asarray(dm).astype(np.float32) / 65535
            dp = np.asarray(Image.fromarray((dp * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
        CACHE[key] = (look(np.asarray(c).astype(np.float32) / 255), box, im.size, dp)
    return CACHE[key]


def enquadra(arr, z, dx=0.0, dy=0.0):
    h0, w0 = arr.shape[:2]
    cw, ch = int(w0 / z * (W / w0) * (w0 / W)), int(h0 / z)
    cw = int(W * (w0 / W) / z * (1 / (w0 / W)) * (w0 / W))
    cw, ch = int(w0 / z), int(h0 / z)
    x0 = int((w0 - cw) / 2 + dx * (w0 - cw) / 2)
    y0 = int((h0 - ch) / 2 + dy * (h0 - ch) / 2)
    c = arr[y0:y0 + ch, x0:x0 + cw]
    if c.shape[:2] != (H, W):
        c = np.asarray(Image.fromarray((c * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    return c


def video(nome, t0, dur):
    key = ('v', nome, t0)
    if key not in CACHE:
        p = VD + nome + '.mp4'
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(dur + .2), '-i', p, '-vf',
                              f'scale={int(W * 1.08)}:{int(H * 1.08)}:force_original_aspect_ratio=increase,crop={int(W * 1.08)}:{int(H * 1.08)},fps={FPS}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        CACHE[key] = np.frombuffer(raw, np.uint8).reshape(-1, int(H * 1.08), int(W * 1.08), 3)
    return CACHE[key]


def mascara(nome, box, size):
    """máscara da pessoa (recorte birefnet) no mesmo enquadramento da foto."""
    key = ('m', nome)
    if key not in CACHE:
        m = Image.open(MK + nome + '_mascara.png').convert('L')
        x0, y0, cw, ch = box
        m = m.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((int(W * 1.06), int(H * 1.06)), Image.LANCZOS)
        CACHE[key] = np.asarray(m).astype(np.float32) / 255
    return CACHE[key]


# ---------- tipografia: grotesca pesada, empilhada em eco, cortada pela borda, cor da cena ----------
def fnt(nome, s, v=None):
    f = ImageFont.truetype(F + nome, int(s))
    if v:
        f.set_variation_by_name(v)
    return f


def tmask(txt, f, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    ws = [d.textlength(ch, font=f) for ch in txt]
    bb = d.textbbox((0, 0), txt, font=f)
    m = Image.new('L', (int(sum(ws) + track * max(len(txt) - 1, 0)) + 80, bb[3] + 80), 0)
    dm = ImageDraw.Draw(m)
    x = 40
    for ch, cw in zip(txt, ws):
        dm.text((x, 30), ch, font=f, fill=255)
        x += cw + track
    return np.asarray(m.crop(m.getbbox())).astype(np.float32) / 255


GROT = lambda s: fnt('Inter.ttf', s, 'Black')
TXT = {}


def tm(txt, s, track=-.02):
    k = (txt, s)
    if k not in TXT:
        TXT[k] = tmask(txt, GROT(s), int(s * track))
    return TXT[k]


def place(m, x, y):
    a = np.zeros((H, W), np.float32)
    h, w = m.shape
    y0, y1, x0, x1 = max(y, 0), min(y + h, H), max(x, 0), min(x + w, W)
    if y1 > y0 and x1 > x0:
        a[y0:y1, x0:x1] = m[y0 - y:y1 - y, x0 - x:x1 - x]
    return a


def cor_cena(img):
    """cor do texto tirada da cena: média das luzes, puxada para claro pastel (como no nacional)."""
    L = (img * [.3, .59, .11]).sum(-1)
    m = L > np.percentile(L, 80)
    c = img[m].mean(0) if m.any() else CRE
    c = c / (c.max() + 1e-6)
    return np.clip(c * .55 + CRE * .45, 0, 1)


def empilha(img, txt, s, t_in, t, y, x=46, n=3, lado='baixo', cor=None, eco=.09, apaga_meio=False):
    """a mesma frase n vezes, uma embaixo da outra, acendendo em sequência (eco); cortada pela borda."""
    m = tm(txt, s)
    cor = cor_cena(img) if cor is None else cor
    lh = int(m.shape[0] * 1.06)
    for i in range(n):
        p = expo((t - t_in - i * eco) / .12)
        if p <= 0:
            continue
        op = p * (.35 if (apaga_meio and i == 1) else (1.0 if i == (n - 1 if lado == 'baixo' else 0) else .78))
        a = place(m, x, y + i * lh) * op
        if p < .98:                                                       # entra desfocado
            a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur((1 - p) * 16))).astype(np.float32) / 255
        img = img * (1 - a[..., None]) + cor * a[..., None]
    return img


def pequeno(img, txt, s, x, y, op=1.0, cor=None):
    a = place(tmask(txt, fnt('Inter.ttf', s, 'Bold'), 2), x, y) * op
    return img * (1 - a[..., None]) + (CRE if cor is None else cor) * a[..., None]


GRAIN = [rng.normal(0, .035, (H, W, 1)).astype(np.float32) for _ in range(8)]
VIG = np.clip(1.32 - np.sqrt(((xx / W - .5) * 1.1) ** 2 + (yy / H - .5) ** 2) * 1.2, .5, 1)[..., None]


def hblur(img, r):
    r = int(r)
    if r < 2:
        return img
    c = np.cumsum(np.pad(img, ((0, 0), (r, r), (0, 0)), mode='edge'), axis=1)
    return (c[:, 2 * r:] - c[:, :-2 * r]) / (2 * r)


def marca(img, op=.85):
    """marca d'água fixa (como o @ do nacional): ícone simples + @ no canto de cima à direita."""
    a = place(tmask('@expansao_nova_contagem', fnt('Inter.ttf', 20, 'SemiBold'), 1), W - 330, 92) * op
    img = img * (1 - a[..., None]) + CRE * a[..., None]
    ic = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(ic)
    d.rounded_rectangle((W - 372, 86, W - 344, 114), radius=8, outline=255, width=3)
    d.ellipse((W - 364, 94, W - 352, 106), outline=255, width=3)
    a = np.asarray(ic).astype(np.float32) / 255 * op
    return img * (1 - a[..., None]) + CRE * a[..., None]


# ---------- linha do tempo (batidas relativas ao início do vídeo) ----------
RAJ1 = ['y044', 'a015', 'y041', 'a045', 'y150', 'a017', 'y151', 'a036', 'a070', 'y235', 'a066', 'y214']
RAJ2 = ['a016', 'y036', 'a046', 'y043', 'a018', 'a035', 'y210', 'a047', 'y035', 'a048']
# (k0, k1, tipo, fonte, opções)
SEG = []
for i in range(8):                                                    # 0–4: meia batida cada
    SEG.append((i * .5, i * .5 + .5, 'foto', RAJ1[i], {}))
for i in range(4):                                                    # 4–8: uma batida cada
    SEG.append((4 + i, 5 + i, 'foto', RAJ1[8 + i], {}))
SEG += [(8, 12, 'foto', 'a004', dict(cx=.5, cy=.32, zoom=1.25)),       # PALAVRA
        (12, 14, 'foto', 'a023', dict(cx=.42, cy=.45)),
        (14, 16, 'foto', 'y158', dict(cx=.5, cy=.4)),
        (16, 20, 'video', 'L2', dict(t0=2.4)),                         # ADORAÇÃO
        (20, 22, 'foto', 'y145', dict(cx=.5, cy=.4, sil=True)),
        (22, 24, 'foto', 'y137', dict(cx=.5, cy=.38))]
for i in range(4):                                                    # 24–28: uma batida
    SEG.append((24 + i, 25 + i, 'foto', RAJ2[i], {}))
for i in range(6):                                                    # 28–31: meia batida
    SEG.append((28 + i * .5, 28.5 + i * .5, 'foto', RAJ2[4 + i], {}))
SEG += [(31, 32, 'preto', None, {}),                                  # respiro antes do drop
        (32, 36, 'foto', 'y217', dict(cx=.5, cy=.5, sil=True)),         # COMUNHÃO (drop)
        (36, 38, 'foto', 'y216', dict(cx=.5, cy=.5, sil=True)),
        (38, 40, 'foto', 'y215', dict(cx=.5, cy=.45)),
        (40, 42, 'video', 'L5', dict(t0=3.0)),                         # refrão
        (42, 43, 'foto', 'y234', dict(rot=90, cx=.5, cy=.5)),
        (43, 44, 'foto', 'a067', {}),
        (44, 46, 'video', 'L1', dict(t0=4.0)),
        (46, 47, 'foto', 'a071', {}),
        (47, 48, 'foto', 'y242', {})]


def warp25(arr, d, u, z0):
    """2,5D: a câmera entra na foto e o que está perto (pessoas, mãos) avança mais que o fundo (profundidade Depth Anything)."""
    hA, wA = arr.shape[:2]
    e = sstep(u) * .6 + u * .4
    zf = z0 * (1 + e * (.025 + .085 * d))
    X = wA / 2 + (xx - W / 2) * (wA / W) / zf
    Y = hA / 2 + (yy - H / 2) * (hA / H) / zf - 18 * e * (1 - d)
    X = np.clip(X, 0, wA - 1.001); Y = np.clip(Y, 0, hA - 1.001)
    x0 = X.astype(np.int32); y0 = Y.astype(np.int32); fx = (X - x0)[..., None]; fy = (Y - y0)[..., None]
    return (arr[y0, x0] * (1 - fx) * (1 - fy) + arr[y0, x0 + 1] * fx * (1 - fy) + arr[y0 + 1, x0] * (1 - fx) * fy + arr[y0 + 1, x0 + 1] * fx * fy)


def giro(img, ang, n=5):
    """borrão de giro (transição de rotação, como no nacional)."""
    if abs(ang) < .2:
        return img
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    acc = np.zeros_like(img)
    for i in range(n):
        a = ang * (i / (n - 1) - .5)
        acc += np.asarray(im.rotate(a, resample=Image.BILINEAR, expand=False).resize((W, H))).astype(np.float32) / 255
    return acc / n


def soco(img, f, n=5):
    """zoom de impacto com borrão radial (drop)."""
    if f <= 0:
        return img
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    acc = np.zeros_like(img)
    for i in range(n):
        z = 1 + f * (i / (n - 1))
        w2, h2 = int(W * z), int(H * z)
        c = im.resize((w2, h2), Image.BILINEAR).crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
        acc += np.asarray(c).astype(np.float32) / 255
    return acc / n


def rebobina_fx(img, fi):
    """só no rebobinar: separação de cor + faixa tremendo + linhas finas (fita)."""
    r = rng.integers(4, 9)
    out = img.copy()
    out[..., 0] = np.roll(img[..., 0], r, 1); out[..., 2] = np.roll(img[..., 2], -r, 1)
    y0 = int((fi * 137) % H); h = 40 + (fi * 53) % 120
    out[y0:y0 + h] = np.roll(out[y0:y0 + h], int((fi * 71) % 60) - 30, 1)
    out[::4] *= .9
    return out


LEAK = None


def vazamento(img, k_):
    """flash de luz quente de 1–2 quadros nas trocas de seção (pack Light Leak, modo tela)."""
    global LEAK
    if LEAK is None:
        LEAK = np.asarray(Image.open('assets/packs/Overlays de luz — usar em TelaScreen/Resource Boy - Light Leak Overlays/049.jpg')
                          .convert('RGB').resize((W, H))).astype(np.float32) / 255
    return 1 - (1 - img) * (1 - LEAK * k_)


def risco(img, p, y=760):
    """risco de luz horizontal atravessando (como o flare fino do nacional)."""
    if not 0 < p < 1:
        return img
    x = -200 + p * (W + 400)
    g = np.exp(-((yy - y) / 3.5) ** 2) * np.clip(1 - np.abs(xx - x) / 520, 0, 1) ** 2
    g2 = np.exp(-((yy - y) / 40) ** 2) * np.clip(1 - np.abs(xx - x) / 700, 0, 1) ** 2 * .35
    return 1 - (1 - img) * (1 - (g + g2)[..., None] * np.array([1, .72, .45]))


def halacao(img):
    """brilho quente em volta das luzes fortes (halação de filme)."""
    L = (img * [.3, .59, .11]).sum(-1)
    br = np.clip((L - .62) / .38, 0, 1)[..., None] * img
    b = np.asarray(Image.fromarray((br * 255).astype(np.uint8)).resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(7))
                   .resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    return 1 - (1 - img) * (1 - b * np.array([1, .6, .35]) * .35)


def seg_at(k):
    for s in SEG:
        if s[0] <= k < s[1]:
            return s
    return None


def img_seg(s, t):
    k0, k1, tipo, nome, o = s
    tl = t - bt(k0)
    dur = bt(k1) - bt(k0)
    if tipo == 'preto':
        return np.zeros((H, W, 3), np.float32) + PRE * .6
    if tipo == 'video':
        fr = video(nome, o.get('t0', 0), dur)
        i = min(int(tl * FPS), len(fr) - 1)
        a = look(fr[i].astype(np.float32) / 255)
        return enquadra(a, 1 + .04 * tl / max(dur, .1))
    arr, box, size, dp = foto(nome, o.get('cx', .5), o.get('cy', .45), o.get('zoom', 1.0), o.get('rot', 0))
    rebob = k1 <= 8                                                   # na rajada inicial a câmera "volta" (zoom para trás)
    z = 1.06 - .05 * (tl / dur) if rebob else 1.0 + .05 * (tl / dur)
    img = warp25(arr, dp, tl / dur, z) if dp is not None else enquadra(arr, z)
    if o.get('sil') and tl < 3 / FPS:                                 # silhueta branca chapada nos 3 primeiros quadros
        m = mascara(nome, box, size)
        m = enquadra(np.repeat(m[..., None], 3, -1), z * (1.06 / 1.06))[..., 0]
        img = img * (1 - m[..., None]) + np.array([1, 1, 1]) * m[..., None]
    return img


def frame(fi):
    t = fi / FPS
    k = t / P
    if t < CART:
        s = seg_at(k)
        img = img_seg(s, t)
        # corte: 1 quadro de borrão lateral (rebobinar) ou flash curto
        if t - bt(s[0]) < 1 / FPS and s[0] > 0 and not s[4].get('sil'):
            img = hblur(img, 40) if s[1] <= 8 else np.clip(img * 1.25 + .08, 0, 1)
        # ---------- texto ----------
        if k < 8:
            # gancho: FALTAM 3 já no quadro 0, empilhado
            img = empilha(img, 'FALTAM 3', 150, -1.0, t, 1180, n=3, cor=CRE)     # já no quadro 0 (gancho)
            ano = int(round(2026 - min(1, k / 7) * 2))
            img = pequeno(img, f'<<  {ano}', 46, 46, 120, .95)
        elif k < 16:
            img = pequeno(img, '3 DIAS DE', 40, 50, 1290, .9)
            img = empilha(img, 'PALAVRA.', 196, bt(8), t, 1350, n=3)
        elif k < 24:
            img = pequeno(img, '3 DIAS DE', 40, 50, 140, .9)
            img = empilha(img, 'ADORAÇÃO.', 176, bt(16), t, 200, n=3, lado='cima')
        elif 32 <= k < 40:
            img = pequeno(img, '3 DIAS DE', 40, 50, 1290, .9)
            img = empilha(img, 'COMUNHÃO.', 170, bt(32), t, 1350, n=3, apaga_meio=True)
        elif 40 <= k < 48:
            img = empilha(img, 'EXPANSÃO CAMP', 112, bt(40), t, 150, n=3, lado='cima', eco=.06)
        if k < 8:
            img = rebobina_fx(img, fi)
        # transições de giro nas trocas de seção (2 quadros antes + 3 depois)
        for kb in (8, 16, 24, 40):
            dtq = t - bt(kb)
            if -2 / FPS <= dtq < 3 / FPS:
                img = giro(img, 9 * (1 - abs(dtq) * FPS / 3))
                if 0 <= dtq < 2 / FPS:
                    img = vazamento(img, .55)
        # drop: zoom de impacto + tremor (depois da silhueta)
        dd = t - bt(32) - 3 / FPS
        if 0 <= dd < .35:
            img = soco(img, .14 * (1 - dd / .35))
            sh = int(22 * math.exp(-dd / .07) * math.sin(dd * 80))
            img = np.roll(img, sh, 0)
        # riscos de luz atravessando
        img = risco(img, (t - bt(16)) / .5, 700)
        img = risco(img, (t - bt(40)) / .5, 1240)
        if k >= 47.6:
            img = np.clip(img + (k - 47.6) / .4 * .6, 0, 1)
        if not (s[4].get('sil') and t - bt(s[0]) < 3 / FPS):              # a silhueta branca fica limpa (sem brilho em volta)
            img = halacao(img)
        img = marca(img)
    else:
        img = cartela(t - CART)
    if t > DUR - .9:
        img = img * max(0, (DUR - t) / .9)
    img = img * VIG + GRAIN[fi % 8]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


# ---------- cartela (como a do nacional: parada, em silêncio, lettering + faixa de luz + info pequena) ----------
CBG = None


def cartela(td):
    global CBG
    if CBG is None:
        bg = np.zeros((H, W, 3), np.float32) + np.array([.04, .08, .1])
        g = np.clip(1 - np.sqrt(((xx - W / 2) / 900) ** 2 + ((yy - 900) / 900) ** 2), 0, 1)[..., None]
        bg = bg + g * np.array([.03, .09, .11])
        for i, y in enumerate((60, 330, 600)):                          # "CAMP" fantasma gigante repetido
            a = place(tm('CAMP', 330, -.03), -20, y)
            bg = bg * (1 - a[..., None] * .5) + np.array([.07, .16, .19]) * a[..., None] * .5
        CBG = bg
    img = CBG.copy()
    # FALTAM pequeno encaixado no canto de "3 DIAS" (lettering)
    p = expo(td / .35)
    big = tm('3 DIAS', 300, -.03)
    if p < .98:
        big = np.asarray(Image.fromarray((big * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur((1 - p) * 18))).astype(np.float32) / 255
    y_big = 900
    a = place(big, (W - big.shape[1]) // 2, y_big) * p
    img = img * (1 - a[..., None]) + CRE * a[..., None]
    sm = tm('FALTAM', 92, -.01)
    a = place(sm, (W - big.shape[1]) // 2 + 6, y_big - sm.shape[0] - 14) * p
    img = img * (1 - a[..., None]) + LAR * a[..., None]
    # faixa de luz (como o telão aceso do nacional), quente
    fy = y_big + big.shape[0] + 110
    luz = np.exp(-(((xx - W / 2) / 330) ** 6) - ((yy - fy) / 46) ** 2)[..., None]
    luz2 = np.exp(-(((xx - W / 2) / 460) ** 2) - ((yy - fy) / 150) ** 2)[..., None]
    img = 1 - (1 - img) * (1 - (luz * np.array([1, .9, .78]) * .95 + luz2 * LAR * .35) * expo((td - .1) / .5))
    # informação pequena e organizada
    q = expo((td - .35) / .3)
    for txt, s, y, cor in (('EXPANSÃO CAMP  ·  NOVA CONTAGEM', 30, fy + 130, CRE * .8),
                           ('4 · 5 · 6 DE DEZEMBRO', 54, fy + 180, CRE),
                           ('SÍTIO RETIRO DAS PEDRAS  ·  RAVENA, SABARÁ/MG', 26, fy + 262, CRE * .75)):
        m = tmask(txt, fnt('Inter.ttf', s, 'ExtraBold' if s > 40 else 'SemiBold'), 2)
        a = place(m, (W - m.shape[1]) // 2, y) * q
        img = img * (1 - a[..., None]) + cor * a[..., None]
    # depois de ~3 s: o @ grande + convite para mandar (o grave volta aqui)
    r = expo((td - 3.0) / .3)
    if r > 0:
        m = tmask('@expansao_nova_contagem', fnt('Inter.ttf', 44, 'Bold'), 1)
        a = place(m, (W - m.shape[1]) // 2, 520) * r
        img = img * (1 - a[..., None]) + CRE * a[..., None]
        m = tmask('manda pra quem vai com você', fnt('InstrumentSerif-Italic.ttf', 54))
        a = place(m, (W - m.shape[1]) // 2, 590) * r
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
