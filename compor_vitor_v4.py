# Flyer do Vitor v4 — repaginação: claro, monocromático amarelo da marca, gráfico e "moldado"
# (linha do post "Lâmpada para os meus pés" de Juiz de Fora), em vez do fundo escuro das últimas.
# Elementos: logo da marca repetido gigante, arco com foto de culto em duotom, blocos geométricos,
# ilustração em traço de Bíblia aberta com raios, título em caixa + manuscrito, data empilhada,
# preletor em cor natural na frente, barra escura de rodapé.
# uso: python3 compor_vitor_v4.py saida.png
import math
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 2160, 2700
FONT = '/root/.local/share/fonts/'
AC = 'assets/packs/Acervo pessoal/Pessoas em igrejas/'
Y = (245, 183, 10)          # amarelo da marca
YL = (255, 212, 92)         # amarelo claro
YD = (214, 150, 0)          # amarelo escuro
INK = (34, 22, 8)           # marrom quase preto
CR = (255, 244, 214)        # creme


def font(name, size, var=None):
    f = ImageFont.truetype(FONT + name, size)
    if var:
        f.set_variation_by_name(var)
    return f


def cover(path, w, h, ox=.5, oy=.5):
    im = Image.open(path).convert('RGB')
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = int((im.width - w) * ox), int((im.height - h) * oy)
    return im.crop((x, y, x + w, y + h))


def tint(im, dark, light, contrast=1.15):
    a = np.asarray(im.convert('L')).astype(np.float32) / 255
    a = np.clip((a - .5) * contrast + .5, 0, 1)[..., None]
    rgb = np.array(dark) * (1 - a) + np.array(light) * a
    return Image.fromarray(rgb.astype(np.uint8))


def bez(p0, p1, p2, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


canvas = Image.new('RGBA', (W, H), Y + (255,))

# ---------- 1. fundo: degradê suave + logo da marca repetido gigante ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
g = np.clip(1 - np.hypot(xx - 300, yy - 300) / 2800, 0, 1)[..., None]
bg = np.array(Y) * (1 - g * .45) + np.array(YL) * g * .45
canvas = Image.fromarray(np.dstack([bg, np.full((H, W), 255)]).astype(np.uint8), 'RGBA')

logo_k = Image.open('assets/logo-expansao-oficial-preto.png').convert('RGBA')
for i, (lx, ly, lw, op) in enumerate(((-180, 40, 2500, 70), (-700, 560, 2500, 38))):
    lg = logo_k.resize((lw, round(lw * logo_k.height / logo_k.width)), Image.LANCZOS)
    a = lg.split()[3].point(lambda v: v * op // 255)
    solid = Image.new('RGBA', lg.size, YD + (0,))
    solid.putalpha(a)
    canvas.alpha_composite(solid, (lx, ly))

# ---------- 2. blocos geométricos ----------
d = ImageDraw.Draw(canvas)
d.rectangle([0, 2060, 90, 2440], fill=YL + (255,))

d.rectangle([1960, 380, 2160, 580], fill=YL + (255,))

# arco com foto de culto em duotom amarelo (atrás do preletor)
AX0, AY0, AX1, AY1, R = 940, 640, 2040, 2440, 550
arch = Image.new('L', (W, H), 0)
ImageDraw.Draw(arch).rounded_rectangle([AX0, AY0, AX1, AY1 + R], radius=R, fill=255)
photo = tint(cover(AC + 'louvor na igreja (1).jpg', AX1 - AX0, AY1 - AY0, ox=.5, oy=.2), YD, YL, 1.25)
ph = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ph.paste(photo.convert('RGBA'), (AX0, AY0))
ph.putalpha(Image.fromarray((np.asarray(arch).astype(np.float32) * .9).astype(np.uint8)))
canvas.alpha_composite(ph)
# contorno do arco deslocado
ImageDraw.Draw(canvas).rounded_rectangle([AX0 - 70, AY0 - 70, AX1 + 70, AY1 + R], radius=R + 70,
                                         outline=CR + (255,), width=12)

# ---------- 3. ilustração em traço: Bíblia aberta com raios (feita para esta arte) ----------
ill = Image.new('RGBA', (W, H), (0, 0, 0, 0))
di = ImageDraw.Draw(ill)
cx, base = 520, 1765
lw = 14
# páginas (duas curvas de cada lado) e capa
for side in (-1, 1):
    tip = (cx + side * 400, base - 40)
    di.line(bez((cx, base - 10), (cx + side * 200, base - 140), tip), fill=CR + (255,), width=lw)
    di.line(bez((cx, base + 40), (cx + side * 210, base - 60), (cx + side * 420, base + 20)), fill=CR + (255,), width=lw)
    di.line([tip, (cx + side * 420, base + 20)], fill=CR + (255,), width=lw)
di.line([(cx, base - 10), (cx, base + 40)], fill=CR + (255,), width=lw)
di.line(bez((cx - 470, base + 60), (cx, base + 130), (cx + 470, base + 60)), fill=INK + (255,), width=lw)
# linhas de texto nas páginas
for k in range(3):
    for side in (-1, 1):
        y0 = base - 70 + k * 34
        di.line(bez((cx + side * 70, y0 - 25 + k * 6), (cx + side * 170, y0 - 60 + k * 10), (cx + side * 300, y0 - 30 + k * 8), 20),
                fill=CR + (170,), width=6)
# raios saindo do meio
for i in range(9):
    ang = math.radians(-160 + i * 17.5)
    r0, r1 = 150, 225 if i % 2 else 265
    di.line([(cx + r0 * math.cos(ang), base - 120 + r0 * math.sin(ang)),
             (cx + r1 * math.cos(ang), base - 120 + r1 * math.sin(ang))], fill=CR + (255,), width=12)
canvas.alpha_composite(ill)

# ---------- 4. preletor em cor natural, na frente ----------
pes = Image.open('assets/preletor-14nov.png').convert('RGBA')
PW = 1520
p = pes.resize((PW, round(pes.height * PW / pes.width)), Image.LANCZOS)
PX, PY = 645, 2440 - p.height + 30
sh = Image.new('RGBA', p.size, INK + (0,))
sh.putalpha(p.split()[3].filter(ImageFilter.GaussianBlur(30)).point(lambda v: v * .45))
canvas.alpha_composite(sh, (PX - 30, PY + 25))
canvas.alpha_composite(p, (PX, PY))

# ---------- 5. título: caixa escura + manuscrito ----------
d = ImageDraw.Draw(canvas)
TX, TY = 120, 720
f_box = font('Anton-Regular.ttf', 150)
d.rectangle([TX, TY, TX + d.textlength('CULTO', font=f_box) + 60, TY + 200], fill=INK + (255,))
d.text((TX + 30, TY + 4), 'CULTO', font=f_box, fill=CR + (255,))
scr = Image.new('RGBA', (1300, 560), (0, 0, 0, 0))
ImageDraw.Draw(scr).text((20, 0), 'Expansão', font=font('Bride.ttf', 320), fill=INK + (255,))
scr = scr.rotate(6, resample=Image.BICUBIC, center=(650, 280))
canvas.alpha_composite(scr, (TX - 30, TY + 150))
d = ImageDraw.Draw(canvas)
d.line([(TX + 10, TY + 560), (TX + 760, TY + 560)], fill=INK + (255,), width=8)
d.text((TX + 10, TY + 590), 'NOVA CONTAGEM', font=font('Montserrat[wght].ttf', 52, 'ExtraBold'), fill=INK + (255,))

# ---------- 6. data empilhada + horário em caixa ----------
fd = font('Anton-Regular.ttf', 240)
DY = 1885
d.text((TX, DY), '14.', font=fd, fill=INK + (255,))
d.text((TX, DY + 215), 'NOV', font=fd, fill=INK + (255,))
fs = font('Montserrat[wght].ttf', 52, 'ExtraBold')
hx = TX + 440
d.text((hx, DY + 40), 'SÁBADO', font=fs, fill=INK + (255,))
d.text((hx, DY + 100), 'CULTO ÀS', font=fs, fill=INK + (255,))
d.rectangle([hx, DY + 175, hx + 290, DY + 290], fill=INK + (255,))
d.text((hx + 22, DY + 180), '18h00', font=font('Montserrat[wght].ttf', 82, 'Black'), fill=Y + (255,))

# preletor
fl = font('Montserrat[wght].ttf', 44, 'ExtraBold')
d.text((TX, 470), 'PRELETOR:', font=fl, fill=INK + (255,))
d.text((TX, 515), 'VITOR', font=font('Montserrat[wght].ttf', 92, 'Black'), fill=INK + (255,))

# ---------- 7. rodapé escuro ----------
FB = 2440
d.rectangle([0, FB, W, H], fill=INK + (255,))
logo_w = Image.open('assets/logo-expansao-oficial-branco.png').convert('RGBA')
logo_w = logo_w.resize((400, round(400 * logo_w.height / logo_w.width)), Image.LANCZOS)
canvas.alpha_composite(logo_w, (150, FB + 95))
ipda = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ipda = ipda.resize((150, round(150 * ipda.height / ipda.width)), Image.LANCZOS)
canvas.alpha_composite(ipda, (620, FB + 52))
d = ImageDraw.Draw(canvas)
f1 = font('Montserrat[wght].ttf', 44, 'ExtraBold')
f2 = font('Montserrat[wght].ttf', 36, 'SemiBold')
d.text((830, FB + 62), 'SETORIAL NOVA CONTAGEM', font=f1, fill=Y + (255,))
d.text((830, FB + 118), 'R. VL-6, 1000 · NOVA CONTAGEM, CONTAGEM - MG', font=f2, fill=CR + (255,))
d.text((830, FB + 168), 'PASTOR RESPONSÁVEL: PB. JOSÉ MARCOS', font=f2, fill=(200, 185, 150, 255))

# ---------- 8. acabamento: retícula leve, grão ----------
img = np.asarray(canvas.convert('RGB')).astype(np.float32) / 255
dots = ((np.sin(xx * np.pi / 7) * np.sin(yy * np.pi / 7)) > .55)[..., None]
top = (yy < FB)[..., None]
img = np.where(dots & top, img * .965, img)
img = np.clip(img + np.random.default_rng(5).normal(0, .018, (H, W, 1)), 0, 1)
Image.fromarray((img * 255).astype(np.uint8)).save(sys.argv[1] if len(sys.argv) > 1 else 'vitor-v4.png')
