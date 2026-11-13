# Flyer do Vitor v3 — mais elementos, feitos para esta arte:
# fotos de culto em duotom + palavra da marca repetida + chevrons da marca (seta do Expansão)
# + raios de luz desenhados saindo da Bíblia (ilustração própria) + luz da Bíblia no rosto
# + cópia fantasma + texto vertical lateral + selo circular + retícula, poeira e névoa.
# uso: python3 compor_vitor_v3.py saida.png
import math
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 2160, 2700
AC = 'assets/packs/Acervo pessoal/Pessoas em igrejas/'
PK = 'assets/packs/'
FONT = '/root/.local/share/fonts/'
YEL = (245, 183, 10)
CREAM = (243, 232, 208)
DARK, LIGHT = (9, 8, 7), (226, 205, 160)
rng = np.random.default_rng(11)


# ---------------- utilitários ----------------
def f32(im):
    return np.asarray(im.convert('RGB')).astype(np.float32) / 255


def cover(path, w, h, ox=.5, oy=.5, zoom=1.0, flip=False):
    im = Image.open(path).convert('RGB')
    if flip:
        im = ImageOps.mirror(im)
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = int((im.width - w) * ox), int((im.height - h) * oy)
    return im.crop((x, y, x + w, y + h))


def duotone(rgb, dark=DARK, light=LIGHT, contrast=1.2, gamma=1.0):
    L = (rgb * [.3, .59, .11]).sum(-1, keepdims=True)
    L = np.clip((L - .5) * contrast + .5, 0, 1) ** gamma
    return np.array(dark) / 255 * (1 - L) + np.array(light) / 255 * L


def radial(w, h, cx, cy, rx, ry, p=1.6):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return np.clip(1 - np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2), 0, 1) ** p


def blend(base, layer, mask, x=0, y=0, mode='normal', op=1.0):
    h, w = layer.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return base
    l = layer[y0 - y:y1 - y, x0 - x:x1 - x]
    m = mask[y0 - y:y1 - y, x0 - x:x1 - x][..., None] * op
    b = base[y0:y1, x0:x1]
    r = {'screen': lambda: 1 - (1 - b) * (1 - l), 'multiply': lambda: b * l,
         'normal': lambda: l}[mode]()
    base[y0:y1, x0:x1] = b * (1 - m) + r * m
    return base


def rgba(base, im, x=0, y=0, op=1.0, mode='normal'):
    a = np.asarray(im).astype(np.float32) / 255
    return blend(base, a[..., :3], a[..., 3], x, y, mode, op)


def screen_full(base, layer, op=1.0):
    return 1 - (1 - base) * (1 - layer * op)


def font(name, size, var=None):
    f = ImageFont.truetype(FONT + name, size)
    if var:
        f.set_variation_by_name(var)
    return f


def chevron(w, h, t):
    """polígono da seta (chevron) da marca apontando para a direita."""
    return [(0, 0), (t, 0), (w, h / 2), (t, h), (0, h), (w - t, h / 2)]


def textured(mask_img, color, tex_path, amount=.35):
    """texto/forma com textura comendo a tinta (grunge)."""
    m = np.asarray(mask_img).astype(np.float32) / 255
    tex = f32(cover(tex_path, m.shape[1], m.shape[0])).mean(-1)
    a = m * (1 - amount * tex)
    rgb = np.ones((*m.shape, 3)) * np.array(color) / 255 * (1 - .2 * tex[..., None])
    return Image.fromarray((np.dstack([rgb, a]) * 255).astype(np.uint8), 'RGBA')


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# ================= 1. FUNDO FOTOGRÁFICO =================
img = np.ones((H, W, 3), np.float32) * np.array(DARK) / 255
a = duotone(f32(cover(AC + 'igreja-louvando-a-deus.jpg', W, 1500, oy=.4)), contrast=1.3, gamma=1.1)
img = blend(img, a, np.clip((np.arange(1500)[:, None] - 120) / 600, 0, 1) * np.ones((1, W)), 0, 1150, op=.55)
b = duotone(f32(cover(AC + 'culto-em-igreja-nos-estados-unidos.jpg', 1300, 1150, ox=.25)), contrast=1.35)
img = blend(img, b, radial(1300, 1150, 560, 560, 760, 640, 1.1), -200, 260, op=.5)
c = duotone(f32(cover(AC + 'louvor na igreja (1).jpg', 1300, 1050, flip=True)), contrast=1.25, gamma=.9)
img = blend(img, c, radial(1300, 1050, 700, 430, 760, 620, 1.1), 960, 120, op=.55)
d_ = duotone(f32(cover(AC + 'como-adorar-a-deus-na-igreja-local.jpg', 1100, 800)), contrast=1.3)
img = blend(img, d_, radial(1100, 800, 550, 420, 600, 420, 1.3), 1150, 1250, op=.4)

# palavra da marca repetida (3 linhas, como no post da Lâmpada)
lay = Image.new('L', (W, 1250), 0)
dr = ImageDraw.Draw(lay)
fg = font('Anton-Regular.ttf', 430)
for i, yo in enumerate((-110, 300, 710)):
    t = 'EXPANSÃO'
    dr.text(((W - dr.textlength(t, font=fg)) / 2 + (i - 1) * 260, yo), t, font=fg, fill=255)
gm = np.asarray(lay).astype(np.float32) / 255 * np.clip(1 - np.arange(1250)[:, None] / 1250, 0, 1)
img = blend(img, np.ones((1250, W, 3)) * np.array(LIGHT) / 255, gm, 0, 0, op=.09)

# retícula sobre o fundo
dots = (np.sin(xx * np.pi / 6.5) * np.sin(yy * np.pi / 6.5)) > .3
img = np.where(dots[..., None], img * .84, img)

# luz quente de palco atrás + vinheta
glow = radial(W, H, W * .52, 900, 980, 900, 1.7)[..., None] * np.array([1, .62, .2])
img = screen_full(img, glow, .6)
img *= np.clip(1.2 - np.sqrt(((xx / W - .5) * 1.15) ** 2 + (yy / H - .45) ** 2) * 1.1, 0, 1)[..., None]

# ================= 2. CHEVRONS DA MARCA =================
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
dr = ImageDraw.Draw(lay)
cx, cy, ch, cw, ct = 1150, 640, 1480, 900, 330
dr.polygon([(cx + x, cy + y) for x, y in chevron(cw, ch, ct)], fill=YEL + (255,))
chev = np.asarray(lay).astype(np.float32) / 255
# volume: degradê e retícula dentro da seta
shade = np.clip(.55 + .6 * (1 - yy / H) - .25 * radial(W, H, cx + 300, cy + ch / 2, 900, 900, 1), .45, 1.1)
chev[..., :3] *= shade[..., None]
chev[..., :3] = np.where(dots[..., None], chev[..., :3] * .9, chev[..., :3])
img = blend(img, chev[..., :3], chev[..., 3], op=.92)
# seta vazada deslocada (contorno) + duas setas pequenas
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
dr = ImageDraw.Draw(lay)
pts = [(cx - 420 + x, cy + 80 + y) for x, y in chevron(cw * .9, ch * .9, ct * .9)]
dr.line(pts + [pts[0]], fill=CREAM + (230,), width=9, joint='curve')
for k in range(3):
    pp = [(1830 + k * 70 + x, 1735 + y) for x, y in chevron(70, 120, 26)]
    dr.polygon(pp, fill=YEL + (255,) if k == 2 else CREAM + (120 + k * 50,))
img = rgba(img, lay, op=.8)

# ================= 3. ILUSTRAÇÃO: RAIOS SAINDO DA BÍBLIA =================
PW = 1580
pes = Image.open('assets/preletor-14nov.png').convert('RGBA')
p = pes.resize((PW, round(pes.height * PW / pes.width)), Image.LANCZOS)
PX, PY = (W - PW) // 2 + 10, 560
BX, BY = PX + int(PW * .45), PY + int(p.height * .9)          # centro da Bíblia
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
dr = ImageDraw.Draw(lay)
for i in range(46):
    ang = math.radians(-180 + i * (180 / 45) + rng.uniform(-1.2, 1.2))
    r0 = rng.uniform(380, 520)
    r1 = r0 + rng.uniform(380, 1250) * (1.15 if i % 3 == 0 else .75)
    x0, y0 = BX + r0 * math.cos(ang), BY + r0 * math.sin(ang)
    x1, y1 = BX + r1 * math.cos(ang), BY + r1 * math.sin(ang)
    wdt = 6 if i % 3 == 0 else 3
    col = YEL if i % 5 == 0 else CREAM
    dr.line([(x0, y0), (x1, y1)], fill=col + (230,), width=wdt)
    if i % 4 == 0:   # pontinhos na ponta dos raios
        dr.ellipse([x1 - 9, y1 - 9, x1 + 9, y1 + 9], fill=col + (255,))
# arcos concêntricos finos (halo)
for rr, al in ((560, 110), (720, 70), (900, 45)):
    dr.arc([BX - rr, BY - rr, BX + rr, BY + rr], 180, 360, fill=CREAM + (al,), width=4)
rays = np.asarray(lay).astype(np.float32) / 255
rays[..., 3] *= np.clip(1 - np.hypot(xx - BX, yy - BY) / 1700, 0, 1)   # some com a distância
img = blend(img, rays[..., :3], rays[..., 3], op=.75)

# ================= 4. FANTASMA + PRELETOR =================
g = pes.resize((1300, round(pes.height * 1300 / pes.width)), Image.LANCZOS)
ga = np.asarray(ImageOps.mirror(g)).astype(np.float32) / 255
gmask = ga[..., 3] * np.clip(1 - np.arange(ga.shape[0])[:, None] / (ga.shape[0] * .7), 0, 1)
img = blend(img, duotone(ga[..., :3], contrast=1.1), gmask, -520, 300, op=.13)

pa = np.asarray(p).astype(np.float32) / 255
rgb, al = pa[..., :3], pa[..., 3]
Lp = rgb.mean(-1, keepdims=True)
rgb = np.clip(rgb * .9 + Lp * np.array([1.04, .93, .78]) * .1, 0, 1)
rgb = np.clip((rgb - .5) * 1.06 + .5, 0, 1) * .95
# luz da Bíblia batendo de baixo no rosto/peito (conceito: a Palavra ilumina)
ph, pw = al.shape
up = radial(pw, ph, pw * .45, ph * .95, pw * .55, ph * .75, 1.6)[..., None]
rgb = np.clip(rgb + up * np.array([.22, .14, .03]), 0, 1)
# contorno quente vindo de cima-direita
A = Image.fromarray((al * 255).astype(np.uint8))
inner = np.asarray(A.filter(ImageFilter.MinFilter(11)).filter(ImageFilter.GaussianBlur(8))).astype(np.float32) / 255
edge = np.clip(al - inner, 0, 1)[..., None] * np.clip(np.linspace(-.2, 1.2, pw), 0, 1)[None, :, None] \
    * np.clip(1 - np.linspace(0, 1, ph) * 1.4, 0, 1)[:, None, None]
rgb = np.clip(rgb + edge * np.array([1, .7, .3]) * .55, 0, 1)
p = Image.fromarray((np.dstack([rgb, al]) * 255).astype(np.uint8), 'RGBA')
sh = np.asarray(p.split()[3].filter(ImageFilter.GaussianBlur(45))).astype(np.float32) / 255
img = blend(img, np.zeros((*sh.shape, 3)), sh, PX + 35, PY + 55, op=.85)
img = rgba(img, p, PX, PY)
# brilho que sai da Bíblia por cima de tudo
bg_ = radial(W, H, BX, BY - 40, 620, 260, 1.8)[..., None] * np.array([1, .78, .4])
img = screen_full(img, bg_, .55)

# ================= 5. TÍTULO =================
TY = 1395
lay = Image.new('L', (W, H), 0)
dr = ImageDraw.Draw(lay)
ft = font('Anton-Regular.ttf', 440)
t2 = 'EXPANSÃO'
tx = (W - dr.textlength(t2, font=ft)) / 2
dr.text((tx, TY), t2, font=ft, fill=255)
cream_t = textured(lay, CREAM, PK + 'Texturas/Resource Boy - Grunge Textures/007.jpg', .3)
# o "X" em amarelo (como no logo)
xl = Image.new('L', (W, H), 0)
ImageDraw.Draw(xl).text((tx + dr.textlength('E', font=ft), TY), 'X', font=ft, fill=255)
yel_t = textured(xl, YEL, PK + 'Texturas/Resource Boy - Grunge Textures/007.jpg', .25)
sm = np.asarray(lay.filter(ImageFilter.GaussianBlur(30))).astype(np.float32) / 255
img = blend(img, np.zeros((H, W, 3)), sm, 0, 18, op=.8)
img = rgba(img, cream_t)
img = rgba(img, yel_t)
# Bíblia por cima do título (profundidade: tronco < título < Bíblia)
cut = int(p.height * .80)
bib = p.crop((0, cut, p.width, p.height))
ba = np.asarray(bib).astype(np.float32) / 255
ba[..., 3] *= np.clip((np.arange(ba.shape[0])[:, None] - 10) / 60, 0, 1)
bib = Image.fromarray((ba * 255).astype(np.uint8), 'RGBA')
bsh = np.asarray(bib.split()[3].filter(ImageFilter.GaussianBlur(25))).astype(np.float32) / 255
img = blend(img, np.zeros((*bsh.shape, 3)), bsh, PX + 10, PY + cut - 20, op=.7)
img = rgba(img, bib, PX, PY + cut)
img = screen_full(img, bg_, .35)
# "Culto" manuscrito por cima, inclinado
lay = Image.new('RGBA', (W, 700), (0, 0, 0, 0))
dr = ImageDraw.Draw(lay)
dr.text((60, 40), 'Culto', font=font('Bride.ttf', 360), fill=YEL + (255,))
lay = lay.rotate(8, resample=Image.BICUBIC, center=(400, 350))
ls = Image.new('RGBA', lay.size, (0, 0, 0, 0))
ls.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(16)))
img = rgba(img, ls, 120, TY - 360, op=.85)
img = rgba(img, lay, 110, TY - 380)

# ================= 6. ATMOSFERA (névoa e poeira) =================
fog = duotone(f32(cover(PK + 'Fumaça, névoa e poeira/Resource Boy - Fog Textures/104.jpg', W, 800, oy=.8)),
              (0, 0, 0), (235, 200, 150), 1.0)
img = blend(img, fog, np.ones(fog.shape[:2]) * np.clip(np.linspace(0, 1, 800), 0, 1)[:, None], 0, 1760, 'screen', .55)
dust = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/016.jpg', W, H)) * np.array([1, .9, .7])
img = screen_full(img, dust, .22)

# ================= 7. INFORMAÇÕES =================
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
dr = ImageDraw.Draw(lay)
logo = Image.open('assets/logo-expansao-oficial-branco.png').convert('RGBA')
logo = logo.resize((440, round(440 * logo.height / logo.width)), Image.LANCZOS)
ipda = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ipda = ipda.resize((112, round(112 * ipda.height / ipda.width)), Image.LANCZOS)
gx = (W - (440 + 56 + 112)) // 2
lay.alpha_composite(logo, (gx, 140))
dr.line([(gx + 440 + 28, 125), (gx + 440 + 28, 245)], fill=CREAM + (130,), width=3)
lay.alpha_composite(ipda, (gx + 440 + 56, 130))

# preletor ao lado da cabeça
fl = font('Montserrat[wght].ttf', 42, 'Bold')
fn = font('Montserrat[wght].ttf', 118, 'ExtraBold')
dr.rectangle([150, 745, 230, 751], fill=YEL + (255,))
dr.text((250, 720), "PRELETOR", font=fl, fill=YEL + (255,))
dr.text((146, 775), "Vitor", font=fn, fill=CREAM + (255,))

# texto vertical lateral (como em Obreiros)
vt = Image.new('RGBA', (1500, 60), (0, 0, 0, 0))
vd = ImageDraw.Draw(vt)
fv = font('Montserrat[wght].ttf', 34, 'SemiBold')
s = '  •  '.join(['CULTO EXPANSÃO', 'NOVA CONTAGEM', 'SÁBADO 14.11'])
s = ' '.join(s)
vd.text(((1500 - vd.textlength(s, font=fv)) / 2, 8), s, font=fv, fill=CREAM + (170,))
lay.alpha_composite(vt.rotate(-90, expand=True), (W - 105, 520))

# selo circular com seta (como o "2K26 >" do Flow)
sx, sy, sr = W - 300, 470, 80
dr.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], outline=CREAM + (220,), width=5)
dr.polygon([(sx - 24 + x, sy - 40 + y) for x, y in chevron(56, 80, 22)], fill=YEL + (255,))

# data: "14 DE NOVEMBRO  18H  SÁBADO"
fsm = font('Montserrat[wght].ttf', 50, 'ExtraBold')
fbig = font('Anton-Regular.ttf', 250)
DY = 2110
bw = dr.textlength('18H', font=fbig)
dr.text(((W - bw) / 2, DY), '18H', font=fbig, fill=CREAM + (255,))
dr.text(((W - bw) / 2 - 55 - dr.textlength('14 DE NOVEMBRO', font=fsm), DY + 140), '14 DE NOVEMBRO', font=fsm, fill=CREAM + (255,))
dr.text(((W + bw) / 2 + 55, DY + 140), 'SÁBADO', font=fsm, fill=YEL + (255,))
img = rgba(img, lay)

# ================= 8. RODAPÉ =================
FH = 250
img[H - FH:] = np.array([243, 232, 205]) / 255
img[H - FH:H - FH + 10] = np.array(YEL) / 255
lay = Image.new('RGBA', (W, FH), (0, 0, 0, 0))
dr = ImageDraw.Draw(lay)
f1 = font('Montserrat[wght].ttf', 46, 'ExtraBold')
f2 = font('Montserrat[wght].ttf', 38, 'SemiBold')
ink = (28, 24, 18, 255)
dr.text((120, 62), 'R. VL-6, 1000 · NOVA CONTAGEM', font=f1, fill=ink)
dr.text((120, 128), 'CONTAGEM - MG', font=f2, fill=ink)
r1, r2 = 'SETORIAL NOVA CONTAGEM', 'PASTOR RESP.: PB. JOSÉ MARCOS'
dr.text((W - 120 - dr.textlength(r1, font=f1), 62), r1, font=f1, fill=ink)
dr.text((W - 120 - dr.textlength(r2, font=f2), 128), r2, font=f2, fill=ink)
img = rgba(img, lay, 0, H - FH)

# ================= 9. ACABAMENTO =================
noise = rng.normal(0, .04, (H - FH, W, 1)).astype(np.float32)
img[:H - FH] = np.clip(img[:H - FH] + noise, 0, 1)
L = img.mean(-1, keepdims=True)
img = np.clip(img + (1 - L) * np.array([-.006, 0, .012]) + L * np.array([.015, .006, -.012]), 0, 1)
Image.fromarray((img * 255).astype(np.uint8)).save(sys.argv[1] if len(sys.argv) > 1 else 'vitor-v3.png')
