# "É HOJE" v2 — Expansão Camp 2026 (4/12). Vertical 1080×1920, 30 fps, ~34 s, refrão final de "1000 Graus".
# v2 (feedback "parece KineMaster"): cada efeito é VFX com motivo —
#   gancho = "É HOJE" 3D rastreado no gramado REAL do sítio, acendendo em brasa no drop (luz e sombra na grama);
#   close no metal (CG) → as brasas sobem e viram as luzes do louvor (movimento casado);
#   "PRA ADORAR." ATRÁS das pessoas (recorte RVM: as mãos passam na frente das palavras);
#   troca de seção por queima (borda em brasa, mesmo fogo do título);
#   "JUNTOS." dentro da foto do grupo em 2,5D (profundidade: o grupo fica na frente da palavra).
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
T0 = BT[64] - 0.40                       # o vídeo começa 0,4 s antes do drop
DUR = BT[142] + 2.9 - T0


def tb(i):
    return BT[i] - T0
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

# ---------------- linha do tempo (índices da grade de batidas; tempo do vídeo = tb(i)) ----------------
# (batida inicial, batida final, fonte, segundo de origem, modo)  modo: 'slow' | 'ramp' | 'cut' | 'photo'
SEGS = [
    (80, 88, 'L2', 2.0, 'cut'),                                       # "PRA ADORAR." atrás das pessoas (RVM)
    (88, 90, 'L1', 3, 'ramp'), (90, 92, 'L6', 4, 'ramp'), (92, 94, 'L3', 5, 'ramp'), (94, 96, 'L5', 5, 'ramp'),
    (96, 98, 'G2', 1, 'ramp'), (98, 100, 'G4', 1, 'ramp'), (100, 102, 'g24', 100, 'ramp'), (102, 104, 'v07', 8, 'ramp'),
    (104, 106, 'G5', 2, 'ramp'), (106, 108, 'g24', 208, 'ramp'), (108, 110, 'v09', 20, 'ramp'), (110, 112, 'G4', 3.5, 'ramp'),
    (112, 114, 'v10', 10, 'ramp'), (114, 116, 'g24', 172, 'ramp'),
    (116, 124, 'FOTO', 0, 'photo'),                                   # "JUNTOS." dentro da foto em 2,5D
]
SECOES = [(96, 102, 'PRA VIVER.')]
CACHE = {}


def seg_frames(k):
    if k not in CACHE:
        b0, b1, src, t0, modo = SEGS[k]
        dur = BT[b1] - BT[b0]
        if src == 'FOTO':
            CACHE[k] = None
        else:
            path, opt = SRC[src]
            need = dur * (1.45 if modo == 'ramp' else 1.0) + .15
            CACHE[k] = load(path, t0, need, **opt)
    for j in list(CACHE):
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


def seg_image(k, t, raw=False):
    b0, b1, src, t0, modo = SEGS[k]
    s0, s1 = tb(b0), tb(b1)
    tl, dur = t - s0, s1 - s0
    if modo == 'photo':
        return foto_25d(tl / dur)
    fr = seg_frames(k)
    if modo == 'ramp':       # entra rápido e desacelera (speed ramp), com leve push
        u = tl / dur
        src_t = dur * 1.45 * (1 - (1 - u) ** 1.8)
        z = 1 + .05 * u
    else:
        src_t = tl
        z = 1 + .04 * min(tl / 3.0, 1.0)
    i = min(int(src_t * FPS), len(fr) - 1)
    im = zoom_crop(fr[i], z)
    return (im, i, z) if raw else grade(im)


# ---------------- foto do grupo em 2,5D (profundidade Depth Anything) ----------------
FOTO = None


def foto_25d(u):
    """câmera entra na foto: cada pixel escala conforme a profundidade (perto cresce mais) → parallax real.
    "JUNTOS." fica numa profundidade entre o grupo e o fundo: as pessoas e as faixas passam na frente."""
    global FOTO
    if FOTO is None:
        im = Image.open(V + 'foto_grupo_expansao.jpg').convert('RGB')
        dp = Image.open(HP + 'grupo_depth.png')
        h0 = im.height
        cw = int(h0 * 9 / 16)
        x0 = (im.width - cw) // 2 + 20
        im = im.crop((x0, 0, x0 + cw, h0)).resize((W, H), Image.LANCZOS)
        dp = dp.crop((x0, 0, x0 + cw, h0)).resize((W, H), Image.BICUBIC)
        a = np.asarray(im).astype(np.float32) / 255
        d = np.asarray(dp).astype(np.float32) / 65535
        d = blur(d, 3)
        FOTO = (grade(a), d)
    a, d = FOTO
    e = sstep(u) * .55 + u * .45
    cx, cy = W * .5, H * .44
    zf = 1.10 + .04 * e + .22 * e * d          # o perto (grama, grupo) avança mais que o fundo
    sx = cx + (xx - cx) / zf
    sy = cy + (yy - cy) / zf - 40 * e * (1 - d)
    xi = np.clip(sx, 0, W - 1.001); yi = np.clip(sy, 0, H - 1.001)
    x0 = xi.astype(np.int32); y0 = yi.astype(np.int32); fx = (xi - x0)[..., None]; fy = (yi - y0)[..., None]
    out = (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x0 + 1] * fx * (1 - fy) + a[y0 + 1, x0] * (1 - fx) * fy + a[y0 + 1, x0 + 1] * fx * fy)
    dd = d[y0, x0]
    return out, dd


def seg_at(t):
    for k, sg in enumerate(SEGS):
        if tb(sg[0]) <= t < tb(sg[1]):
            return k
    return None


def montage_img(t):
    k = seg_at(t)
    img = seg_image(k, t)
    if isinstance(img, tuple):
        img = img[0]
    b0 = SEGS[k][0]
    if t - tb(b0) < 2 / FPS and k > 0:
        img = leak(img, .1)                                   # micro-flash de corte (2 quadros)
    return img


# ---------------- plano 3D e drone com a logo (vindos do PC) ----------------
def load_full(path):
    w0, h0 = probe(path)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


HERO = None
FOGO = None             # gancho: "É HOJE" rastreado no drone (render do PC, já composto com a placa)
ALFA = None             # recorte das pessoas do louvor (RVM)


def hero_frame(i):
    global HERO
    if HERO is None:
        HERO = load_full(HP + 'hoje_3d.mp4')
    a = HERO[min(max(i, 0), len(HERO) - 1)].astype(np.float32) / 255
    L = (a * [.3, .59, .11]).sum(-1, keepdims=True)
    sh = np.clip(1 - L / .25, 0, 1) ** 2
    return np.clip(a * (1 - sh * .5) + AZU * sh * .5, 0, 1)        # pretos do 3D puxados ao azul-marinho


FP = json.load(open('camp/hoje/fogo_proj.json'))


def fogo_heat(i):
    f = i - 12
    if f < 0:
        return 0.0
    e = 1 - (1 - min(f / 12, 1)) ** 3
    return e * (1 - .25 * (1 - (1 - min(max((f - 12) / 40, 0), 1)) ** 3))


def fogo_frame(i):
    """faixa larga do drone (já composta no Blender) → recorte 9:16 que acompanha as letras + luz da brasa na grama."""
    global FOGO
    if FOGO is None:
        path = HP + 'hoje_drone.mp4'
        w0, h0 = probe(path)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        FOGO = np.frombuffer(raw, np.uint8).reshape(-1, h0, w0, 3)
    fr = FOGO[min(max(i, 0), len(FOGO) - 1)]
    h0, w0 = fr.shape[:2]
    b0, b1 = FP['band']
    q = FP['q'][min(max(i, 0), len(FP['q']) - 1)]
    k = w0 / (b1 - b0)                               # px da faixa por px da placa
    cw = int(h0 * 9 / 16)
    vc = q['u'] - 4                                  # centro visual das letras (medido no render)
    cx = np.clip(vc, b0 + cw / k / 2, 1095 - cw / k / 2)   # nunca pega a marca d'água (x > 1095)
    x0 = int((cx - b0) * k - cw / 2)
    crop = fr[:, x0:x0 + cw]
    im = np.asarray(Image.fromarray(crop).resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    # luz da brasa caindo na grama à frente das letras (some com o calor)
    sc = H / h0                                       # px de saída por px da faixa
    gx, gy = ((vc - b0) * k - x0) * sc, (q['v'] + 6) * k * sc
    rx, ry = 150 * q['s'] * k * sc, 40 * q['s'] * k * sc
    g = np.clip(1 - ((xx - gx) / rx) ** 2 - ((yy - gy) / ry) ** 2, 0, 1) ** 1.6 * fogo_heat(i)
    im = 1 - (1 - im) * (1 - g[..., None] * LAR * .55)
    im = grade(im, 1.0)
    # brasa: o metal quente estoura para amarelo na correção → recolore pelo brilho numa rampa vermelho→laranja→âmbar
    Lm = (im * [.3, .59, .11]).sum(-1, keepdims=True)
    hot = np.clip((im[..., :1] - im[..., 2:3] - .25) / .25, 0, 1) * np.clip((Lm - .35) / .25, 0, 1)
    ramp = np.clip(np.where(Lm < .75, np.array([.55, .12, .02]) + (LAR - [.55, .12, .02]) * (Lm / .75),
                            LAR + (np.array([1.0, .72, .42]) - LAR) * ((Lm - .75) / .25)), 0, 1)
    return im * (1 - hot) + ramp * hot


def alfa_frame(i):
    global ALFA
    if ALFA is None:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', HP + 'retiro_L2_2.0_alfa.mp4', '-vf',
                              f'scale={int(W * 1.08)}:{int(H * 1.08)}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                             capture_output=True).stdout
        ALFA = np.frombuffer(raw, np.uint8).reshape(-1, int(H * 1.08), int(W * 1.08))
    return ALFA[min(max(i, 0), len(ALFA) - 1)]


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
M_ADORAR = tmask('PRA ADORAR.', font('Anton-Regular.ttf', 178), 4)
M_JUNTOS = tmask('JUNTOS.', font('Anton-Regular.ttf', 330), 6)
M_SEC = {nm: tmask(nm, font('Anton-Regular.ttf', 170), 4) for _, _, nm in SECOES}
# cartela
M_DATAS = tmask('4 · 5 · 6  DE  DEZEMBRO', font('Inter.ttf', 54, 'ExtraBold'), 4)
M_LOCAL = tmask('SÍTIO RETIRO DAS PEDRAS  ·  RAVENA, SABARÁ/MG', font('Inter.ttf', 33, 'SemiBold'), 2)
M_TITO = tmask('Imagens aéreas: Tito Filmes', font('Inter.ttf', 24, 'Medium'), 1)
# "É HOJE" da cartela: lettering em 2D, mesma ideia do 3D (É serifado itálico encaixado sobre o HOJE em Anton)
_mh = tmask('HOJE', font('Anton-Regular.ttf', 300), 6)
_me = tmask('É', font('InstrumentSerif-Italic.ttf', 430))
EH_W = _mh.shape[1]
_ov = int(_mh.shape[0] * .12)                                # o É encosta no H (lettering, não duas linhas soltas)
EH_H = _mh.shape[0] + _me.shape[0] - _ov
M_EHOJE = np.zeros((EH_H, EH_W), np.float32)
M_EHOJE[EH_H - _mh.shape[0]:, :] = _mh
_ex = 10
M_EHOJE[:_me.shape[0], _ex:_ex + _me.shape[1]] = np.maximum(M_EHOJE[:_me.shape[0], _ex:_ex + _me.shape[1]], _me)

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


def burn_mask(t, t0, dur=.36, seed=0):
    """queima: a borda sobe com contorno orgânico (ruído suave), linha fina em brasa e um rastro escurecido logo atrás."""
    p = (t - t0) / dur
    z = np.zeros((H, W), np.float32)
    if p <= 0:
        return z, z, z
    lvl = (1 - yy / H) * .8 + BURN_NOISE[seed] * .2
    front = sstep(p) * 1.12
    m = np.clip((front - lvl) / .006, 0, 1)
    edge = np.exp(-((front - lvl) / .006) ** 2) * (p < 1.02)
    char = np.clip(1 - (lvl - front) / .03, 0, 1) * (lvl > front) * (p < 1.02)   # papel tostando antes da borda
    return m, edge, char


_r = np.random.default_rng(9)
BURN_NOISE = []
for _ in range(2):
    n = np.zeros((H, W), np.float32)
    for sc_, amp in ((60, .5), (180, .3), (420, .2)):
        g = _r.random((H // sc_ + 3, W // sc_ + 3)).astype(np.float32)
        n += np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize(((W // sc_ + 3) * sc_, (H // sc_ + 3) * sc_), Image.BICUBIC))[:H, :W] / 255 * amp
    BURN_NOISE.append(blur(n, 6))


def text_behind(img, m, x, y, col, t, t_in, t_out, matte):
    """letreiro com as pessoas NA FRENTE (matte 0..1 = pessoa)."""
    before = img.copy()
    img = put_text(img, m, x, y, col, t_in, t_out, t, shadow=.35)
    return img * (1 - matte[..., None]) + before * matte[..., None]


def scene(t):
    fi = int(round(t * FPS))
    # ---------- 1. GANCHO: drone real + "É HOJE" 3D rastreado, acende no drop (t = 0,4 s) ----------
    if t < tb(72):
        img = fogo_frame(fi)
        if t < .12:
            img = img * (.35 + .65 * t / .12)
    # ---------- 2. close no metal em brasa (CG); no fim a câmera sobe com as brasas ----------
    elif t < tb(80):
        i = 14 + int(round((t - tb(72)) * FPS))
        img = hero_frame(i)
        if t > tb(80) - .2:                                    # tilt para cima seguindo as brasas → luzes do louvor
            p = (t - (tb(80) - .2)) / .2
            nxt = montage_img(tb(80))
            both = np.concatenate([nxt, img], 0)              # o próximo plano vem de cima
            off = int(H * (1 - sstep(p)))
            img = leak(vblur(both[off:off + H], 140 * math.sin(math.pi * p)), .35 * math.sin(math.pi * p))
    # ---------- 3. louvor: "PRA ADORAR." atrás das pessoas ----------
    elif t < tb(96):
        k = seg_at(t)
        if SEGS[k][0] == 80:
            im, i, z = seg_image(k, t, raw=True)
            img = grade(im)
            a8 = alfa_frame(i)
            mt = zoom_crop(np.repeat(a8[..., None], 3, -1), z)[..., 0]
            mt = np.clip((mt - .5) / .3, 0, 1)            # só o recorte firme (quem está atrás vira 'fumaça' no RVM)
            img = text_behind(img, M_ADORAR, (W - M_ADORAR.shape[1]) // 2, 700, CRE, t, tb(80) + .25, tb(87) + .1, mt)
            if t < tb(80) + .2:                                # chegada do tilt
                p = .5 + (t - tb(80)) / .4
                img = leak(vblur(img, 140 * math.sin(math.pi * p)), .35 * math.sin(math.pi * p))
        else:
            img = montage_img(t)
    # ---------- 4. gincana: entra por QUEIMA; "PRA VIVER." ----------
    elif t < tb(116):
        img = montage_img(t)
        for a0, a1, nm in SECOES:
            if tb(a0) <= t < tb(a1):
                m = M_SEC[nm]
                img = put_text(img, m, (W - m.shape[1]) // 2, 1440, CRE, tb(a0) + .2, tb(a1) - .2, t)
    # ---------- 5. "JUNTOS." dentro da foto do grupo (2,5D) ----------
    elif t < tb(124):
        k = seg_at(t)
        img, dd = seg_image(k, t)
        mt = np.clip((dd - .172) / .02, 0, 1)                # grupo e faixas (perto) na frente; pérgola e casa atrás
        img = text_behind(img, M_JUNTOS, (W - M_JUNTOS.shape[1]) // 2, 560, CRE, t, tb(116) + .3, None, mt)
        if t > tb(123):
            img = leak(img, .8 * (t - tb(123)) / (tb(124) - tb(123)))
    # ---------- 6. cartela nas paradas da banda ----------
    else:
        td = t - tb(124)
        img = cartela_bg(td)
        img = leak(img, .8 * max(0, 1 - td / .4))
        lg = logo3d(int(td * FPS))
        lh, lw = lg.shape[:2]
        LY = 170
        a = place(lg[..., 3], (W - lw) // 2, LY)
        rgb = np.zeros((H, W, 3), np.float32)
        rgb[LY:LY + lh, (W - lw) // 2:(W - lw) // 2 + lw] = lg[:, :, :3]
        img = img * (1 - np.roll(blur(a, 22), 18, 0)[..., None] * .7)
        img = img * (1 - a[..., None]) + rgb * a[..., None]
        ly = LY + lh + 70
        img = put_text(img, M_DATAS, (W - M_DATAS.shape[1]) // 2, ly + EH_H + 90, CRE, tb(129), None, t, shadow=.4)
        img = put_text(img, M_LOCAL, (W - M_LOCAL.shape[1]) // 2, ly + EH_H + 180, CRE * .88, tb(134), None, t, shadow=.4)
        img = put_text(img, M_TITO, (W - M_TITO.shape[1]) // 2, H - 120, CRE * .55, tb(134) + .3, None, t, shadow=0)
        if t >= tb(142) - .02:
            tp = t - (tb(142) - .02)
            s_ = 1.25 - .25 * expo(tp / .22)
            m = M_EHOJE
            mm = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize(
                (int(m.shape[1] * s_), int(m.shape[0] * s_)), Image.BILINEAR)).astype(np.float32) / 255
            a = place(mm, (W - mm.shape[1]) // 2, ly - (mm.shape[0] - EH_H) // 2) * expo(tp / .08)
            img = img * (1 - blur(a, 30)[..., None] * .6)
            img = img + blur(a, 50)[..., None] * LAR * .5 * max(0, 1 - tp / 1.2)
            img = img * (1 - a[..., None]) + LAR * a[..., None]
            img = leak(img, .55 * max(0, 1 - tp / .3))
    return img


CBG = None


def cartela_bg(td):
    """fundo da cartela: o mesmo forno do plano 3D, mas só a luz e as brasas (sem letras competindo)."""
    global CBG
    if CBG is None:
        h = hero_frame(105)
        CBG = blur(h, 40) * .36                              # o forno do 3D vira só calor ao fundo
    g = np.clip(1 - np.sqrt(((xx - W / 2) / 760) ** 2 + ((yy - 900) / 700) ** 2), 0, 1)[..., None] ** 2
    return np.clip(CBG * (1 + .02 * td) + g * LAR * .12, 0, 1)


BURNS = [(tb(96), 0), (tb(116), 1)]
BW = .36


def frame(fi):
    t = fi / FPS
    img = None
    for tq, sd in BURNS:                    # troca de seção por QUEIMA: o plano novo aparece por baixo da brasa
        if tq - BW / 2 <= t < tq + BW / 2:
            old = scene(min(t, tq - 1e-3))
            new = scene(max(t, tq))
            m, edge, char = burn_mask(t, tq - BW / 2, BW, sd)
            old = old * (1 - .65 * char[..., None]) + np.array([.08, .03, .01]) * .65 * char[..., None]
            img = old * (1 - m[..., None]) + new * m[..., None]
            img = 1 - (1 - img) * (1 - np.clip(edge * 1.3, 0, 1)[..., None] * np.array([1, .62, .25]))   # linha em brasa
            img = img + blur(edge, 14)[..., None] * LAR * .45
    if img is None:
        img = scene(t)
    if t > DUR - 1.0:
        img = img * max(0, (DUR - t) / 1.0)
    for te, amp in ((tb(64), 24), (tb(142), 16)):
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
