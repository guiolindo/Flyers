# Gera as camadas do banner de projetor "Culto da Melhor Idade" (sáb 19/12/2026, 9h) — mesma estrutura do Mulheres de Fé.
# Identidade do flyer do evento: dourado/creme com bokeh. No projetor: fundo preto, só cores claras.
# Nada de letra encostando em letra (lição da Santa Ceia, DIRETRIZES §9).
# As fontes ficam aqui; o PC só recebe PNGs prontos + layout.json e anima.
# uso: python3 preparar_camadas.py pasta_saida
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
FONT = os.path.expanduser('~/.local/share/fonts/')
W, H = 1920, 1080
CREAM = (250, 242, 226)
GOLD_A, GOLD_B = np.array([255, 226, 160]), np.array([214, 160, 72])   # degradê dourado claro (bom no projetor)
BLUE = (240, 222, 190)                                                # creme quente (no lugar do azul do Mulheres de Fé)


def font(name, size, var=None):
    f = ImageFont.truetype(FONT + name, size)
    if var:
        f.set_variation_by_name(var)
    return f


def gold(mask):
    """pinta uma máscara L com degradê dourado vertical."""
    m = np.asarray(mask).astype(np.float32) / 255
    h = m.shape[0]
    t = np.linspace(0, 1, h)[:, None, None]
    rgb = GOLD_A * (1 - t) + GOLD_B * t
    return Image.fromarray(np.dstack([np.broadcast_to(rgb, (*m.shape, 3)), m * 255]).astype(np.uint8), 'RGBA')


def text_layer(txt, f, fill, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    ws = [d.textlength(c, font=f) for c in txt]
    w = int(sum(ws) + track * (len(txt) - 1)) + 40
    bb = d.textbbox((0, 0), txt, font=f)
    h = bb[3] + 40
    m = Image.new('L', (w, h), 0)
    dm = ImageDraw.Draw(m)
    x = 20
    for c, cw in zip(txt, ws):
        dm.text((x, 10), c, font=f, fill=255)
        x += cw + track
    m = m.crop(m.getbbox())
    if fill == 'gold':
        return gold(m)
    im = Image.new('RGBA', m.size, fill + (0,))
    im.putalpha(m)
    return im


layout = {'W': W, 'H': H, 'camadas': {}, 'letras': []}


def save(name, im, x, y):
    im.save(os.path.join(OUT, name + '.png'))
    layout['camadas'][name] = {'x': int(x), 'y': int(y), 'w': im.width, 'h': im.height}


# linha superior: coroa simples + MULHERES DE FÉ · NOVA CONTAGEM 2026
top = text_layer('SÁBADO  ·  19 DE DEZEMBRO', font('Cinzel[wght].ttf', 34, 'Bold'), 'gold', track=7)
save('topo', top, (W - top.width) // 2, 150)
crown = Image.new('L', (120, 70), 0)
dc = ImageDraw.Draw(crown)
dc.line([(10, 60), (110, 60)], fill=255, width=5)
dc.line([(14, 52), (6, 14), (36, 38), (60, 6), (84, 38), (114, 14), (106, 52), (14, 52)], fill=255, width=5, joint='curve')
for cx, cy in ((6, 14), (60, 6), (114, 14)):
    dc.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=255)
crown = Image.new('RGBA', (2, 2), (0, 0, 0, 0))                     # sem ícone: não há motivo para um aqui
save('coroa', crown, 0, 0)

# "Valores" em manuscrito creme
val = text_layer('Culto da', font('Renatta Signature.ttf', 230), CREAM)
VY = 235
save('valores', val, (W - val.width) // 2, VY)
VAL_FIM = VY + val.height

# INEGOCIÁVEIS: letra por letra (para animar), Cinzel Bold dourado com espaçamento
fi = font('Cinzel[wght].ttf', 150, 'Bold')
word = 'MELHOR IDADE'
track = 14
d = ImageDraw.Draw(Image.new('L', (1, 1)))
ws = [d.textlength(c, font=fi) for c in word]
total = sum(ws) + track * (len(word) - 1)
x = (W - total) / 2
IY = 525                                                             # bloco com "Culto da", sem encostar
asc = d.textbbox((0, 0), 'I', font=fi)[1]
for i, (c, cw) in enumerate(zip(word, ws)):
    m = Image.new('L', (int(cw) + 60, 260), 0)
    ImageDraw.Draw(m).text((30, 40), c, font=fi, fill=255)
    g = gold(m)
    name = f'letra_{i:02d}'
    g.save(os.path.join(OUT, name + '.png'))
    layout['letras'].append({'arquivo': name, 'x': int(x - 30), 'y': int(IY - 40 - asc), 'w': g.width, 'h': g.height})
    x += cw + track
TITLE_BOTTOM = IY + 125

# ornamento: duas linhas douradas finas com losango no centro
orn = Image.new('L', (1100, 40), 0)
do = ImageDraw.Draw(orn)
do.line([(0, 20), (500, 20)], fill=255, width=3)
do.line([(600, 20), (1100, 20)], fill=255, width=3)
do.polygon([(550, 4), (566, 20), (550, 36), (534, 20)], fill=255)
do.polygon([(515, 13), (522, 20), (515, 27), (508, 20)], fill=255)
do.polygon([(585, 13), (592, 20), (585, 27), (578, 20)], fill=255)
orn = gold(orn)
save('ornamento', orn, (W - orn.width) // 2, TITLE_BOTTOM + 40)

ref = text_layer('SETORIAL NOVA CONTAGEM', font('Montserrat[wght].ttf', 38, 'SemiBold'), BLUE, track=10)
save('versiculo', ref, (W - ref.width) // 2, TITLE_BOTTOM + 105)

# logo da igreja (IPDA) embaixo, centralizado
ip = Image.open('assets/logo-ipda-oficial.png').convert('RGBA')
ip = ip.resize((round(125 * ip.width / ip.height), 125), Image.LANCZOS)
save('logo_ipda', ip, (W - ip.width) // 2, 905)

# ---------- fundo e efeitos (pré-renderizados aqui; o PC só anima) ----------
PK = 'assets/packs/'


def cover(path, w, h, ox=.5, oy=.5):
    im = Image.open(path).convert('RGB')
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = int((im.width - w) * ox), int((im.height - h) * oy)
    return im.crop((x, y, x + w, y + h))


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# multidão em silhueta com luz de palco, escura e azul-marinho, só na parte de baixo
import glob
cr = np.asarray(cover(glob.glob(PK + 'Acervo pessoal/Pessoas em igrejas/Igreja-orando*')[0], W, 640, oy=.6)).astype(np.float32).mean(-1) / 255
cr = np.clip((cr - .45) * 1.6 + .45, 0, 1)[..., None]
cr = cr * np.array([1.0, .74, .45]) * .26                           # sépia dourado (identidade do flyer)
m = np.clip((np.arange(640)[:, None, None] - 160) / 380, 0, 1)
fundo = np.zeros((H, W, 3), np.float32)
fundo[H - 640:] = cr * m
Image.fromarray((fundo * 255).astype(np.uint8)).save(os.path.join(OUT, 'fundo.png'))

# fachos de luz de palco vindos de cima (máscara)
beams = np.zeros((H, W), np.float32)
for cx, ang, w in ((520, .42, 120), (960, 0, 150), (1400, -.42, 120)):
    d = np.abs((xx - cx) - (yy + 80) * ang)
    beams += np.clip(1 - d / (w + yy * .35), 0, 1) ** 2 * np.clip(1 - yy / 1000, 0, 1)
Image.fromarray((np.clip(beams, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(28)).save(os.path.join(OUT, 'feixes.png'))

# névoa: textura emendável (original + espelho) para rolar devagar no loop
fog = cover(PK + 'Fumaça, névoa e poeira/Resource Boy - Fog Textures/104.jpg', W, 460, oy=.8)
tile = Image.new('RGB', (W * 2, 460))
tile.paste(fog, (0, 0))
tile.paste(fog.transpose(Image.FLIP_LEFT_RIGHT), (W, 0))
tile.save(os.path.join(OUT, 'nevoa.jpg'), quality=90)

# flare dourado (anamórfico) para passar na linha do ornamento
fl = cover(PK + 'Overlays de luz — usar em TelaScreen/Resource-Boy-Lens-Flare-Overlays/08.jpg', W + 400, 360)
fl.crop((200, 0, 200 + W, 360)).save(os.path.join(OUT, 'flare.jpg'), quality=92)
layout['flare_y'] = int(TITLE_BOTTOM + 60)

json.dump(layout, open(os.path.join(OUT, 'layout.json'), 'w'), indent=1)
print('camadas prontas:', len(layout['camadas']), 'letras:', len(layout['letras']))
