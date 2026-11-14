# Flyer do Vitor v6 — do zero. Direção: docs/direcao-arte/2026-11-14-vitor-v6.md
# uso: python3 compor_vitor_v6.py saida.png
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 2160, 2700
FONT = '/root/.local/share/fonts/'
AC = 'assets/packs/Acervo pessoal/Pessoas em igrejas/'
PK = 'assets/packs/'
Y = (245, 183, 10)
WH = (246, 244, 238)
BK = (14, 14, 14)
FB = 2440                                   # topo do rodapé
rng = np.random.default_rng(14)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def font(name, size, var=None):
    f = ImageFont.truetype(FONT + name, size)
    if var:
        f.set_variation_by_name(var)
    return f


def f32(im):
    return np.asarray(im.convert('RGB')).astype(np.float32) / 255


def cover(path, w, h, ox=.5, oy=.5, flip=False):
    im = Image.open(path).convert('RGB')
    if flip:
        im = ImageOps.mirror(im)
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = int((im.width - w) * ox), int((im.height - h) * oy)
    return im.crop((x, y, x + w, y + h))


def radial(cx, cy, rx, ry, p=1.6):
    return np.clip(1 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1) ** p


def put(base, im, x=0, y=0, op=1.0):
    a = np.asarray(im).astype(np.float32) / 255
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]
    m = s[..., 3:4] * op
    base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - m) + s[..., :3] * m
    return base


def gray(rgb, contrast=1.4, lift=0.0, gain=1.0):
    L = (rgb * [.3, .59, .11]).sum(-1, keepdims=True)
    L = np.clip((L - .5) * contrast + .5, 0, 1) * gain + lift
    return np.repeat(np.clip(L, 0, 1), 3, -1)


# ================= 1. FUNDO P&B =================
img = np.ones((H, W, 3), np.float32) * np.array(BK) / 255
a = gray(f32(cover(AC + 'igreja-louvando-a-deus.jpg', W, 1400, oy=.45)), 1.5, gain=.55)
m = np.clip((np.arange(1400)[:, None] - 100) / 500, 0, 1) * np.ones((1, W))
img[1040:2440] = img[1040:2440] * (1 - m[..., None]) + a * m[..., None]
b = gray(f32(cover(AC + 'Pessoas-que-frequentam-regularmente-a-igreja-são-mais-confiáveis-Portal-Ajduks-Noticias-791x445-1-1000x600.jpg',
                   W, 1200, ox=.5, flip=True)), 1.5, gain=.42)
mb = np.clip(1 - np.arange(1200)[:, None] / 1100, 0, 1) * np.ones((1, W))
img[0:1200] = img[0:1200] * (1 - mb[..., None]) + b * mb[..., None]
# brilho branco atrás do Vitor
VX, VY = 1250, 760
img = 1 - (1 - img) * (1 - radial(VX, VY, 1100, 1000, 1.8)[..., None] * .55)

# ondas concêntricas (a expansão), finas, algumas em amarelo
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
for i, r in enumerate(range(380, 2000, 130)):
    col = Y if i in (2, 6) else WH
    al = int(150 * (1 - i / 13))
    d.ellipse([VX - r, VY - r, VX + r, VY + r], outline=col + (al,), width=5 if col == Y else 3)
img = put(img, lay)

# retícula leve + vinheta
dots = (np.sin(xx * np.pi / 6) * np.sin(yy * np.pi / 6)) > .4
img = np.where(dots[..., None], img * .9, img)
img *= np.clip(1.2 - np.sqrt(((xx / W - .55) * 1.1) ** 2 + (yy / H - .4) ** 2) * 1.15, .25, 1)[..., None]

# ================= 2. VITOR =================
pes = Image.open('assets/vitor-sem-biblia.png').convert('RGBA')
PW = 1480
p = pes.resize((PW, round(pes.height * PW / pes.width)), Image.LANCZOS)
pa = np.asarray(p).astype(np.float32) / 255
ph, pw = pa.shape[:2]
L = (pa[..., :3] * [.3, .59, .11]).sum(-1, keepdims=True)
pa[..., :3] = np.clip(pa[..., :3] * .82 + L * .18, 0, 1)                # leve dessaturação p/ casar com o P&B
pa[..., :3] = np.clip((pa[..., :3] - .5) * 1.08 + .5, 0, 1)
A = Image.fromarray((pa[..., 3] * 255).astype(np.uint8))
inner = np.asarray(A.filter(ImageFilter.MinFilter(11)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255
edge = np.clip(pa[..., 3] - inner, 0, 1)[..., None] * np.clip(1 - np.arange(ph)[:, None, None] / (ph * .6), 0, 1)
pa[..., :3] = np.clip(pa[..., :3] + edge * .35, 0, 1)                    # luz branca de recorte
pa[..., 3] *= np.clip((ph - 20 - np.arange(ph))[:, None] / 420, 0, 1) ** 1.4   # foto some antes do corte
p = Image.fromarray((pa * 255).astype(np.uint8), 'RGBA')
PX, PY = VX - pw // 2 + 60, 330
sh = Image.new('RGBA', p.size, (0, 0, 0, 0))
sh.putalpha(p.split()[3].filter(ImageFilter.GaussianBlur(45)).point(lambda v: int(v * .8)))
img = put(img, sh, PX + 30, PY + 40)
img = put(img, p, PX, PY)
# escurece a base para o título (e esconde o corte da foto)
img *= (1 - .85 * np.clip((yy - 1600) / 560, 0, 1) ** 1.3)[..., None]

# ================= 3. LETTERING "EXPANSÃO" =================
letters = 'EXPANSÃO'
base_y = 2330                        # linha de base
x0, x1 = 110, W - 110
h0, h1 = 210, 720                    # altura da primeira e da última letra
fw = 'LeagueSpartan[wght].ttf'
gap = 16
heights = [h0 + (h1 - h0) * (i / (len(letters) - 1)) ** 1.35 for i in range(len(letters))]


def glyph_w(ch, cap):
    if ch == 'X':
        return cap * .92
    f = font(fw, int(cap / .70), 'Black')
    return ImageDraw.Draw(Image.new('L', (1, 1))).textlength(ch, font=f)


widths = [glyph_w(c, hh) for c, hh in zip(letters, heights)]
scale = (x1 - x0 - gap * (len(letters) - 1)) / sum(widths)
heights = [hh * scale for hh in heights]
widths = [w * scale for w in widths]

mask_w = Image.new('L', (W, H), 0)     # letras brancas
mask_y = Image.new('L', (W, H), 0)     # X amarelo
dw, dy_ = ImageDraw.Draw(mask_w), ImageDraw.Draw(mask_y)
x = x0
for ch, hh, ww in zip(letters, heights, widths):
    if ch == 'X':
        # x-seta da marca: chevron grande ">" + duas peças do "<" (proporções do logo oficial)
        sx, sy = ww / 252, hh / 167
        ox, oy = x, base_y - hh
        P = lambda pts: [(ox + (px - 182) * sx, oy + (py - 71) * sy) for px, py in pts]
        dy_.polygon(P([(183, 71), (265, 71), (348, 153), (262, 238), (180, 238), (265, 153)]), fill=255)
        dw.polygon(P([(325, 96), (349, 71), (432, 71), (367, 136)]), fill=255)
        dw.polygon(P([(325, 212), (367, 170), (434, 238), (352, 238)]), fill=255)
    else:
        f = font(fw, int(hh / .70), 'Black')
        bb = dw.textbbox((0, 0), 'H', font=f)               # topo da caixa-alta
        dw.text((x - dw.textbbox((0, 0), ch, font=f)[0], base_y - bb[3]), ch, font=f, fill=255)
    x += ww + gap

# rastros vazados (o movimento da expansão), à esquerda de cada letra
all_m = Image.fromarray(np.maximum(np.asarray(mask_w), np.asarray(mask_y)))
edge_m = Image.fromarray(np.clip(np.asarray(all_m.filter(ImageFilter.MaxFilter(7))).astype(int)
                                 - np.asarray(all_m.filter(ImageFilter.MinFilter(3))), 0, 255).astype(np.uint8))
body = np.asarray(all_m.filter(ImageFilter.MaxFilter(15))).astype(np.float32) / 255
for k, op in ((1, .3), (2, .14)):
    e = np.asarray(edge_m).astype(np.float32) / 255
    e = np.roll(e, -k * 34, axis=1) * (1 - body)          # rastro só fora das letras
    img = img * (1 - e[..., None] * op) + np.array(WH) / 255 * e[..., None] * op

# sombra e textura
tex = f32(cover(PK + 'Texturas/Resource Boy - Grunge Textures/016.jpg', W, H)).mean(-1)
shadow = np.asarray(all_m.filter(ImageFilter.GaussianBlur(24))).astype(np.float32) / 255
img *= (1 - shadow[..., None] * .6)
mw = np.asarray(mask_w).astype(np.float32) / 255 * (1 - .22 * tex)
my = np.asarray(mask_y).astype(np.float32) / 255 * (1 - .18 * tex)
img = img * (1 - mw[..., None]) + np.array(WH) / 255 * mw[..., None]
img = img * (1 - my[..., None]) + np.array(Y) / 255 * my[..., None]
TITLE_TOP = base_y - heights[-1]

# "CULTO" pequeno com chevrons, alinhado à esquerda acima do E
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
fc = font('Montserrat[wght].ttf', 70, 'ExtraBold')
cy0 = int(base_y - heights[3] - 115)
for k in range(3):
    cx = x0 + k * 40
    d.polygon([(cx, cy0 + 8), (cx + 18, cy0 + 8), (cx + 42, cy0 + 40), (cx + 18, cy0 + 72), (cx, cy0 + 72), (cx + 24, cy0 + 40)],
              fill=Y + (255 - k * 70,))
t = 'C U L T O'
d.text((x0 + 150, cy0), t, font=fc, fill=WH + (255,))
img = put(img, lay)

# ================= 4. DATA (bloco inclinado) + PRELETOR =================
blk = Image.new('RGBA', (900, 420), (0, 0, 0, 0))
d = ImageDraw.Draw(blk)
fd = font('ArchivoBlack-Regular.ttf', 150)
d.rectangle([0, 0, 400, 420], fill=Y + (255,))
d.text((32, 10), '14', font=fd, fill=BK + (255,))
d.text((32, 200), 'NOV', font=font('ArchivoBlack-Regular.ttf', 118), fill=BK + (255,))
d.rectangle([400, 70, 860, 350], fill=WH + (255,))
d.text((432, 92), 'SÁBADO', font=font('ArchivoBlack-Regular.ttf', 82), fill=BK + (255,))
d.text((432, 202), 'às 18h', font=font('Montserrat[wght].ttf', 104, 'Black'), fill=BK + (255,))
blk = blk.rotate(6, expand=True, resample=Image.BICUBIC)
bs = Image.new('RGBA', blk.size, (0, 0, 0, 0))
bs.putalpha(blk.split()[3].filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .7)))
img = put(img, bs, 70 + 18, 360 + 26)
img = put(img, blk, 70, 360)

lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
d.text((110, 940), 'PRELETOR', font=font('Montserrat[wght].ttf', 48, 'Bold'), fill=Y + (255,))
d.text((104, 996), 'Vitor', font=font('LeagueSpartan[wght].ttf', 170, 'Bold'), fill=WH + (255,))
logo = Image.open('assets/logo-expansao-oficial-branco.png').convert('RGBA')
logo = logo.resize((430, round(430 * logo.height / logo.width)), Image.LANCZOS)
lay.alpha_composite(logo, (W - 110 - 430, 120))
fn = font('Montserrat[wght].ttf', 34, 'SemiBold')
d.text((W - 110 - d.textlength('N O V A   C O N T A G E M', font=fn), 230), 'N O V A   C O N T A G E M', font=fn, fill=WH + (200,))
img = put(img, lay)

# ================= 5. RODAPÉ (padrão do Guilherme, refinado) =================
img[FB:] = np.array([8, 8, 8]) / 255
img[FB:FB + 6] = np.array(Y) / 255
lay = Image.new('RGBA', (W, H - FB), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
ip = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ip = ip.resize((175, round(175 * ip.height / ip.width)), Image.LANCZOS)
fo = lambda s, w='Bold': font('Oswald[wght].ttf', s, w)
lines = [('SETORIAL NOVA CONTAGEM', fo(40, 'Bold'), Y), ('R. VL-6, 1000', fo(66, 'Bold'), WH),
         ('Nova Contagem, Contagem - MG', fo(38, 'Medium'), WH), ('PASTOR RESPONSÁVEL: PB. JOSÉ MARCOS', fo(30, 'Medium'), (175, 170, 160))]
tw = max(d.textlength(t, font=f) for t, f, _ in lines)
gx = (W - (175 + 50 + tw)) / 2
lay.alpha_composite(ip, (int(gx), 40))
yv = 28
for t, f, c in lines:
    d.text((gx + 225 + (tw - d.textlength(t, font=f)) / 2, yv), t, font=f, fill=tuple(c) + (255,))
    yv += f.size + 8
img = put(img, lay, 0, FB)

# ================= 6. ACABAMENTO =================
img[:FB] = np.clip(img[:FB] + rng.normal(0, .035, (FB, W, 1)), 0, 1)
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(sys.argv[1] if len(sys.argv) > 1 else 'vitor-v6.png')
print('título: topo', int(TITLE_TOP), 'base', base_y)
