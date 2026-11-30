# "FALTAM 4 DIAS" — Expansão Camp 2026. Vídeo vertical 1080×1920, 12 s, 30 fps (Status/Stories/Reels).
# Direção: "o lugar" — o sítio esperando por você. Linguagem de After Effects:
#   push-in contínuo, revelação de texto por máscara (expo-out), número com vídeo dentro e ZOOM-THROUGH
#   (a câmera atravessa o "4" e cai dentro do sítio), whip-pans com motion blur entre cortes, light leak
#   nas transições, LUT único da campanha, grão e vinheta; cartela final com o logo assentando.
# uso: python3 camp/contagem/faltam4_pro.py saida.mp4 [musica.mp3 inicio_s]   |   PREVIA=0.5,2.4 → PNGs
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
MUS = sys.argv[2] if len(sys.argv) > 2 else None
MUS_T0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
W, H, FPS, DUR = 1080, 1920, 30, 24.5
NF = int(DUR * FPS)
F = '/root/.local/share/fonts/'
C = 'assets/camp/'
P = C + '08_videos_pc/retiro_'
PK = 'assets/packs/'
LAR, FER, CRE, PRE = (np.array(c, np.float32) / 255 for c in ((226, 99, 42), (200, 80, 30), (246, 236, 220), (11, 13, 16)))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rng = np.random.default_rng(4)

# ---------------- linha do tempo no ritmo da música (1000 Graus, 152 BPM) ----------------
# BT[0] = tempo 1 de um compasso; tudo cai em tempos fortes (a cada 2 batidas); seções de 2 compassos.
import json as _json
BT = _json.load(open('camp/contagem/beats_1000graus.json'))['beats_rel']
A0, A1 = 0.0, BT[8]      # 2 compassos de drone + "FALTAM" (a música cresce)
B0, B1 = BT[8], BT[16]   # o "4" entra no 1º tempo da frase (refrão) e é atravessado no fim do compasso 2
ZT = BT[14] + .1
V7 = C + '06_videos_2025/'
SECTIONS = [
    ('O SÍTIO', 'Retiro das Pedras', [('sitio', 2), ('D2', 2), ('lago', 2), ('D4', 2)]),
    ('3 DIAS', 'com Deus.', [('L1', 2), ('L3', 2), ('L5', 2), ('L6', 2)]),
    ('GINCANA', 'risada.', [('G1', 2), ('v07', 2), ('G3', 2), ('v09', 2)]),
    ('VIVER ISSO.', 'vem', [('v08', 2), ('g24', 2), ('v10', 2), ('L2', 2)]),
]
CUTS = []
_bi = 16
for si, (_, _, clips) in enumerate(SECTIONS):
    for nm, nb in clips:
        CUTS.append((BT[_bi], BT[_bi + nb], nm, si))
        _bi += nb
G0 = BT[_bi]       # cartela (BT[48])
SEC_T = [(min(c[0] for c in CUTS if c[3] == si), max(c[1] for c in CUTS if c[3] == si)) for si in range(len(SECTIONS))]
WHIP = 0.24              # duração do whip-pan


def font(n, s, v=None):
    f = ImageFont.truetype(F + n, int(s))
    if v:
        f.set_variation_by_name(v)
    return f


def expo(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - 2 ** (-10 * t) if t < 1 else 1.0


def ease_in(t):
    t = min(max(t, 0.0), 1.0)
    return t ** 3


def ease_back(t, k=1.5):
    t = min(max(t, 0.0), 1.0)
    return 1 + (k + 1) * (t - 1) ** 3 + k * (t - 1) ** 2


# ---------------- material ----------------
def load(path, t0, dur, scale=1.0):
    vf = f'scale={int(W * scale)}:{int(H * scale)}:force_original_aspect_ratio=increase,crop={int(W * scale)}:{int(H * scale)},fps={FPS}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(dur), '-i', path, '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, int(H * scale), int(W * scale), 3)


def grade(a8, k=1.0):
    a = a8.astype(np.float32) / 255
    L = (a * [.3, .59, .11]).sum(-1, keepdims=True)
    a = L + (a - L) * .82
    a = np.clip((a - .5) * 1.12 + .47, 0, 1)
    sh = np.clip(1 - L / .5, 0, 1)
    a = a + sh * np.array([-.01, .0, .02]) + (L ** 2) * (LAR - .5) * .18        # sombras frias, luzes âmbar
    return np.clip(a * k * 1.08, 0, 1)


print('carregando…', flush=True)
def load_crop(path, t0, dur, top=0.0, bottom=1.0, push=1.08):
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                         '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    w0, h0 = int(pr[0]), int(pr[1])
    y0, y1 = int(h0 * top), int(h0 * bottom)
    ch = y1 - y0
    cw = min(w0, int(ch * 9 / 16)) // 2 * 2
    ch = int(cw * 16 / 9) // 2 * 2
    x0 = (w0 - cw) // 2
    Wp, Hp = int(W * push), int(H * push)
    vf = f'crop={cw}:{ch}:{x0}:{y0},scale={Wp}:{Hp}:flags=lanczos,fps={FPS}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(dur), '-i', path, '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, Hp, Wp, 3)


CL = {
    'drone': load(P + 'D1.mp4', 0, 2.1, 1.12),
    'sitio': load(P + 'sitio.mp4', 0.3, 4.6, 1.08),
    'lago': load(P + 'sitio.mp4', 4.6, 1.0, 1.08),
    'D2': load(P + 'D2.mp4', .3, 1.2, 1.08), 'D3': load(P + 'D3.mp4', .3, 1.2, 1.08), 'D4': load(P + 'D4.mp4', .3, 1.2, 1.08),
    'L1': load(P + 'L1.mp4', 2, 1, 1.06), 'L3': load(P + 'L3.mp4', 2, 1, 1.06), 'L5': load(P + 'L5.mp4', 3, 1, 1.06),
    'L6': load(P + 'L6.mp4', 2, 1, 1.06), 'L4': load(P + 'L4.mp4', 1, 1, 1.06), 'L2': load(P + 'L2.mp4', 3, 1.2, 1.06),
    'G1': load_crop(P + 'G1.mp4', 1, 1, top=553/1920, bottom=1365/1920), 'G3': load_crop(P + 'G3.mp4', 3.5, 1, top=553/1920, bottom=1365/1920), 'G5': load_crop(P + 'G5.mp4', 1, 1, top=553/1920, bottom=1365/1920),
    'v07': load_crop(V7 + 'v07.mp4', 6, 1, top=.05), 'v09': load_crop(V7 + 'v09.mp4', 12, 1, top=.2),
    'v08': load_crop(V7 + 'v08.mp4', 10, 1, top=.24), 'v10': load_crop(V7 + 'v10.mp4', 6, 1, top=.05, bottom=.9),
    'g24': load_crop(P + 'gincana2024.mp4', 60, 1),
}
LEAK = np.asarray(Image.open(PK + 'Overlays de luz — usar em TelaScreen/Resource Boy - Light Leak Overlays/049.jpg')
                  .convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32) / 255 * np.array([1, .72, .45])
GRAIN = [rng.normal(0, .028, (H, W, 1)).astype(np.float32) for _ in range(6)]
VIG = np.clip(1.3 - np.sqrt(((xx / W - .5) * 1.1) ** 2 + (yy / H - .5) ** 2) * 1.15, .45, 1)[..., None]


def frame_of(name, t_local, push=0.06, cx=.5, cy=.5):
    """quadro do clipe com push-in contínuo (câmera lenta para frente)."""
    c = CL[name]
    i = min(int(t_local * FPS), len(c) - 1)
    im = c[max(i, 0)]
    h0, w0 = im.shape[:2]
    z = 1 + push * min(t_local / 1.5, 1.0)
    cw, ch = int(w0 / z * W / w0 * (w0 / W)), int(h0 / z * H / h0 * (h0 / H))
    cw, ch = int(W * (w0 / W) / z), int(H * (h0 / H) / z)
    x0, y0 = int((w0 - cw) * cx), int((h0 - ch) * cy)
    crop = im[y0:y0 + ch, x0:x0 + cw]
    if crop.shape[:2] != (H, W):
        crop = np.asarray(Image.fromarray(crop).resize((W, H), Image.BILINEAR))
    return grade(crop)


# ---------------- tipografia ----------------
def tmask(txt, f, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    ws = [d.textlength(ch, font=f) for ch in txt]
    bb = d.textbbox((0, 0), txt, font=f)
    m = Image.new('L', (int(sum(ws) + track * max(len(txt) - 1, 0)) + 60, bb[3] + 60), 0)
    dm = ImageDraw.Draw(m)
    x = 30
    for ch, cw in zip(txt, ws):
        dm.text((x, 20), ch, font=f, fill=255)
        x += cw + track
    m = m.crop(m.getbbox())
    return np.asarray(m).astype(np.float32) / 255


def put_text(img, m, x, y, col, t_in, t_out=None, t=0.0, shadow=.55, slide=60):
    """entrada: máscara de baixo pra cima + sobe 60 px (expo-out, 0,45 s); saída: sobe e some (0,18 s)."""
    p = expo((t - t_in) / .45)
    if p <= 0:
        return img
    op = 1.0
    dy = slide * (1 - p)
    if t_out is not None and t > t_out:
        q = min((t - t_out) / .18, 1)
        op = 1 - q
        dy -= 30 * q
    h, w = m.shape
    vis = m.copy()
    cut = int(h * (1 - p))
    vis[:cut] = 0                                      # revela de baixo pra cima
    yy0 = int(y + dy)
    a = np.zeros((H, W), np.float32)
    y0, y1 = max(yy0, 0), min(yy0 + h, H)
    x0, x1 = max(x, 0), min(x + w, W)
    if y1 <= y0 or x1 <= x0:
        return img
    a[y0:y1, x0:x1] = vis[y0 - yy0:y1 - yy0, x0 - x:x1 - x] * op
    if shadow:
        s = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))).astype(np.float32) / 255
        img = img * (1 - s[..., None] * shadow)
    return img * (1 - a[..., None]) + col * a[..., None]


f_big = font('Anton-Regular.ttf', 190)
f_mid = font('Anton-Regular.ttf', 200)
f_ser = font('InstrumentSerif-Italic.ttf', 190)
f_sml = font('Inter.ttf', 46, 'SemiBold')
M_FALTAM = tmask('FALTAM', f_big, 8)
M_FALTAM_S = tmask('FALTAM', font('Anton-Regular.ttf', 120), 8)
M_SEC = []
for main, sub, _ in SECTIONS:
    mm = tmask(main, f_mid, 4)
    ms = tmask(sub, f_ser) if sub in ('vem', 'com Deus.', 'risada.') else tmask(sub, f_sml, 3)
    M_SEC.append((mm, ms))


# ---------------- o número "4" ----------------
f4 = font('Anton-Regular.ttf', 1250)
m4 = Image.fromarray((tmask('4', f4) * 255).astype(np.uint8)).rotate(-4, expand=True, resample=Image.BICUBIC)
N4 = np.zeros((H, W), np.float32)
n4x, n4y = (W - m4.width) // 2, 360
N4[n4y:n4y + m4.height, n4x:n4x + m4.width] = np.asarray(m4).astype(np.float32) / 255
N4_IN = np.asarray(Image.fromarray((N4 * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(19))).astype(np.float32) / 255
N4_SH = np.asarray(Image.fromarray((N4 * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30))).astype(np.float32) / 255
Bi = Image.fromarray((N4 * 255).astype(np.uint8))
RING = np.clip(np.asarray(Bi.filter(ImageFilter.MaxFilter(9))).astype(np.float32) - np.asarray(Bi).astype(np.float32), 0, 255) / 255
RING = np.roll(np.roll(RING, 18, 0), -18, 1) * (1 - N4)
# ponto de mira do zoom-through: centro do miolo da haste vertical do "4" (pixel dentro da máscara interna)
ys_, xs_ = np.nonzero(N4_IN > .9)
ZX, ZY = float(np.percentile(xs_, 75)), float(np.percentile(ys_, 55))
M_DIAS = tmask('DIAS', font('Storm Gust.ttf', 340))
M_DIAS = np.asarray(Image.fromarray((M_DIAS * 255).astype(np.uint8)).rotate(7, expand=True, resample=Image.BICUBIC)).astype(np.float32) / 255


def scale_about(a, s, cx, cy):
    """escala uma máscara/imagem 2D em torno de (cx, cy)."""
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    w2, h2 = int(W * s), int(H * s)
    im = im.resize((w2, h2), Image.BILINEAR)
    ox, oy = int(cx * s - cx), int(cy * s - cy)
    canvas = Image.new('L', (W, H), 0)
    canvas.paste(im, (-ox, -oy))
    return np.asarray(canvas).astype(np.float32) / 255


def hblur(img, r):
    """motion blur horizontal (whip-pan)."""
    r = int(r)
    if r < 2:
        return img
    c = np.cumsum(np.pad(img, ((0, 0), (r, r), (0, 0)), mode='edge'), axis=1)
    return (c[:, 2 * r:] - c[:, :-2 * r]) / (2 * r)


def leak(img, k):
    if k <= 0:
        return img
    return 1 - (1 - img) * (1 - LEAK * k)


# ---------------- cartela ----------------
logo = Image.open(C + '02_logos/expansao_camp_nova_contagem_laranja.png').convert('RGBA')
logo = logo.crop(logo.getbbox())
logo = logo.resize((760, round(logo.height * 760 / logo.width)), Image.LANCZOS)
LOGO = np.asarray(logo).astype(np.float32) / 255
M_G1 = tmask('FALTAM', font('Anton-Regular.ttf', 110), 10)
M_G2 = tmask('4 DIAS', font('Anton-Regular.ttf', 300), 6)
M_G3 = tmask('4 · 5 · 6  DE  DEZEMBRO', font('Inter.ttf', 50, 'ExtraBold'), 4)
M_G4 = tmask('SÍTIO RETIRO DAS PEDRAS  ·  SABARÁ/MG', font('Inter.ttf', 34, 'SemiBold'), 3)
M_G5 = tmask('@expansao_nova_contagem', font('Inter.ttf', 34, 'SemiBold'), 1)
DRONE_BG = None


def cut_frame(k, t):
    s0, s1, name, _ = CUTS[k]
    if name == 'sitio':
        return frame_of('sitio', (t - B0), push=.05)       # continua o plano de dentro do "4"
    return frame_of(name, t - s0, push=.08)


def frame(fi):
    global DRONE_BG
    t = fi / FPS
    # ---------- A: drone + FALTAM ----------
    if t < A1:
        if t < BT[4]:
            img = frame_of('drone', t, push=.10, cy=.45)
        else:                                                                    # corte no tempo 1 do 2º compasso
            img = frame_of('D3', t - BT[4], push=.08)
        img = img * (.55 + .45 * expo(t / .5))                                   # fade-in a partir do preto
        img = put_text(img, M_FALTAM, (W - M_FALTAM.shape[1]) // 2, 860, CRE, .25, A1 - .2, t)
        if t > A1 - .2:                                                        # escurece para o número
            img *= 1 - .7 * (t - (A1 - .2)) / .2
    # ---------- B: número "4" com o sítio dentro + zoom-through ----------
    elif t < B1:
        tb = t - B0
        inside = frame_of('sitio', tb, push=.05)
        blur = np.asarray(Image.fromarray((inside * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255
        img = blur * .28 + PRE * .1
        s_in = 1.18 - .18 * expo(tb / .55)                                      # o número chega e assenta
        z = 1.0
        if t > ZT:
            z = 1 + 14 * ease_in((t - ZT) / (B1 - ZT))                           # atravessa o "4"
        s = s_in * z
        A = scale_about(N4, s, ZX, ZY) * expo(tb / .2)
        Ain = scale_about(N4_IN, s, ZX, ZY) * expo(tb / .2)
        R = scale_about(RING, s, ZX, ZY) * expo((tb - .25) / .4)
        SH = scale_about(N4_SH, s, ZX, ZY)
        img = img * (1 - SH[..., None] * .6)
        img = img * (1 - (A - Ain)[..., None]) + CRE * (A - Ain)[..., None]      # borda creme
        img = img * (1 - Ain[..., None]) + inside * Ain[..., None]               # sítio dentro
        img = img * (1 - R[..., None] * .85) + CRE * R[..., None] * .85
        if t < ZT + .1:
            img = put_text(img, M_FALTAM_S, (W - M_FALTAM_S.shape[1]) // 2, 250, CRE, B0 + .05, ZT - .1, t, slide=40)
            # "DIAS" em pincel, pintado da esquerda para a direita
            pr = expo((tb - .45) / .5)
            if pr > 0:
                h, w = M_DIAS.shape
                x0, y0 = (W - w) // 2 + 60, n4y + m4.height - 330
                a = np.zeros((H, W), np.float32)
                a[y0:y0 + h, x0:x0 + w] = M_DIAS * (np.arange(w)[None, :] < w * pr)
                if t > ZT - .1:
                    a *= max(0, 1 - (t - (ZT - .1)) / .15)
                sh = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))).astype(np.float32) / 255
                img = img * (1 - sh[..., None] * .6)
                img = img * (1 - a[..., None]) + LAR * a[..., None]
        # motion blur radial simples no fim do zoom
        if t > ZT + .2:
            k = (t - ZT - .2) / (B1 - ZT - .2)
            img = leak(img, .35 * k)
    # ---------- C–F: montagem ----------
    elif t < G0:
        k = max(i for i, c in enumerate(CUTS) if t >= c[0])
        s0, s1, name, si = CUTS[k]
        img = cut_frame(k, t)
        img = img * (1 - .45 * np.clip(1 - np.abs(yy - 1120) / 420, 0, 1)[..., None] ** 1.5)
        a0, a1 = SEC_T[si]
        main, sub, _ = SECTIONS[si]
        mm, ms = M_SEC[si]
        y_main = 1000
        if sub == 'vem':
            img = put_text(img, ms, (W - ms.shape[1]) // 2 - 160, y_main - 150, LAR, a0 + .05, a1 - .25, t)
            img = put_text(img, mm, (W - mm.shape[1]) // 2, y_main, CRE, a0 + .18, None, t)
        elif sub in ('com Deus.', 'risada.'):
            img = put_text(img, mm, (W - mm.shape[1]) // 2, y_main, CRE, a0 + .08, a1 - .22, t)
            img = put_text(img, ms, (W - ms.shape[1]) // 2, y_main + mm.shape[0] + 10, LAR, a0 + .35, a1 - .22, t)
        else:
            img = put_text(img, mm, (W - mm.shape[1]) // 2, y_main, CRE, a0 + .08, a1 - .22, t)
            img = put_text(img, ms, (W - ms.shape[1]) // 2, y_main + mm.shape[0] + 30, CRE * .9, a0 + .25, a1 - .22, t, shadow=.4)
        # whip-pan só entre seções
        last = k + 1 < len(CUTS) and CUTS[k + 1][3] != si
        first = k > 0 and CUTS[k - 1][3] != si
        if last and t > s1 - WHIP / 2:
            p = (t - (s1 - WHIP / 2)) / WHIP
            both = np.concatenate([img, cut_frame(k + 1, s1)], 1)
            off = int(W * (p ** 2 * (3 - 2 * p)))
            img = leak(hblur(both[:, off:off + W], 90 * math.sin(math.pi * p)), .45 * math.sin(math.pi * p))
        elif first and t < s0 + WHIP / 2:
            p = .5 + (t - s0) / WHIP
            both = np.concatenate([cut_frame(k - 1, s0 - 1e-3), img], 1)
            off = int(W * (p ** 2 * (3 - 2 * p)))
            img = leak(hblur(both[:, off:off + W], 90 * math.sin(math.pi * p)), .45 * math.sin(math.pi * p))
        elif t - s0 < 2 / FPS and k > 0:                       # corte seco com micro-flash
            img = leak(img, .18)
        if k == len(CUTS) - 1 and t > s1 - .25:
            img = leak(img, (t - (s1 - .25)) / .25 * .8)
    # ---------- G: cartela ----------
    else:
        td = t - G0
        if DRONE_BG is None:
            d = frame_of('drone', 1.0, push=0)
            d = np.asarray(Image.fromarray((d * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))).astype(np.float32) / 255
            glow = np.clip(1 - np.sqrt(((xx - W / 2) / 760) ** 2 + ((yy - 700) / 640) ** 2), 0, 1)[..., None] ** 1.8
            DRONE_BG = np.clip(d * .3 + PRE * .45 + glow * LAR * .32, 0, 1)
        img = DRONE_BG * (1 + .02 * td)
        img = leak(img, .8 * max(0, 1 - td / .35))
        pl = ease_back(td / .6)
        ly = int(300 - 260 * (1 - pl))
        lh, lw = LOGO.shape[:2]
        lx = (W - lw) // 2
        a = np.zeros((H, W), np.float32)
        rgb = np.zeros((H, W, 3), np.float32)
        y0, y1 = max(ly, 0), min(ly + lh, H)
        if y1 > y0:
            a[y0:y1, lx:lx + lw] = LOGO[y0 - ly:y1 - ly, :, 3] * expo(td / .2)
            rgb[y0:y1, lx:lx + lw] = LOGO[y0 - ly:y1 - ly, :, :3]
        sh = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(20))).astype(np.float32) / 255
        img = img * (1 - np.roll(sh, 16, 0)[..., None] * .75)
        img = img * (1 - a[..., None]) + rgb * a[..., None]
        img = put_text(img, M_G1, (W - M_G1.shape[1]) // 2, 760, CRE, G0 + .45, None, t)
        img = put_text(img, M_G2, (W - M_G2.shape[1]) // 2, 880, LAR, G0 + .6, None, t, slide=90)
        img = put_text(img, M_G3, (W - M_G3.shape[1]) // 2, 1225, CRE, G0 + .85, None, t, shadow=.4)
        img = put_text(img, M_G4, (W - M_G4.shape[1]) // 2, 1300, CRE * .85, G0 + .95, None, t, shadow=.4)
        img = put_text(img, M_G5, (W - M_G5.shape[1]) // 2, 1390, LAR, G0 + 1.05, None, t, shadow=.3)
    if t > DUR - .9:
        img = img * max(0, (DUR - t) / .9)
    img = img * VIG + GRAIN[fi % 6]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


if __name__ == '__main__':
    if os.environ.get('PREVIA'):
        for s_ in os.environ['PREVIA'].split(','):
            Image.fromarray(frame(int(float(s_) * FPS))).save(f'{OUT}_{s_}.png')
        sys.exit()
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if MUS:
        cmd += ['-ss', str(MUS_T0), '-t', str(DUR), '-i', MUS, '-af', f'afade=t=in:d=0.2,afade=t=out:st={DUR - 0.8}:d=0.8,loudnorm=I=-14:TP=-1.5',
                '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(NF):
        p.stdin.write(frame(fi).tobytes())
        if fi % 60 == 0:
            print(f'{fi}/{NF}', flush=True)
    p.stdin.close()
    p.wait()
    print('pronto', OUT)
