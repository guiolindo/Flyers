# "É HOJE" — Expansão Camp 2026 (4/12). Vídeo vertical 1080×1920, 30 fps, ~58,6 s, no ritmo de "1000 Graus".
# Estrutura (ver PESQUISA-E-DIRECAO.md): ponte calma (câmera lenta RIFE) → subida com 3·2·1 → DROP no plano-herói
# 3D do Blender (letras em brasa) → drone com a logo 3D oficial pousando → refrão em cortes de 2 tempos com speed ramp
# → cartela nas paradas da banda.
# uso: python3 camp/hoje/montar_hoje.py saida.mp4 [audio.wav]   |   PREVIA=1.0,25.3 → PNGs com prefixo "saida"
import json
import math
import os
import subprocess
import sys
import zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
AUD = sys.argv[2] if len(sys.argv) > 2 else None
W, H, FPS = 1080, 1920, 30
BT = json.load(open('camp/hoje/beats_hoje.json'))['beats_rel']
DUR = BT[142] + 2.9
NF = int(DUR * FPS)
F = '/root/.local/share/fonts/'
C = 'assets/camp/'
P = C + '08_videos_pc/retiro_'
V = C + '06_videos_2025/'
HP = C + '09_hoje_pc/'          # material vindo do PC (câmera lenta RIFE, plano 3D, drone com logo)
PK = 'assets/packs/'
LAR, FER, CRE, PRE, AZU = (np.array(c, np.float32) / 255 for c in
                           ((226, 99, 42), (200, 80, 30), (246, 236, 220), (11, 13, 16), (29, 42, 56)))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rng = np.random.default_rng(412)


def expo(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - 2 ** (-10 * t) if t < 1 else 1.0


def ease_back(t, k=1.4):
    t = min(max(t, 0.0), 1.0)
    return 1 + (k + 1) * (t - 1) ** 3 + k * (t - 1) ** 2


def sstep(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ---------------- material (carregado sob demanda e descartado depois) ----------------
def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                        '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    return int(r[0]), int(r[1])


def load(path, t0, dur, top=0.0, bottom=1.0, push=1.08, cx=.5):
    w0, h0 = probe(path)
    y0, y1 = int(h0 * top), int(h0 * bottom)
    ch = y1 - y0
    cw = min(w0, int(ch * 9 / 16)) // 2 * 2
    ch = int(cw * 16 / 9) // 2 * 2
    x0 = int((w0 - cw) * cx)
    Wp, Hp = int(W * push), int(H * push)
    vf = f'crop={cw}:{ch}:{x0}:{y0},scale={Wp}:{Hp}:flags=lanczos,fps={FPS}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(dur), '-i', path, '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, Hp, Wp, 3)
    assert len(a), (path, t0)
    return a


GB = dict(top=553 / 1920, bottom=1365 / 1920)             # faixa útil dos G (o resto é borda desfocada)
SRC = {
    'D1s': (HP + 'retiro_D1_x3.mp4', {}), 'L1s': (HP + 'retiro_L1_x3.mp4', {}), 'L5s': (HP + 'retiro_L5_x3.mp4', {}),
    'L3s': (HP + 'retiro_L3_x3.mp4', {}), 'L6s': (HP + 'retiro_L6_x3.mp4', {}), 'D4s': (HP + 'retiro_D4_x3.mp4', {}),
    'L1': (P + 'L1.mp4', {}), 'L2': (P + 'L2.mp4', {}), 'L3': (P + 'L3.mp4', {}), 'L5': (P + 'L5.mp4', {}), 'L6': (P + 'L6.mp4', {}),
    'G2': (P + 'G2.mp4', GB), 'G4': (P + 'G4.mp4', GB), 'G5': (P + 'G5.mp4', GB),
    'sitio': (P + 'sitio.mp4', {}), 'g24': (P + 'gincana2024.mp4', {}),
    'v07': (V + 'v07.mp4', dict(top=.05)), 'v08': (V + 'v08.mp4', dict(top=.24)), 'v09': (V + 'v09.mp4', dict(top=.2)),
    'v10': (V + 'v10.mp4', dict(top=.05, bottom=.9)),
}

# ---------------- linha do tempo (em batidas da grade) ----------------
# (batida inicial, batida final, fonte, segundo de origem, modo)  modo: 'slow' | 'ramp' | 'cut'
SEGS = [
    (0, 16, 'D1s', 0.0, 'slow'), (16, 24, 'L1s', 0.3, 'slow'), (24, 32, 'L5s', 0.3, 'slow'),
    # subida
    (32, 36, 'G4', 0.4, 'cut'), (36, 40, 'sitio', 11.0, 'cut'),
    (40, 42, 'g24', 118, 'ramp'), (42, 44, 'L2', 1.0, 'ramp'), (44, 46, 'G5', 0.5, 'ramp'), (46, 48, 'v09', 12, 'ramp'),
    (48, 50, 'v07', 6, 'ramp'), (50, 52, 'L6', 2, 'ramp'), (52, 54, 'g24', 190, 'ramp'), (54, 56, 'sitio', 17, 'ramp'),
    (56, 57, 'G2', 3, 'cut'), (57, 58, 'L3', 3, 'cut'), (58, 59, 'G5', 3, 'cut'), (59, 60, 'v10', 6, 'cut'),
    (60, 61, 'L1', 5, 'cut'), (61, 62, 'g24', 46, 'cut'),
    # refrão (depois do 3D e do drone)
    (80, 82, 'L2', 3, 'ramp'), (82, 84, 'L1', 3, 'ramp'), (84, 86, 'L6', 4, 'ramp'), (86, 88, 'L3', 5, 'ramp'),
    (88, 90, 'L5', 5, 'ramp'), (90, 92, 'L2', 7, 'ramp'), (92, 94, 'L1', 6, 'ramp'), (94, 96, 'L6s', 3, 'slow'),
    (96, 98, 'G2', 1, 'ramp'), (98, 100, 'G4', 1, 'ramp'), (100, 102, 'g24', 100, 'ramp'), (102, 104, 'v07', 8, 'ramp'),
    (104, 106, 'G5', 2, 'ramp'), (106, 108, 'g24', 208, 'ramp'), (108, 110, 'v09', 20, 'ramp'), (110, 112, 'G4', 3.5, 'ramp'),
    (112, 114, 'v10', 10, 'ramp'), (114, 116, 'g24', 172, 'ramp'), (116, 118, 'sitio', 20, 'ramp'), (118, 120, 'v08', 10, 'ramp'),
    (120, 124, 'FOTO', 0, 'photo'),
]
SECOES = [(80, 96, 'PRA ADORAR.'), (96, 112, 'PRA VIVER.'), (112, 124, 'JUNTOS.')]
WHIPS = [BT[96], BT[112]]
CACHE = {}


def seg_frames(k):
    if k not in CACHE:
        b0, b1, src, t0, modo = SEGS[k]
        dur = BT[b1] - BT[b0]
        if src == 'FOTO':
            im = Image.open(V + 'foto_grupo_expansao.jpg').convert('RGB')
            CACHE[k] = np.asarray(im)
        else:
            path, opt = SRC[src]
            need = dur * (1.45 if modo == 'ramp' else 1.0) + .15
            CACHE[k] = load(path, t0, need, **opt)
    for j in list(CACHE):                       # descarta o que já passou
        if j < k - 1:
            del CACHE[j]
    return CACHE[k]


def grade(a, k=1.0):
    """LUT da campanha: sombras para o azul-marinho, luzes para o âmbar; pele quase intocada (saturação contida)."""
    L = (a * [.3, .59, .11]).sum(-1, keepdims=True)
    a = L + (a - L) * .84
    a = np.clip((a - .5) * 1.12 + .48, 0, 1)
    sh = np.clip(1 - L / .45, 0, 1) ** 1.5
    a = a * (1 - sh * .22) + AZU * 1.3 * sh * .22
    a = a + (L ** 2) * (LAR - .5) * .16
    return np.clip(a * k * 1.06, 0, 1)


def zoom_crop(im8, z, cx=.5, cy=.5):
    h0, w0 = im8.shape[:2]
    cw, ch = int(W * (w0 / W) / z), int(H * (h0 / H) / z)
    cw, ch = min(cw, w0), min(ch, h0)
    x0, y0 = int((w0 - cw) * cx), int((h0 - ch) * cy)
    crop = im8[y0:y0 + ch, x0:x0 + cw]
    if crop.shape[:2] != (H, W):
        crop = np.asarray(Image.fromarray(crop).resize((W, H), Image.BILINEAR))
    return crop.astype(np.float32) / 255


def seg_image(k, t):
    b0, b1, src, t0, modo = SEGS[k]
    s0, s1 = BT[b0], BT[b1]
    tl, dur = t - s0, s1 - s0
    fr = seg_frames(k)
    if modo == 'photo':
        im = Image.fromarray(fr)
        z = 1.0 + .08 * tl / dur
        # foto 4:3: corta 9:16 no centro do grupo, com push lento
        h0 = im.height
        cw = int(h0 * 9 / 16)
        x0 = (im.width - cw) // 2
        im = im.crop((x0, 0, x0 + cw, h0)).resize((int(W * 1.1), int(H * 1.1)), Image.LANCZOS)
        return grade(zoom_crop(np.asarray(im), z))
    if modo == 'ramp':       # entra rápido e desacelera (speed ramp), com leve push
        u = tl / dur
        src_t = dur * 1.45 * (1 - (1 - u) ** 1.8)
        z = 1 + .05 * u
    else:
        src_t = tl
        z = 1 + (.035 if modo == 'slow' else .05) * min(tl / 2.0, 1.0)
    i = min(int(src_t * FPS), len(fr) - 1)
    return grade(zoom_crop(fr[i], z))


# ---------------- plano 3D e drone com a logo (vindos do PC) ----------------
def load_full(path):
    w0, h0 = probe(path)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


HERO = None
DRONE = None
DRONE_LAND = 75         # quadro em que a logo pousa no gramado (render do PC)


def hero_frame(i):
    global HERO
    if HERO is None:
        HERO = load_full(HP + 'hoje_3d.mp4')
    a = HERO[min(max(i, 0), len(HERO) - 1)].astype(np.float32) / 255
    L = (a * [.3, .59, .11]).sum(-1, keepdims=True)
    sh = np.clip(1 - L / .25, 0, 1) ** 2
    return np.clip(a * (1 - sh * .5) + AZU * sh * .5, 0, 1)        # pretos do 3D puxados ao azul-marinho


def drone_frame(i):
    global DRONE
    if DRONE is None:
        DRONE = load_full(HP + 'drone_logo_oficial.mp4')
    return grade(DRONE[min(max(i, 0), len(DRONE) - 1)].astype(np.float32) / 255)


LOGO3D = None


def logo3d(i):
    """logo 3D oficial (Blender, 71 quadros com alfa; quadro 70 = parado)."""
    global LOGO3D
    if LOGO3D is None:
        z = zipfile.ZipFile(HP + 'logo_oficial_3d.zip')
        nomes = sorted(n for n in z.namelist() if n.endswith('.png'))
        LOGO3D = []
        for n in nomes:
            im = Image.open(z.open(n)).convert('RGBA')
            LOGO3D.append(im)
        bb = LOGO3D[-1].getbbox()
        LOGO3D = [im.crop(bb) for im in LOGO3D]
        s = 820 / LOGO3D[-1].width
        LOGO3D = [np.asarray(im.resize((820, round(im.height * s)), Image.LANCZOS)).astype(np.float32) / 255 for im in LOGO3D]
    return LOGO3D[min(max(i, 0), len(LOGO3D) - 1)]


# ---------------- tipografia ----------------
def font(n, s, v=None):
    f = ImageFont.truetype(F + n, int(s))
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
    m = m.crop(m.getbbox())
    return np.asarray(m).astype(np.float32) / 255


def blur(a, r):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255


def place(m, x, y):
    a = np.zeros((H, W), np.float32)
    h, w = m.shape
    y0, y1, x0, x1 = max(y, 0), min(y + h, H), max(x, 0), min(x + w, W)
    if y1 > y0 and x1 > x0:
        a[y0:y1, x0:x1] = m[y0 - y:y1 - y, x0 - x:x1 - x]
    return a


def put_text(img, m, x, y, col, t_in, t_out=None, t=0.0, shadow=.55, slide=60, dur_in=.45):
    """revela de baixo para cima subindo (expo-out); sai subindo e apagando."""
    p = expo((t - t_in) / dur_in)
    if p <= 0:
        return img
    op, dy = 1.0, slide * (1 - p)
    if t_out is not None and t > t_out:
        q = min((t - t_out) / .2, 1)
        op, dy = 1 - q, dy - 30 * q
    vis = m.copy()
    vis[:int(m.shape[0] * (1 - p))] = 0
    a = place(vis, x, int(y + dy)) * op
    if shadow:
        img = img * (1 - blur(a, 16)[..., None] * shadow)
    return img * (1 - a[..., None]) + col * a[..., None]


f_ser = font('InstrumentSerif-Italic.ttf', 120)
M_DATA = tmask('4 de dezembro.', f_ser)
M_ESPERA = tmask('a espera', font('InstrumentSerif-Italic.ttf', 150))
M_ACABOU = tmask('acabou.', font('InstrumentSerif-Italic.ttf', 150))
NUM = {n: tmask(n, font('Anton-Regular.ttf', 1100)) for n in '321'}
M_SEC = {nm: tmask(nm, font('Anton-Regular.ttf', 170), 4) for _, _, nm in SECOES}
# cartela
M_DATAS = tmask('4 · 5 · 6  DE  DEZEMBRO', font('Inter.ttf', 54, 'ExtraBold'), 4)
M_LOCAL = tmask('SÍTIO RETIRO DAS PEDRAS  ·  RAVENA, SABARÁ/MG', font('Inter.ttf', 33, 'SemiBold'), 2)
M_TITO = tmask('Imagens aéreas: Tito Filmes', font('Inter.ttf', 24, 'Medium'), 1)
# "É HOJE" da cartela: lettering em 2D, mesma ideia do 3D (É serifado itálico encaixado sobre o HOJE em Anton)
_mh = tmask('HOJE', font('Anton-Regular.ttf', 330), 6)
_me = tmask('É', font('InstrumentSerif-Italic.ttf', 300))
EH_W = _mh.shape[1]
EH_H = _mh.shape[0] + int(_me.shape[0] * .78)
M_EHOJE = np.zeros((EH_H, EH_W), np.float32)
M_EHOJE[EH_H - _mh.shape[0]:, :] = _mh
M_EHOJE[:_me.shape[0], 14:14 + _me.shape[1]] = np.maximum(M_EHOJE[:_me.shape[0], 14:14 + _me.shape[1]], _me)

LEAK = np.asarray(Image.open(PK + 'Overlays de luz — usar em TelaScreen/Resource Boy - Light Leak Overlays/049.jpg')
                  .convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32) / 255 * np.array([1, .72, .45])
GRAIN = [rng.normal(0, .026, (H, W, 1)).astype(np.float32) for _ in range(6)]
VIG = np.clip(1.3 - np.sqrt(((xx / W - .5) * 1.1) ** 2 + (yy / H - .5) ** 2) * 1.15, .45, 1)[..., None]


def leak(img, k):
    return img if k <= 0 else 1 - (1 - img) * (1 - LEAK * k)


def vblur(img, r):
    r = int(r)
    if r < 2:
        return img
    c = np.cumsum(np.pad(img, ((r, r), (0, 0), (0, 0)), mode='edge'), axis=0)
    return (c[2 * r:] - c[:-2 * r]) / (2 * r)


def hblur(img, r):
    r = int(r)
    if r < 2:
        return img
    c = np.cumsum(np.pad(img, ((0, 0), (r, r), (0, 0)), mode='edge'), axis=1)
    return (c[:, 2 * r:] - c[:, :-2 * r]) / (2 * r)


def seg_at(t):
    for k, s in enumerate(SEGS):
        if BT[s[0]] <= t < BT[s[1]]:
            return k
    return None


def montage_img(t):
    k = seg_at(t)
    img = seg_image(k, t)
    b0, b1, _, _, modo = SEGS[k]
    # dissolve lento entre os planos em câmera lenta da abertura
    if modo == 'slow' and k > 0 and SEGS[k - 1][4] == 'slow' and t - BT[b0] < .45:
        p = sstep((t - BT[b0]) / .45)
        img = seg_image(k - 1, BT[b0] - 1e-3) * (1 - p) + img * p
    elif modo != 'slow' and t - BT[b0] < 2 / FPS and k > 0:
        img = leak(img, .12)                                  # micro-flash de corte (só 2 quadros)
    return img


def frame(fi):
    t = fi / FPS
    # ---------- A: ponte — câmera lenta, letreiros serifados ----------
    if t < BT[32]:
        img = montage_img(t)
        img = img * (.15 + .85 * sstep(t / 1.6))
        img = put_text(img, M_DATA, (W - M_DATA.shape[1]) // 2, 1500, CRE, BT[4], BT[13], t, dur_in=.9)
        img = put_text(img, M_ESPERA, (W - M_ESPERA.shape[1]) // 2 - 70, 820, CRE, BT[17], BT[30], t, dur_in=.9)
        img = put_text(img, M_ACABOU, (W - M_ACABOU.shape[1]) // 2 + 90, 960, LAR, BT[25], BT[30], t, dur_in=.9)
    # ---------- B: subida — cortes acelerando, 3 · 2 · 1 ----------
    elif t < BT[62]:
        img = montage_img(t)
        for n, b0, b1 in (('3', 40, 48), ('2', 48, 56), ('1', 56, 62)):
            if BT[b0] <= t < BT[b1]:
                m = NUM[n]
                tl = t - BT[b0]
                s = 1.10 - .10 * expo(tl / .35)
                mm = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize(
                    (int(m.shape[1] * s), int(m.shape[0] * s)), Image.BILINEAR)).astype(np.float32) / 255
                a = place(mm, (W - mm.shape[1]) // 2, (H - mm.shape[0]) // 2 - 40) * expo(tl / .12)
                img = img * (1 - .35 * blur(a, 40)[..., None])
                img = img + blur(a, 26)[..., None] * LAR * .38          # halo quente (1000 graus)
                col = LAR if n == '1' else CRE
                img = img * (1 - a[..., None] * .92) + col * a[..., None] * .92
        if t > BT[60]:
            img = leak(img, .5 * (t - BT[60]) / (BT[62] - BT[60]))
    # ---------- respiro antes do drop: preto ----------
    elif t < BT[64]:
        img = np.zeros((H, W, 3), np.float32) + PRE * .5
    # ---------- C: DROP — plano 3D do Blender ----------
    elif t < BT[72]:
        i = int(round((t - BT[64]) * FPS))
        img = hero_frame(i)
        if t > BT[72] - .2:                                    # chicote vertical para o drone
            p = (t - (BT[72] - .2)) / .2
            nxt = drone_frame(DRONE_LAND - 47)
            both = np.concatenate([img, nxt], 0)
            off = int(H * sstep(p) * .5)
            img = leak(vblur(both[off:off + H], 120 * math.sin(math.pi * p)), .4 * math.sin(math.pi * p))
    # ---------- D: o lugar — drone com a logo 3D oficial pousando no tempo forte ----------
    elif t < BT[80]:
        i = DRONE_LAND - 47 + int(round((t - BT[72]) * FPS))
        img = drone_frame(i)
        if t < BT[72] + .2:
            p = .5 + (t - BT[72]) / .4
            img = leak(vblur(img, 120 * math.sin(math.pi * p)), .4 * math.sin(math.pi * p))
    # ---------- E: refrão — montagem em 2 tempos ----------
    elif t < BT[124]:
        img = montage_img(t)
        for a0, a1, nm in SECOES:
            if BT[a0] <= t < BT[a1]:
                m = M_SEC[nm]
                img = put_text(img, m, (W - m.shape[1]) // 2, 1440, CRE, BT[a0] + .05, BT[a0 + 6], t)
        for wt in WHIPS:                                       # whip lateral entre seções
            if abs(t - wt) < .12:
                p = .5 + (t - wt) / .24
                k = seg_at(wt - 1e-3) if t >= wt else seg_at(wt)
                other = seg_image(k, wt - 1e-3 if t >= wt else wt)
                both = np.concatenate([other, img] if t >= wt else [img, other], 1)
                off = int(W * sstep(p))
                img = leak(hblur(both[:, off:off + W], 90 * math.sin(math.pi * p)), .45 * math.sin(math.pi * p))
        if t > BT[123]:
            img = leak(img, .8 * (t - BT[123]) / (BT[124] - BT[123]))
    # ---------- F: cartela nas paradas da banda ----------
    else:
        td = t - BT[124]
        bg = hero_frame(105)
        bg = blur(bg, 6) * .42
        glow = np.clip(1 - np.sqrt(((xx - W / 2) / 700) ** 2 + ((yy - 640) / 560) ** 2), 0, 1)[..., None] ** 2
        img = np.clip(bg + glow * LAR * .22, 0, 1) * (1 + .015 * td)
        img = leak(img, .8 * max(0, 1 - td / .4))
        lg = logo3d(int(td * FPS))
        lh, lw = lg.shape[:2]
        a = place(lg[..., 3], (W - lw) // 2, 230)
        rgb = np.zeros((H, W, 3), np.float32)
        y0 = 230
        rgb[y0:y0 + lh, (W - lw) // 2:(W - lw) // 2 + lw] = lg[:H - y0, :, :3][:lh]
        img = img * (1 - np.roll(blur(a, 22), 18, 0)[..., None] * .7)
        img = img * (1 - a[..., None]) + rgb * a[..., None]
        ly = 230 + lh + 40
        img = put_text(img, M_DATAS, (W - M_DATAS.shape[1]) // 2, ly + 520, CRE, BT[134], None, t, shadow=.4)
        img = put_text(img, M_LOCAL, (W - M_LOCAL.shape[1]) // 2, ly + 610, CRE * .88, BT[134] + .12, None, t, shadow=.4)
        img = put_text(img, M_TITO, (W - M_TITO.shape[1]) // 2, H - 120, CRE * .55, BT[134] + .3, None, t, shadow=0)
        # "É HOJE" bate na última parada
        if t >= BT[142] - .02:
            tp = t - (BT[142] - .02)
            s = 1.25 - .25 * expo(tp / .22)
            m = M_EHOJE
            mm = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize(
                (int(m.shape[1] * s), int(m.shape[0] * s)), Image.BILINEAR)).astype(np.float32) / 255
            a = place(mm, (W - mm.shape[1]) // 2, ly + 40 - (mm.shape[0] - EH_H) // 2) * expo(tp / .08)
            img = img * (1 - blur(a, 30)[..., None] * .6)
            img = img + blur(a, 50)[..., None] * LAR * .5 * max(0, 1 - tp / 1.2)   # calor em volta, esfriando
            img = img * (1 - a[..., None]) + LAR * a[..., None]
            img = leak(img, .55 * max(0, 1 - tp / .3))
    if t > DUR - 1.0:
        img = img * max(0, (DUR - t) / 1.0)
    # tremor no drop e na última parada
    for te, amp in ((BT[64], 26), (BT[142], 16)):
        if 0 <= t - te < .3:
            d = int(amp * math.exp(-(t - te) / .08) * math.sin((t - te) * 90))
            img = np.roll(img, d, 0)
    img = img * VIG + GRAIN[fi % 6]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


if __name__ == '__main__':
    if os.environ.get('PREVIA'):
        for s_ in os.environ['PREVIA'].split(','):
            Image.fromarray(frame(int(float(s_) * FPS))).save(f'{OUT}_{s_}.png')
            CACHE.clear()
        sys.exit()
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if AUD:
        cmd += ['-i', AUD, '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(NF):
        p.stdin.write(frame(fi).tobytes())
        if fi % 150 == 0:
            print(f'{fi}/{NF}', flush=True)
    p.stdin.close()
    p.wait()
    print('pronto', OUT)
