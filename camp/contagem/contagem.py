# Contagem regressiva EXPANSÃO CAMP 2026 — vídeo vertical 1080×1920 (Status/Stories/Reels), 12 s, 30 fps.
# uso: python3 camp/contagem/contagem.py <N> <saida.mp4> [musica.mp3 inicio_s]
#   N = 4, 3, 2, 1 (faltam N dias) ou 0 (É HOJE). Sem música gera vídeo mudo (para pôr a música depois).
# Material: vídeos dos retiros anteriores (grupo: gincana, comemoração, jogo) + foto de grupo + logo oficial.
# Regras seguidas: legendas de terceiros recortadas; só grupo; safe zone do Reels (topo 270, base 670, lados 65).
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

N = int(sys.argv[1])
OUT = sys.argv[2]
MUS = sys.argv[3] if len(sys.argv) > 3 else None
MUS_T0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
W, H, FPS, DUR = 1080, 1920, 30, 12.0
NF = int(DUR * FPS)
F = '/root/.local/share/fonts/'
C = 'assets/camp/'
V = C + '06_videos_2025/'
PK = 'assets/packs/'
LAR, FER, CRE, NAV, PRE = (np.array(c, np.float32) / 255 for c in ((226, 99, 42), (200, 80, 30), (246, 236, 220), (29, 42, 56), (11, 13, 16)))
rng = np.random.default_rng(N)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# ---------------- tempos (s) — ajustar às frases da música quando ela chegar ----------------
T_NUM = 1.2      # entra o número gigante
T_CUTS = 4.0      # começam os cortes de memória
T_END = 8.6       # cartela final
CUT_LEN = 1.15


def font(n, s, v=None):
    f = ImageFont.truetype(F + n, int(s))
    if v:
        f.set_variation_by_name(v)
    return f


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def ease_back(t, k=1.6):
    t = min(max(t, 0.0), 1.0)
    return 1 + (k + 1) * (t - 1) ** 3 + k * (t - 1) ** 2


# ---------------- clipes (cortes sem legendas de terceiros) ----------------
def load_clip(path, t0, dur, top=0.0, bottom=1.0, cx=.5):
    """decodifica um trecho, recorta faixa limpa (top..bottom da altura), enquadra 9:16 e escala p/ 1080×1920."""
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                         '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    w0, h0 = int(pr[0]), int(pr[1])
    y0, y1 = int(h0 * top), int(h0 * bottom)
    ch = y1 - y0
    cw = min(w0, int(ch * 9 / 16) // 2 * 2)
    ch = int(cw * 16 / 9) // 2 * 2
    x0 = int((w0 - cw) * cx)
    vf = f'crop={cw}:{ch}:{x0}:{y0},scale={W}:{H}:flags=lanczos,fps={FPS}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(dur), '-i', path, '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return fr


def grade(fr, k=1.0):
    """look da campanha: contraste, pretos quentes-escuros, laranja nas luzes, leve dessaturação."""
    a = fr.astype(np.float32) / 255
    L = (a * [.3, .59, .11]).sum(-1, keepdims=True)
    a = L + (a - L) * .78
    a = np.clip((a - .5) * 1.15 + .48, 0, 1)
    a = a * (1 - .25 * L) + (LAR * 1.1) * .25 * L * L          # luzes puxam pro laranja
    a = a * np.array([1.03, .99, .93])
    return np.clip(a * k, 0, 1)


print('carregando clipes…', flush=True)
P = C + '08_videos_pc/retiro_'
# cada dia mostra um lado do Camp (variedade na série):
#   4 = o lugar · 3 = o louvor · 2 = a diversão · 1 = a comunhão · 0 = tudo
TEMA = {
    4: dict(hook=(P + 'D1.mp4', 0), num=(P + 'sitio.mp4', 2), cuts=[(P + 'D2.mp4', 0), (P + 'D3.mp4', 0), (P + 'D4.mp4', 0), (P + 'L2.mp4', 3)],
            frases=[('O SÍTIO', ''), ('', 'te espera.'), ('3 DIAS', ''), ('vem ', 'VIVER ISSO.')]),
    3: dict(hook=(P + 'L2.mp4', 0), num=(P + 'L5.mp4', 2), cuts=[(P + 'L1.mp4', 1), (P + 'L3.mp4', 1), (P + 'L6.mp4', 1), (P + 'L4.mp4', 0)],
            frases=[('3 DIAS', ''), ('', 'com Deus.'), ('ADORAÇÃO', ''), ('vem ', 'VIVER ISSO.')]),
    2: dict(hook=(P + 'G1.mp4', 0), num=(P + 'G3.mp4', 0), cuts=[(P + 'G2.mp4', 1), (V + 'v07.mp4', 6), (P + 'G4.mp4', 1), (V + 'v09.mp4', 12)],
            frases=[('GINCANA', ''), ('', 'risada.'), ('ALEGRIA', ''), ('vem ', 'VIVER ISSO.')]),
    1: dict(hook=(V + 'v08.mp4', 4), num=(P + 'L1.mp4', 2), cuts=[(V + 'v08.mp4', 10), (P + 'G5.mp4', 1), (V + 'v10.mp4', 6), (P + 'L6.mp4', 3)],
            frases=[('COMUNHÃO', ''), ('', 'amigos.'), ('PROPÓSITO', ''), ('é ', 'AMANHÃ.')]),
    0: dict(hook=(P + 'L5.mp4', 0), num=(P + 'D1.mp4', 0), cuts=[(P + 'L2.mp4', 4), (P + 'G1.mp4', 2), (P + 'D4.mp4', 0), (P + 'L3.mp4', 3)],
            frases=[('CHEGOU', ''), ('', 'o dia.'), ('NOS VEMOS', ''), ('', 'no sítio.')]),
}[N]


def load(src, dur):
    path, t0 = src
    top = .24 if 'v08' in path else (.2 if 'v09' in path else (.05 if 'v07' in path or 'v10' in path else 0))
    bottom = .9 if 'v10' in path else 1.0
    return load_clip(path, t0, dur, top=top, bottom=bottom)


CL = {'hook': load(TEMA['hook'], 1.5), 'num': load(TEMA['num'], 3.5)}
for k_, src in enumerate(TEMA['cuts']):
    CL[f'c{k_}'] = load(src, 1.3)
PHRASES_T = TEMA['frases']


def clip(name, i):
    c = CL[name]
    return c[min(i, len(c) - 1)]


# ---------------- elementos estáticos ----------------
def text_mask(txt, f, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    ws = [d.textlength(ch, font=f) for ch in txt]
    bb = d.textbbox((0, 0), txt, font=f)
    m = Image.new('L', (int(sum(ws) + track * (len(txt) - 1)) + 40, bb[3] + 40), 0)
    dm = ImageDraw.Draw(m)
    x = 20
    for ch, cw in zip(txt, ws):
        dm.text((x, 10), ch, font=f, fill=255)
        x += cw + track
    return m.crop(m.getbbox())


def paste_mask(canvas_a, m, x, y, op=1.0):
    a = np.asarray(m).astype(np.float32) / 255 * op
    h, w = a.shape
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 > x0 and y1 > y0:
        canvas_a[y0:y1, x0:x1] = np.maximum(canvas_a[y0:y1, x0:x1], a[y0 - y:y1 - y, x0 - x:x1 - x])


def over(img, rgb, a):
    a = a[..., None]
    return img * (1 - a) + rgb * a


label = 'É' if N == 0 else ('FALTA' if N == 1 else 'FALTAM')
big = 'HOJE' if N == 0 else str(N)
unit = '' if N == 0 else ('DIA' if N == 1 else 'DIAS')

# número gigante (máscara) — lettering como no flyer: inclinação própria
fbig = font('Anton-Regular.ttf', 1150 if N else 470)
mb = text_mask(big, fbig)
mb = mb.rotate(-4 if N else -3, expand=True, resample=Image.BICUBIC)
if mb.width > W - 130:
    mb = mb.resize((W - 130, int(mb.height * (W - 130) / mb.width)), Image.LANCZOS)
BIG_A = np.zeros((H, W), np.float32)
bx, by = (W - mb.width) // 2, 470 if N else 620
paste_mask(BIG_A, mb, bx, by)
BIG_BOX = (by, by + mb.height)
# contorno creme deslocado (eco do flyer)
Bi = Image.fromarray((BIG_A * 255).astype(np.uint8))
RING = np.clip(np.asarray(Bi.filter(ImageFilter.MaxFilter(9))).astype(np.float32) - np.asarray(Bi).astype(np.float32), 0, 255) / 255
RING = np.roll(np.roll(RING, 16, 0), -16, 1) * (1 - BIG_A)
EDGE_IN = np.asarray(Bi.filter(ImageFilter.MinFilter(17))).astype(np.float32) / 255
BIG_SH = np.asarray(Bi.filter(ImageFilter.GaussianBlur(28))).astype(np.float32) / 255

# "FALTAM" e "DIAS"
m_lab = text_mask(label, font('Anton-Regular.ttf', 150), track=10)
m_unit = None
if unit:
    m_unit = text_mask(unit, font('Storm Gust.ttf', 330)).rotate(7, expand=True, resample=Image.BICUBIC)

# frases dos cortes (palavra forte em Anton + acento em Instrument Serif itálico) — mensagens já aprovadas na campanha
CUTS = ['c0', 'c1', 'c2', 'c3']

# cartela final
logo = Image.open(C + '02_logos/expansao_camp_nova_contagem_laranja.png').convert('RGBA')
logo = logo.crop(logo.getbbox())
logo = logo.resize((720, round(logo.height * 720 / logo.width)), Image.LANCZOS)
LOGO = np.asarray(logo).astype(np.float32) / 255
grp = Image.open(V + 'foto_grupo_expansao.jpg').convert('RGB')
k = max(W / grp.width, 1100 / grp.height)
grp = grp.resize((int(grp.width * k), int(grp.height * k)), Image.LANCZOS)
gx = (grp.width - W) // 2
GRP = grade(np.asarray(grp.crop((gx, 0, gx + W, 1100)))[None], .75)[0]
GRP_M = np.clip(1 - np.abs(np.linspace(-1, 1, 1100))[:, None] ** 2.2, 0, 1) * np.ones((1, W))

GRAIN = [rng.normal(0, .03, (H, W, 1)).astype(np.float32) for _ in range(4)]
VIG = np.clip(1.25 - np.sqrt(((xx / W - .5) * 1.2) ** 2 + (yy / H - .5) ** 2) * 1.35, .3, 1)[..., None]


def text_layer(img, m, x, y, col, prog=1.0, op=1.0, shadow=True):
    """revela a máscara de baixo pra cima (entrada por máscara, expo-out)."""
    a = np.zeros((H, W), np.float32)
    paste_mask(a, m, x, y, op)
    if prog < 1:
        cut = y + m.height * (1 - ease(prog))
        a *= (yy >= cut)
        a = np.roll(a, int(40 * (1 - ease(prog))), 0)
    if shadow:
        sh = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255
        img = img * (1 - sh[..., None] * .55)
    return over(img, col, a)


def frame(f):
    t = f / FPS
    # ---------- A: gancho — o jogo à noite + "FALTAM" ----------
    if t < T_NUM:
        img = grade(clip('hook', f)[None])[0]
        img = img * (.75 + .25 * ease(t / .4))
        p = (t - .15) / .45
        img = text_layer(img, m_lab, (W - m_lab.width) // 2, 820, CRE, p)
    # ---------- B: número gigante com o vídeo dentro ----------
    elif t < T_CUTS:
        tb = t - T_NUM
        i = f - int(T_NUM * FPS)
        bgv = grade(clip('num', i)[None], .22)[0]
        bgv = np.asarray(Image.fromarray((bgv * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255
        img = bgv * .9 + PRE * .1
        inside = np.clip(grade(clip('num', i)[None], 1.25)[0] * .8 + LAR * .2, 0, 1)
        s = 1.12 - .12 * ease(tb / .7)                            # o número "assenta"
        if abs(s - 1) > 1e-3:
            M = np.asarray(Image.fromarray((BIG_A * 255).astype(np.uint8)).resize((int(W * s), int(H * s)), Image.BILINEAR)).astype(np.float32) / 255
            ox, oy = (M.shape[1] - W) // 2, (M.shape[0] - H) // 2
            A = M[oy:oy + H, ox:ox + W]
        else:
            A = BIG_A
        A = A * ease(tb / .25)
        img = img * (1 - BIG_SH[..., None] * .6 * ease(tb / .4))
        img = over(img, CRE, np.clip(A - EDGE_IN * (A > 0), 0, 1))  # borda creme
        img = over(img, inside, EDGE_IN * A)                       # vídeo dentro do número
        img = over(img, CRE, RING * .85 * ease((tb - .3) / .4))
        img = text_layer(img, m_lab, (W - m_lab.width) // 2, 285 if N else 430, CRE, 1.0, shadow=True)
        if m_unit is not None:
            pr = ease((tb - .55) / .5)
            a = np.zeros((H, W), np.float32)
            paste_mask(a, m_unit, (W - m_unit.width) // 2 + 40, BIG_BOX[1] - 300)
            a *= (xx < (W - m_unit.width) / 2 + 30 + m_unit.width * pr)  # pincel "pintando"
            sh = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))).astype(np.float32) / 255
            img = img * (1 - sh[..., None] * .6)
            img = over(img, CRE, a)
    # ---------- C: memórias (cortes) ----------
    elif t < T_END:
        tc = t - T_CUTS
        k_ = min(int(tc / CUT_LEN), 3)
        i = int((tc - k_ * CUT_LEN) * FPS)
        img = grade(clip(CUTS[k_], i)[None])[0]
        # zoom lento contínuo
        z = 1.0 + .06 * (tc - k_ * CUT_LEN) / CUT_LEN
        if z > 1.001:
            im = Image.fromarray((img * 255).astype(np.uint8)).resize((int(W * z), int(H * z)), Image.BILINEAR)
            ox, oy = (im.width - W) // 2, (im.height - H) // 2
            img = np.asarray(im.crop((ox, oy, ox + W, oy + H))).astype(np.float32) / 255
        img = img * (1 - np.clip((yy - 900) / 800, 0, 1)[..., None] * .55)     # escurece base p/ texto
        a1, a2 = PHRASES_T[k_]
        strong, acc = (a1, a2) if a1 and not a2 else ((a2, a1.strip()) if a1 and a2 else ('', a2))
        pr = (tc - k_ * CUT_LEN) / .35
        y = 1020
        if strong:
            ms = text_mask(strong, font('Anton-Regular.ttf', 170), track=4)
            img = text_layer(img, ms, (W - ms.width) // 2, y, CRE, pr)
        if acc:
            ma = text_mask(acc, font('InstrumentSerif-Italic.ttf', 140))
            img = text_layer(img, ma, (W - ma.width) // 2, y - (150 if strong else -10), LAR, pr)
        # selo pequeno com a contagem
        chip = text_mask(f'{label} {big}{" " + unit if unit else ""}' if N else 'É HOJE', font('Inter.ttf', 34, 'ExtraBold'), track=2)
        a = np.zeros((H, W), np.float32)
        a[300:300 + chip.height + 28, 65:65 + chip.width + 40] = 1
        img = over(img, LAR, a * .95)
        img = text_layer(img, chip, 85, 314, PRE, 1.0, shadow=False)
    # ---------- D: cartela final ----------
    else:
        td = t - T_END
        img = np.ones((H, W, 3), np.float32) * PRE
        g = GRP * GRP_M[..., None]
        img[700:1800] = img[700:1800] * (1 - GRP_M[..., None] * .8) + GRP * GRP_M[..., None] * .8
        img = 1 - (1 - img) * (1 - np.clip(1 - np.sqrt(((xx - W / 2) / 700) ** 2 + ((yy - 720) / 520) ** 2), 0, 1)[..., None] ** 1.8 * LAR * .35)
        # logo cai e assenta
        pl = ease_back(td / .55)
        ly = int(290 + (1 - pl) * -200)
        a = np.zeros((H, W), np.float32)
        rgb = np.zeros((H, W, 3), np.float32)
        lh, lw = LOGO.shape[:2]
        lx = (W - lw) // 2
        y0, y1 = max(ly, 0), min(ly + lh, H)
        if y1 > y0:
            a[y0:y1, lx:lx + lw] = LOGO[y0 - ly:y1 - ly, :, 3] * ease(td / .25)
            rgb[y0:y1, lx:lx + lw] = LOGO[y0 - ly:y1 - ly, :, :3]
        sh = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))).astype(np.float32) / 255
        img = img * (1 - np.roll(sh, 14, 0)[..., None] * .7)
        img = over(img, rgb, a)
        # contagem em destaque
        cnt = text_mask(f'{label} {big} {unit}'.strip() if N else 'É HOJE!', font('Anton-Regular.ttf', 120), track=6)
        img = text_layer(img, cnt, (W - cnt.width) // 2, 770, LAR, (td - .35) / .4)
        m1 = text_mask('4 · 5 · 6  DE  DEZEMBRO', font('Inter.ttf', 54, 'ExtraBold'), track=3)
        img = text_layer(img, m1, (W - m1.width) // 2, 930, CRE, (td - .55) / .4)
        m2 = text_mask('SÍTIO RETIRO DAS PEDRAS  ·  SABARÁ/MG', font('Inter.ttf', 36, 'SemiBold'), track=2)
        img = text_layer(img, m2, (W - m2.width) // 2, 1010, CRE * .85, (td - .7) / .4)
    img = img * VIG + GRAIN[f % 4]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


if __name__ == '__main__':
    if os.environ.get('PREVIA'):
        for s_ in os.environ['PREVIA'].split(','):
            Image.fromarray(frame(int(float(s_) * FPS))).save(f'{OUT}_{s_}.png')
        sys.exit()
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if MUS:
        cmd += ['-ss', str(MUS_T0), '-t', str(DUR), '-i', MUS, '-af', f'afade=t=in:d=0.3,afade=t=out:st={DUR - 0.6}:d=0.6,loudnorm=I=-14:TP=-1.5',
                '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(NF):
        p.stdin.write(frame(f).tobytes())
        if f % 60 == 0:
            print(f'{f}/{NF}', flush=True)
    p.stdin.close()
    p.wait()
    print('pronto', OUT)
