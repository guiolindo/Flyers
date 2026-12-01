"""Flyer de SAÍDA do Expansão Camp — "CARAVANA" (palavra que o pessoal usa) + passagem de embarque.
Céu de fim de tarde (saída às 16h), serra ao fundo (o sítio fica na serra), ônibus em SILHUETA com farol aceso
(foto livre do Wikimedia Commons; em silhueta a pintura e o nome da empresa somem: não dá a entender qual empresa leva).
Passagem: origem (R. VL-6, 1000 · Nova Contagem) → destino (Sítio Retiro das Pedras · Ravena, Sabará/MG); EMBARQUE 16H dominante.
uso: python3 camp/saida/compor_saida.py   → camp/saida/ENTREGA/*.png
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(D))
F = os.path.expanduser('~/.local/share/fonts/')
OUT = os.path.join(D, 'ENTREGA')
os.makedirs(OUT, exist_ok=True)
NAVY, NAVY2, LAR, FER, CRE, PRE = (29, 42, 56), (21, 32, 43), (226, 99, 42), (200, 80, 30), (246, 236, 220), (11, 13, 16)
DATA = 'SEXTA · 04/12'       # 1º dia do Camp (confirmar com o Guilherme); formato que o pessoal usa: dd/mm
HORA = '17H'
ORIG_1, ORIG_2 = 'SEDE SETORIAL DE NOVA CONTAGEM', 'R. VL-6, 1000 · Nova Contagem, Contagem - MG'   # nome que o pessoal conhece + endereço
DEST_1, DEST_2 = 'RETIRO DAS PEDRAS', 'Sítio Retiro das Pedras · Ravena, Sabará/MG'


def fnt(n, s, v=None):
    f = ImageFont.truetype(F + n, int(s))
    if v:
        f.set_variation_by_name(v)
    return f


# regiões com marca/identificação da empresa na foto original (960×720): apagadas antes do tratamento
APAGAR = [(735, 330, 848, 370), (212, 438, 300, 464), (622, 316, 676, 380), (532, 352, 578, 384), (225, 538, 276, 566),
          (420, 255, 520, 285), (470, 430, 520, 520), (180, 170, 260, 210)]
FAROIS = [(372, 487), (186, 452)]          # na foto original


def onibus(largura):
    """ônibus em contraluz de fim de tarde: detalhe preservado (vidros, frisos, rodas), tom azul-marinho, luz de recorte
    laranja no contorno de cima/trás, faróis acesos. Marcas da empresa apagadas (borrão local) antes do tom."""
    im = Image.open(os.path.join(D, 'onibus_recorte.png')).convert('RGBA')
    rgb = im.convert('RGB')
    for bx in APAGAR:
        reg = rgb.crop(bx).filter(ImageFilter.GaussianBlur(14)).filter(ImageFilter.MedianFilter(9))
        rgb.paste(reg, bx[:2])
    a = np.asarray(rgb).astype(np.float32) / 255
    al = np.asarray(im).astype(np.float32)[..., 3] / 255
    H0, W0 = al.shape
    al[int(H0 * .42):int(H0 * .58), :int(W0 * .1)] = 0          # placa pendurada no retrovisor
    L = (a * [.3, .59, .11]).sum(-1)[..., None]
    L = np.clip((L - .08) / .8, 0, 1)
    # duotone da marca (como o ônibus monocromático do Conex): sombra azul-marinho → luz laranja/creme
    Lc = L ** 1.25
    body = np.where(Lc < .55, np.array([13, 19, 28]) / 255 + (np.array([150, 62, 34]) / 255 - np.array([13, 19, 28]) / 255) * (Lc / .55),
                    np.array([150, 62, 34]) / 255 + (np.array([246, 200, 160]) / 255 - np.array([150, 62, 34]) / 255) * ((Lc - .55) / .45))
    A = Image.fromarray((al * 255).astype(np.uint8))
    sh = np.asarray(A.transform(A.size, Image.AFFINE, (1, 0, -5, 0, 1, 6))).astype(np.float32) / 255
    rim = np.clip(al - sh, 0, 1) * (np.linspace(1, 0, H0)[:, None] ** .8 > .35)           # só contorno de cima
    rim = np.asarray(Image.fromarray((rim * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[..., None] / 255
    body = body + rim * np.array([1.0, .62, .32]) * .9
    # luz quente vindo de trás (direita) pela lateral
    xr = np.linspace(1, 0, W0)[None, :, None]                                                   # sol à esquerda, atrás da frente
    body = body + (xr ** 2.5) * np.array([.18, .08, .02]) * (.3 + L)
    yr = np.linspace(0, 1, H0)[:, None, None]
    body = body * (1 - .35 * yr ** 2)                                                           # embaixo mais escuro
    out = np.dstack([np.clip(body, 0, 1), al])
    img = Image.fromarray((out * 255).astype(np.uint8), 'RGBA')
    bb = img.getbbox()
    img = img.crop(bb)
    s = largura / img.width
    img = img.resize((largura, int(img.height * s)), Image.LANCZOS)
    far = [((x - bb[0]) * s / largura, (y - bb[1]) * s / img.height) for x, y in FAROIS]
    return img, far


def ceu(W, H, hz, sol):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip(yy / hz, 0, 1)[..., None]
    c0, c1, c2 = np.array([18, 27, 40]), np.array([150, 62, 40]), np.array([246, 160, 82])
    g = np.where(t < .6, c0 + (c1 - c0) * (t / .6), c1 + (c2 - c1) * ((t - .6) / .4))
    r = np.sqrt((xx - sol[0]) ** 2 + ((yy - sol[1]) * 1.2) ** 2)[..., None]
    g = g + np.exp(-r / 60) * np.array([255, 220, 170]) * .9 + np.exp(-r / 260) * np.array([255, 150, 70]) * .35
    # serras (camadas, mais claras ao longe)
    rng = np.random.default_rng(4)
    for k, (base, amp, cor, fr) in enumerate(((hz - 70, 60, (96, 52, 52), .006), (hz - 30, 50, (58, 38, 44), .009), (hz, 30, (30, 26, 34), .013))):
        ph = rng.uniform(0, 6)
        x = np.arange(W)
        crest = base - amp * (.55 * np.sin(x * fr + ph) + .3 * np.sin(x * fr * 2.3 + ph * 2) + .15 * np.sin(x * fr * 5.1))
        m = (yy >= crest[None, :]).astype(np.float32)[..., None]
        g = g * (1 - m) + np.array(cor) * m
    # estrada (chão) abaixo do horizonte
    chao = (yy >= hz).astype(np.float32)[..., None]
    gr = np.array([22, 20, 26]) + np.clip(1 - (yy - hz) / (H - hz + 1), 0, 1)[..., None] * np.array([40, 26, 22])
    g = g * (1 - chao) + gr * chao
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))


def grao(im, k=7):
    a = np.asarray(im).astype(np.float32)
    a += np.random.default_rng(1).normal(0, k, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def cena(W, Hc, bus_w, bus_x, bus_base, sol):
    """céu + serra + estrada + ônibus com faróis e sombra."""
    hz = bus_base - 26
    c = ceu(W, Hc, hz, sol).convert('RGBA')
    d = ImageDraw.Draw(c)
    # linha da estrada (faixa) em perspectiva leve
    for i in range(0, W, 70):
        d.line([(i, hz + 46), (i + 34, hz + 46)], fill=(200, 150, 100, 120), width=3)
    b, far = onibus(bus_w)
    sombra = Image.new('L', c.size, 0)
    ImageDraw.Draw(sombra).ellipse((bus_x + 10, bus_base - 18, bus_x + bus_w + 60, bus_base + 16), fill=235)
    sombra = sombra.filter(ImageFilter.GaussianBlur(8))
    c.paste(Image.new('RGBA', c.size, (5, 5, 8, 255)), (0, 0), sombra)
    c.alpha_composite(b, (bus_x, bus_base - b.height))
    # faróis + facho na estrada
    gl = Image.new('RGBA', c.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    for fx, fy in far:
        x, y = bus_x + fx * b.width, bus_base - b.height + fy * b.height
        for r_, al in ((46, 35), (18, 110), (7, 255)):
            gd.ellipse((x - r_ * 1.3, y - r_ * .45, x + r_ * 1.3, y + r_ * .45), fill=(255, 238, 205, al))
    gl = gl.filter(ImageFilter.GaussianBlur(4))
    c.alpha_composite(gl)
    return c.convert('RGB')


def passagem(w, h, compacta=False):
    """o bilhete: corpo (origem → destino) + canhoto picotado (EMBARQUE 16H, DATA)."""
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=30, fill=(*CRE, 255))
    corpo_h = int(h * (.56 if not compacta else .5))
    # recortes do picote
    for x in (0, w):
        d.ellipse((x - 26, corpo_h - 26, x + 26, corpo_h + 26), fill=(0, 0, 0, 0))
    for x in range(44, w - 40, 26):
        d.line([(x, corpo_h), (x + 12, corpo_h)], fill=(*NAVY, 140), width=3)
    p = 56
    d.text((p, 46), 'PASSAGEM  ·  EXPANSÃO CAMP 2026', font=fnt('Inter.ttf', 26, 'Bold'), fill=FER)
    # rota vertical: origem ● ┊ ● destino
    y1, y2 = 150, corpo_h - 150
    lx = p + 14
    for yy in range(y1 + 26, y2 - 20, 18):
        d.ellipse((lx - 3, yy - 3, lx + 3, yy + 3), fill=(*NAVY, 160))
    d.ellipse((lx - 13, y1 - 13, lx + 13, y1 + 13), outline=NAVY, width=5)
    d.ellipse((lx - 13, y2 - 13, lx + 13, y2 + 13), fill=LAR)
    tx = p + 60
    d.text((tx, y1 - 52), 'SAÍDA', font=fnt('Inter.ttf', 24, 'SemiBold'), fill=(*NAVY, 170))
    d.text((tx, y1 - 22), ORIG_1, font=fnt('Anton-Regular.ttf', 52), fill=NAVY)
    d.text((tx, y1 + 50), ORIG_2, font=fnt('Inter.ttf', 27, 'Medium'), fill=NAVY)
    d.text((tx, y2 - 52), 'DESTINO', font=fnt('Inter.ttf', 24, 'SemiBold'), fill=(*NAVY, 170))
    d.text((tx, y2 - 22), DEST_1, font=fnt('Anton-Regular.ttf', 52), fill=NAVY)
    d.text((tx, y2 + 50), DEST_2, font=fnt('Inter.ttf', 27, 'Medium'), fill=NAVY)
    # canhoto: EMBARQUE 16H (o dado principal) e DATA
    cy = corpo_h + 50
    d.text((p, cy), 'HORÁRIO', font=fnt('Inter.ttf', 26, 'Bold'), fill=(*NAVY, 170))
    fh = fnt('Anton-Regular.ttf', int((h - corpo_h) * .62))
    d.text((p - 6, cy + 30), HORA, font=fh, fill=LAR)
    bx = int(w * .60)
    d.line([(bx - 30, cy + 10), (bx - 30, h - 50)], fill=(*NAVY, 60), width=2)
    d.text((bx, cy), 'DATA', font=fnt('Inter.ttf', 26, 'Bold'), fill=(*NAVY, 170))
    d.text((bx, cy + 36), DATA.split(' · ')[0], font=fnt('Anton-Regular.ttf', 64), fill=NAVY)
    d.text((bx, cy + 116), DATA.split(' · ')[1], font=fnt('Anton-Regular.ttf', 108), fill=NAVY)
    return t


def txt_sombra(im, xy, txt, font, cor, r=10, op=200):
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).text(xy, txt, font=font, fill=op)
    im.paste(Image.new('RGBA', im.size, (15, 10, 12, 255)), (0, 0), m.filter(ImageFilter.GaussianBlur(r)))
    ImageDraw.Draw(im).text(xy, txt, font=font, fill=cor)


def logo(w):
    lg = Image.open(os.path.join(R, 'assets/camp/02_logos/expansao_camp_nova_contagem_laranja.png')).convert('RGBA')
    lg = lg.crop(lg.getbbox())
    return lg.resize((w, round(lg.height * w / lg.width)), Image.LANCZOS)


def sombra_bloco(base, bloco, xy, r=30, op=150):
    a = bloco.split()[3]
    sh = Image.new('L', base.size, 0)
    sh.paste(a, (xy[0], xy[1] + 18))
    sh = sh.filter(ImageFilter.GaussianBlur(r)).point(lambda v: v * op // 255)
    base.paste(Image.new('RGBA', base.size, (0, 0, 0, 255)), (0, 0), sh)
    base.alpha_composite(bloco, xy)


def story():
    W, H = 1080, 1920
    im = Image.new('RGBA', (W, H), (*PRE, 255))
    sc = cena(W, 900, 700, 330, 862, (300, 700)).convert('RGBA')
    im.alpha_composite(sc, (0, 0))
    # transição suave da cena para o fundo escuro
    g = Image.new('L', (W, H), 0)
    gd = ImageDraw.Draw(g)
    for y in range(760, 960):
        gd.line([(0, y), (W, y)], fill=int(255 * ((y - 760) / 200) ** 1.4))
    gd.rectangle((0, 960, W, H), fill=255)
    im.paste(Image.new('RGBA', (W, H), (*PRE, 255)), (0, 0), g)
    d = ImageDraw.Draw(im)
    lg = logo(250)
    im.alpha_composite(lg, (64, 70))
    d.text((58, 200), 'CARAVANA', font=fnt('Anton-Regular.ttf', 200), fill=CRE)
    txt_sombra(im, (66, 445), 'rumo ao Expansão Camp', fnt('InstrumentSerif-Italic.ttf', 76), (255, 214, 178))
    t = passagem(W - 120, 900)
    sombra_bloco(im, t, (60, 940))
    return grao(im.convert('RGB'))


def quadrado():
    W, H = 1080, 1080
    im = Image.new('RGBA', (W, H), (*PRE, 255))
    sc = cena(W, 520, 520, 520, 488, (330, 400)).convert('RGBA')
    im.alpha_composite(sc, (0, 0))
    g = Image.new('L', (W, H), 0)
    gd = ImageDraw.Draw(g)
    for y in range(430, 560):
        gd.line([(0, y), (W, y)], fill=int(255 * ((y - 430) / 130) ** 1.4))
    gd.rectangle((0, 560, W, H), fill=255)
    im.paste(Image.new('RGBA', (W, H), (*PRE, 255)), (0, 0), g)
    d = ImageDraw.Draw(im)
    im.alpha_composite(logo(190), (56, 48))
    d.text((50, 140), 'CARAVANA', font=fnt('Anton-Regular.ttf', 132), fill=CRE)
    txt_sombra(im, (56, 300), 'rumo ao Expansão Camp', fnt('InstrumentSerif-Italic.ttf', 52), (255, 214, 178), 8, 230)
    # passagem deitada: corpo à esquerda, canhoto à direita
    w, h = W - 100, 470
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    td.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, fill=(*CRE, 255))
    cx = int(w * .62)
    for y in (0, h):
        td.ellipse((cx - 22, y - 22, cx + 22, y + 22), fill=(0, 0, 0, 0))
    for y in range(40, h - 36, 24):
        td.line([(cx, y), (cx, y + 11)], fill=(*NAVY, 140), width=3)
    p = 44
    td.text((p, 34), 'PASSAGEM  ·  EXPANSÃO CAMP 2026', font=fnt('Inter.ttf', 20, 'Bold'), fill=FER)
    y1, y2 = 120, 330
    lx = p + 10
    for yy in range(y1 + 22, y2 - 16, 16):
        td.ellipse((lx - 3, yy - 3, lx + 3, yy + 3), fill=(*NAVY, 160))
    td.ellipse((lx - 10, y1 - 10, lx + 10, y1 + 10), outline=NAVY, width=4)
    td.ellipse((lx - 10, y2 - 10, lx + 10, y2 + 10), fill=LAR)
    tx = p + 40
    for (yb, lab, a1, a2) in ((y1, 'SAÍDA', ORIG_1, ORIG_2), (y2, 'DESTINO', DEST_1, DEST_2)):
        td.text((tx, yb - 42), lab, font=fnt('Inter.ttf', 18, 'SemiBold'), fill=(*NAVY, 170))
        td.text((tx, yb - 18), a1, font=fnt('Anton-Regular.ttf', 34 if len(a1) > 20 else 46), fill=NAVY)
        td.text((tx, yb + 42), a2, font=fnt('Inter.ttf', 18, 'Medium'), fill=NAVY)
    sx = cx + 36
    td.text((sx, 50), 'HORÁRIO', font=fnt('Inter.ttf', 20, 'Bold'), fill=(*NAVY, 170))
    td.text((sx - 4, 70), HORA, font=fnt('Anton-Regular.ttf', 150), fill=LAR)
    td.text((sx, 290), 'DATA', font=fnt('Inter.ttf', 20, 'Bold'), fill=(*NAVY, 170))
    td.text((sx, 318), DATA, font=fnt('Anton-Regular.ttf', 54), fill=NAVY)
    sombra_bloco(im, t, (50, 560), 26)
    return grao(im.convert('RGB'))


if __name__ == '__main__':
    story().save(os.path.join(OUT, 'saida-camp_story_1080x1920.png'))
    quadrado().save(os.path.join(OUT, 'saida-camp_whatsapp_1080x1080.png'))
    print('ok')
