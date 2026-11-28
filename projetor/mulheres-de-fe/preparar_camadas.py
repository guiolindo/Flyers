# Gera as camadas (PNG com transparência) do banner de projetor "Mulheres de Fé — Valores Inegociáveis".
# As fontes ficam aqui; o PC só recebe PNGs prontos + layout.json e anima.
# uso: python3 preparar_camadas.py pasta_saida
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
FONT = os.path.expanduser('~/.local/share/fonts/')
W, H = 1920, 1080
CREAM = (250, 242, 226)
GOLD_A, GOLD_B = np.array([255, 226, 160]), np.array([214, 160, 72])   # degradê dourado claro (bom no projetor)
BLUE = (168, 200, 255)                                                # azul claro da identidade do evento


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
top = text_layer('MULHERES DE FÉ  ·  NOVA CONTAGEM 2026', font('Cinzel[wght].ttf', 34, 'Bold'), 'gold', track=7)
save('topo', top, (W - top.width) // 2, 168)
crown = Image.new('L', (120, 70), 0)
dc = ImageDraw.Draw(crown)
dc.line([(10, 60), (110, 60)], fill=255, width=5)
dc.line([(14, 52), (6, 14), (36, 38), (60, 6), (84, 38), (114, 14), (106, 52), (14, 52)], fill=255, width=5, joint='curve')
for cx, cy in ((6, 14), (60, 6), (114, 14)):
    dc.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=255)
crown = gold(crown)
save('coroa', crown, (W - crown.width) // 2, 92)

# "Valores" em manuscrito creme
val = text_layer('Valores', font('Renatta Signature.ttf', 250), CREAM)
VY = 250
save('valores', val, (W - val.width) // 2 - 170, VY)

# INEGOCIÁVEIS: letra por letra (para animar), Cinzel Bold dourado com espaçamento
fi = font('Cinzel[wght].ttf', 150, 'Bold')
word = 'INEGOCIÁVEIS'
track = 14
d = ImageDraw.Draw(Image.new('L', (1, 1)))
ws = [d.textlength(c, font=fi) for c in word]
total = sum(ws) + track * (len(word) - 1)
x = (W - total) / 2
IY = 520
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

ref = text_layer('EFÉSIOS 4:29', font('Montserrat[wght].ttf', 40, 'SemiBold'), BLUE, track=10)
save('versiculo', ref, (W - ref.width) // 2, TITLE_BOTTOM + 105)

pre1 = text_layer('PRELETORA', font('Montserrat[wght].ttf', 28, 'SemiBold'), 'gold', track=9)
pre2 = text_layer('Raquel Elioenai', font('CormorantGaramond[wght].ttf', 64, 'SemiBold'), CREAM)
save('preletora_rotulo', pre1, (W - pre1.width) // 2, 868)
save('preletora_nome', pre2, (W - pre2.width) // 2, 908)

json.dump(layout, open(os.path.join(OUT, 'layout.json'), 'w'), indent=1)
print('camadas prontas:', len(layout['camadas']), 'letras:', len(layout['letras']))
