"""CARAVANA — Expansão Camp (saída sexta 04/12 às 17h, Sede Setorial de Nova Contagem).
Referência de nível: "Caravana Conex Nacional '23" (endesign): energia de rua — spray, papel rasgado com padrão de texto,
título gigante de borda a borda, informações em FITAS tortas de alto contraste, ônibus grande na cor da marca cortado
pela borda, setas do Expansão. Aqui com a identidade do Camp: laranja, azul-marinho, creme e o azul-claro da faixa do logo.
uso: python3 camp/saida/compor_caravana.py  → camp/saida/ENTREGA/caravana-camp_{story,whatsapp}.png
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(D))
F = os.path.expanduser('~/.local/share/fonts/')
OUT = os.path.join(D, 'ENTREGA')
K = 2                                                     # desenha em 2× e reduz no fim (bordas limpas)
NAVY, NAVY_D, LAR, FER, CRE, AZC, PRE = (29, 42, 56), (20, 30, 41), (226, 99, 42), (200, 80, 30), (246, 236, 220), (132, 190, 228), (11, 13, 16)
rng = np.random.default_rng(2026)


def fnt(n, s, v=None):
    f = ImageFont.truetype(F + n, int(s * K))
    if v:
        f.set_variation_by_name(v)
    return f


def textura(nome, size):
    p = R + '/assets/packs/Texturas/Resource Boy - Grunge Textures/' + nome
    return Image.open(p).convert('L').resize(size, Image.LANCZOS)


# ---------- elementos ----------
def spray(size, centros, cor, dens=1.0, seed=1):
    """tinta spray: nuvens macias + respingos + escorridos; devolve RGBA."""
    W, H = size
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.zeros((H, W), np.float32)
    for (cx, cy, rad, k) in centros:
        a += k * np.exp(-(((xx - cx) / rad) ** 2 + ((yy - cy) / (rad * .8)) ** 2) * 1.6)
    noise = np.asarray(Image.fromarray((r.random((H // 6, W // 6)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    a = np.clip(a * (.75 + .5 * noise), 0, 1)
    # respingos: pontinhos mais densos perto das nuvens
    dots = (r.random((H, W)) < (a * .04 * dens + .0004)).astype(np.float32)
    dots = np.asarray(Image.fromarray((dots * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))).astype(np.float32) / 255
    a = np.clip(np.where(a > .55, 1.0, a ** 1.2) + dots * .9, 0, 1)
    img = Image.new('RGBA', size, (*cor, 0))
    m = Image.fromarray((a * 255).astype(np.uint8))
    # escorridos
    d = ImageDraw.Draw(m)
    for (cx, cy, rad, k) in centros:
        for _ in range(int(4 * k)):
            x = cx + r.uniform(-rad * .8, rad * .8)
            y0 = cy + rad * r.uniform(.2, .6)
            ln = r.uniform(60, 320) * K
            w = r.uniform(5, 12) * K
            d.rounded_rectangle((x - w / 2, y0, x + w / 2, y0 + ln), radius=w / 2, fill=255)
            d.ellipse((x - w * .8, y0 + ln - w * .8, x + w * .8, y0 + ln + w * .8), fill=255)
    img.putalpha(m)
    return img


def rasgo(size, pts, cor, textura_papel=None, seed=3):
    """papel rasgado: polígono com bordas serrilhadas irregulares + borda branca de fibra."""
    r = np.random.default_rng(seed)
    W, H = size
    poly = []
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        n = int(math.hypot(x1 - x0, y1 - y0) / (9 * K)) + 1
        for j in range(n):
            t = j / n
            nx, ny = -(y1 - y0), (x1 - x0)
            ln = math.hypot(nx, ny) + 1e-6
            off = r.normal(0, 4 * K) + 7 * K * math.sin(j * .7 + r.uniform(0, 3))
            poly.append((x0 + (x1 - x0) * t + nx / ln * off, y0 + (y1 - y0) * t + ny / ln * off))
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    fibra = m.filter(ImageFilter.MaxFilter(9))
    papel = Image.new('RGBA', size, (*cor, 255))
    if textura_papel is not None:
        papel = Image.composite(papel, papel, m)
        tp = textura_papel.resize(size).convert('RGB')
        papel = Image.fromarray(np.clip(np.asarray(papel.convert('RGB')).astype(np.float32) * (np.asarray(tp).astype(np.float32) / 255 * .35 + .65), 0, 255).astype(np.uint8)).convert('RGBA')
    out = Image.new('RGBA', size, (0, 0, 0, 0))
    out.paste(Image.new('RGBA', size, (255, 252, 245, 255)), (0, 0), fibra)       # fibra branca do rasgo
    out.paste(papel, (0, 0), m)
    return out, m


def fita(w, h, cor, ang, seed=5):
    """fita adesiva: retângulo com pontas serrilhadas; devolve RGBA rotacionado + caixa útil."""
    r = np.random.default_rng(seed)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    pts = []
    for y in np.linspace(0, h, 9):
        pts.append((r.uniform(0, 10 * K), y))
    pts = [(0 + p[0], p[1]) for p in pts]
    right = [(w - r.uniform(0, 10 * K), y) for y in np.linspace(h, 0, 9)]
    ImageDraw.Draw(im).polygon(pts + right, fill=(*cor, 255))
    # leve brilho de fita
    g = Image.new('L', (w, h), 0)
    ImageDraw.Draw(g).rectangle((0, int(h * .08), w, int(h * .22)), fill=26)
    im.paste(Image.new('RGBA', (w, h), (255, 255, 255, 255)), (0, 0), ImageChops.multiply(g, im.split()[3]))
    return im, ang


def colar(base, im, xy, ang=0, sombra=True):
    if ang:
        im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    if sombra:
        sh = Image.new('RGBA', base.size, (0, 0, 0, 0))
        a = Image.new('L', base.size, 0)
        a.paste(im.split()[3], (xy[0] + 6 * K, xy[1] + 10 * K))
        sh.putalpha(a.filter(ImageFilter.GaussianBlur(8 * K)).point(lambda v: v * 110 // 255))
        base.alpha_composite(sh)
    base.alpha_composite(im, xy)
    return im.size


def seta(h, cor):
    s = Image.open(R + '/assets/marca/DRIVE SETAS E LOGOS DO EXPANSÃO/SETA.png').convert('RGBA')
    s = s.resize((int(s.width * h / s.height), h), Image.LANCZOS)
    c = Image.new('RGBA', s.size, (*cor, 255))
    c.putalpha(s.split()[3])
    return c


# marcas/identificação na foto original (960×720): nome da empresa (lateral e frente), logo W, número (lateral e frente),
# placa, letreiro de destino, selos ANTT, site
APAGAR = [(735, 330, 848, 370), (212, 438, 300, 464), (622, 316, 676, 380), (532, 352, 578, 384), (225, 538, 276, 566),
          (172, 440, 196, 486), (205, 247, 336, 268), (585, 371, 626, 389)]


def onibus(largura):
    """ônibus na cor do Camp: o amarelo vira laranja (mantém luz e sombra); marcas e placa apagadas."""
    im = Image.open(os.path.join(D, 'onibus_recorte.png')).convert('RGBA')
    rgb = im.convert('RGB')
    a = np.asarray(rgb).astype(np.float32) / 255
    a = np.clip(a, 0, 1)
    al = np.asarray(im).astype(np.float32)[..., 3] / 255
    H0, W0 = al.shape
    al[int(H0 * .42):int(H0 * .58), :int(W0 * .1)] = 0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    amarelo = np.clip((np.minimum(r, g) - b - .18) / .2, 0, 1)[..., None]
    L = (a * [.3, .59, .11]).sum(-1, keepdims=True)
    laranja = np.clip(np.array([.886, .388, .165]) * (L / .72) ** 1.1, 0, 1)
    a = a * (1 - amarelo) + laranja * amarelo
    a = np.clip((a - .5) * 1.12 + .5, 0, 1)
    # apaga marcas/placa: inpainting por difusão (a cor dos arredores escorre para dentro da caixa)
    for x0, y0, x1, y1 in APAGAR:
        m_ = 8
        X0, Y0, X1, Y1 = max(x0 - m_, 0), max(y0 - m_, 0), min(x1 + m_, a.shape[1]), min(y1 + m_, a.shape[0])
        reg = a[Y0:Y1, X0:X1].copy()
        msk = np.zeros(reg.shape[:2], bool)
        msk[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = True
        reg[msk] = reg[~msk].mean(0)
        for _ in range(400):
            p_ = np.pad(reg, ((1, 1), (1, 1), (0, 0)), mode='edge')
            avg = (p_[:-2, 1:-1] + p_[2:, 1:-1] + p_[1:-1, :-2] + p_[1:-1, 2:]) / 4
            reg[msk] = avg[msk]
        reg[msk] += np.random.default_rng(x0).normal(0, .01, (msk.sum(), 1))
        a[Y0:Y1, X0:X1] = reg
    a = np.clip(a, 0, 1)
    out = Image.fromarray((np.dstack([a, al]) * 255).astype(np.uint8), 'RGBA')
    bb = out.getbbox()
    out = out.crop(bb)
    sc = largura / out.width
    out = out.resize((largura, int(out.height * sc)), Image.LANCZOS)
    # farol direito (o que aparece): contorno da peça na foto original, levado para a escala final
    lamp = [(330, 506), (344, 494), (372, 478), (396, 464), (411, 457), (408, 468), (386, 482), (356, 499), (336, 509)]
    farois = [[((x - bb[0]) * sc, (y - bb[1]) * sc) for x, y in lamp]]     # só o farol visível (o outro fica no canto do para-choque)
    out = out.filter(ImageFilter.UnsharpMask(3, 90, 2)).filter(ImageFilter.UnsharpMask(18, 25, 3))   # nitidez + contraste local
    return out, farois


def logo(w):
    lg = Image.open(R + '/assets/camp/02_logos/expansao_camp_nova_contagem_laranja.png').convert('RGBA')
    lg = lg.crop(lg.getbbox())
    return lg.resize((w, round(lg.height * w / lg.width)), Image.LANCZOS)


def texto_fita(base, xy, linhas, ang, cor_fita=LAR, cor_txt=PRE, pad=(34, 18), seed=7):
    """linhas: [(texto, fonte)], uma fita por bloco; devolve altura usada."""
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    ws = [d0.textbbox((0, 0), t, font=f) for t, f in linhas]
    w = max(b[2] - b[0] for b in ws) + pad[0] * 2 * K
    hs = [b[3] - b[1] for b in ws]
    gap = 6 * K
    h = sum(hs) + gap * (len(linhas) - 1) + pad[1] * 2 * K
    tp, _ = fita(w, h, cor_fita, ang, seed)
    d = ImageDraw.Draw(tp)
    y = pad[1] * K
    for (t, f), b, hh in zip(linhas, ws, hs):
        d.text((pad[0] * K - b[0], y - b[1]), t, font=f, fill=cor_txt)
        y += hh + gap
    colar(base, tp, xy, ang)
    return h


def padrao_texto(size, txt, f, cor, ang=-8):
    """texto repetido em linhas (como o EXP'MG do Conex), girado."""
    W, H = size
    big = Image.new('RGBA', (int(W * 1.6), int(H * 1.6)), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    bb = d.textbbox((0, 0), txt + '  ', font=f)
    lw, lh = bb[2] - bb[0], int((bb[3] - bb[1]) * 1.25)
    for i, y in enumerate(range(0, big.height, lh)):
        off = -(i * lw // 3) % lw
        for x in range(-off, big.width, lw):
            d.text((x, y), txt, font=f, fill=cor)
    big = big.rotate(ang, resample=Image.BICUBIC)
    return big.crop(((big.width - W) // 2, (big.height - H) // 2, (big.width - W) // 2 + W, (big.height - H) // 2 + H))


def lettering(texto, largura, altura, escala_fim=.7, inclin=.18, cor=CRE, cor_bloco=FER):
    """CARAVANA desenhada: letras diminuindo para a direita (a caravana indo embora), inclinadas para frente,
    encaixadas com vão fino (cada letra por cima da anterior), riscos de velocidade nas primeiras letras e
    sombra sólida em bloco (volume, sem contorno). Devolve RGBA."""
    n = len(texto)
    ft = fnt('Anton-Regular.ttf', 400)
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    masks = []
    for i, ch in enumerate(texto):
        bb = d0.textbbox((0, 0), ch, font=ft)
        m = Image.new('L', (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), 0)
        ImageDraw.Draw(m).text((4 - bb[0], 4 - bb[1]), ch, font=ft, fill=255)
        masks.append(m)
    esc = [1 - (1 - escala_fim) * (i / (n - 1)) for i in range(n)]
    h0 = masks[0].height
    sobre = .055                                                    # encaixe: cada letra avança sobre a anterior
    larg = sum(m.width * e for m, e in zip(masks, esc)) - sum(masks[i].width * esc[i] * sobre for i in range(1, n))
    k = largura / (larg + h0 * inclin)
    H_ = int(h0 * k) + 40 * K
    W_ = int(largura) + 40 * K
    comp = Image.new('L', (W_, H_), 0)
    x = 20 * K
    meio = H_ / 2
    gap = int(5 * K)
    for i, (m, e) in enumerate(zip(masks, esc)):
        w_, h_ = int(m.width * e * k), int(m.height * e * k)
        mm = m.resize((w_, h_), Image.LANCZOS)
        if i:
            x -= int(masks[i].width * e * k * sobre)
        y = int(meio - h_ / 2 + (1 - e) * h0 * k * .18)               # a linha de base sobe um pouco (ponto de fuga acima)
        L = Image.new('L', (W_, H_), 0)
        L.paste(mm, (x, y))
        vao = L.filter(ImageFilter.MaxFilter(2 * gap + 1))
        comp = ImageChops.subtract(comp, vao)
        comp = ImageChops.lighter(comp, L)
        x += w_
    # riscos de velocidade (cortes horizontais) nas três primeiras letras, saindo da esquerda
    cut = Image.new('L', (W_, H_), 0)
    cd = ImageDraw.Draw(cut)
    for j, (fy, comp_x) in enumerate(((.62, .42), (.70, .30), (.78, .20))):
        y = int(H_ * fy)
        cd.rounded_rectangle((0, y, int(W_ * comp_x), y + int(7 * K)), radius=int(3 * K), fill=255)
    comp = ImageChops.subtract(comp, cut)
    # inclinação para frente
    comp = comp.transform((W_ + int(H_ * inclin), H_), Image.AFFINE, (1, inclin, -H_ * inclin, 0, 1, 0), resample=Image.BICUBIC)
    # sombra em bloco (volume)
    out = Image.new('RGBA', (comp.width + 24 * K, comp.height + 24 * K), (0, 0, 0, 0))
    for t in range(1, 16 * K, 2):
        out.paste(Image.new('RGBA', comp.size, (*cor_bloco, 255)), (t, t), comp)
    out.paste(Image.new('RGBA', comp.size, (*cor, 255)), (0, 0), comp)
    wear = textura('009.jpg', out.size).point(lambda v: 255 - min(255, v * 2))
    out.putalpha(ImageChops.multiply(out.split()[3], wear))
    return out


def adesivo(img, borda=10):
    """logo como adesivo: borda branca recortada + sombra."""
    a = img.split()[3]
    pad = borda * K * 2
    big = Image.new('L', (img.width + pad * 2, img.height + pad * 2), 0)
    big.paste(a, (pad, pad))
    contorno = big.filter(ImageFilter.MaxFilter(2 * borda * K + 1)).filter(ImageFilter.GaussianBlur(1))
    out = Image.new('RGBA', big.size, (0, 0, 0, 0))
    out.paste(Image.new('RGBA', big.size, (255, 253, 248, 255)), (0, 0), contorno)
    out.alpha_composite(img, (pad, pad))
    return out


PK = R + '/assets/packs/'


def pack(rel, size):
    return Image.open(PK + rel).convert('RGB').resize(size, Image.LANCZOS)


def tela(base, over, op):
    """modo Tela (screen) com opacidade."""
    a = np.asarray(base.convert('RGB')).astype(np.float32) / 255
    o = np.asarray(over.convert('RGB')).astype(np.float32) / 255 * op
    r = 1 - (1 - a) * (1 - o)
    return Image.fromarray((r * 255).astype(np.uint8)).convert('RGBA')


def onibus_em_movimento(base, b, xy, farois, poeira_op=.3):
    """ônibus com borrão de movimento só na traseira (a frente fica nítida), sombra, poeira da estrada nas rodas,
    faróis acesos com brilho de lente horizontal discreto."""
    W, H = base.size
    bl = b.filter(ImageFilter.BoxBlur(26 * K))
    ramp = Image.linear_gradient('L').rotate(90).resize(b.size)           # 0 à esquerda (frente) → 255 à direita (trás)
    ramp = ramp.point(lambda v: int(max(0, v - 110) * 1.4))
    mov = Image.composite(bl, b, ramp)
    mov.putalpha(ImageChops.lighter(b.split()[3], Image.composite(bl.split()[3], Image.new('L', b.size, 0), ramp)))
    colar(base, mov, xy, 0, True)
    # poeira subindo atrás das rodas (névoa baixa, tingida de terra/laranja)
    fog = pack('Fumaça, névoa e poeira/Resource Boy - Fog Textures/104.jpg', (int(b.width * .9), int(b.height * .4)))
    fog = Image.fromarray(np.clip(np.asarray(fog).astype(np.float32) * np.array([1.0, .66, .42]), 0, 255).astype(np.uint8))
    layer = Image.new('RGB', (W, H), (0, 0, 0))
    layer.paste(fog, (xy[0] + int(b.width * .42), xy[1] + int(b.height * .80)))           # rodas e traseira
    base = tela(base, layer, poeira_op)
    # faróis ACESOS no formato da peça: lente quente-branca + brilho em volta + facho para a frente + flare anamórfico
    fl = Image.new('RGB', (W, H), (0, 0, 0))
    for poly in farois:
        P = [(xy[0] + px, xy[1] + py) for px, py in poly]
        cx_ = sum(p[0] for p in P) / len(P); cy_ = sum(p[1] for p in P) / len(P)
        if not (-300 * K < cx_ < W):
            continue
        lente = Image.new('L', (W, H), 0)
        ImageDraw.Draw(lente).polygon(P, fill=255)
        nucleo = lente.filter(ImageFilter.GaussianBlur(2 * K))
        brilho = lente.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(22 * K))
        halo = lente.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(70 * K))
        # facho: cone suave saindo do farol para a esquerda/baixo (a frente do ônibus)
        facho = Image.new('L', (W, H), 0)
        fd = ImageDraw.Draw(facho)
        L_ = 900 * K
        fd.polygon([(cx_, cy_ - 8 * K), (cx_ - L_, cy_ - 90 * K), (cx_ - L_, cy_ + 120 * K), (cx_, cy_ + 10 * K)], fill=45)
        facho = facho.filter(ImageFilter.GaussianBlur(60 * K))
        # farol de LED: luz BRANCA levemente fria (nada de laranja: o laranja não tem fonte nenhuma)
        for m_, cor, k_ in ((halo, (200, 220, 255), .35), (facho, (225, 236, 255), .9), (brilho, (235, 242, 255), 1.0), (nucleo, (255, 255, 255), 1.0)):
            fl = Image.fromarray(np.clip(np.asarray(fl).astype(np.float32) + np.asarray(m_).astype(np.float32)[..., None] / 255 * np.array(cor) * k_, 0, 255).astype(np.uint8))
        fla = pack('Overlays de luz — usar em TelaScreen/Resource-Boy-Lens-Flare-Overlays/08.jpg', (int(1100 * K), int(560 * K)))
        fl_L = np.asarray(fla.convert('L')).astype(np.float32)[..., None]          # flare dourado → branco-frio (cor do LED)
        fla = Image.fromarray(np.clip(fl_L * np.array([.92, .97, 1.0]), 0, 255).astype(np.uint8))
        fl2 = Image.new('RGB', (W, H), (0, 0, 0))
        fa = np.asarray(fla.convert('L').filter(ImageFilter.GaussianBlur(8 * K))).astype(np.float32)
        hy, hx = np.unravel_index(fa.argmax(), fa.shape)                       # ponto quente do flare → no centro do farol
        fl2.paste(fla, (int(cx_ - hx), int(cy_ - hy)))
        fl = Image.fromarray(np.maximum(np.asarray(fl), (np.asarray(fl2).astype(np.float32) * .8).astype(np.uint8)))
    return tela(base, fl, 1.0)


def acabamento(im, leak='049.jpg', leak_op=.45, bloom=.22):
    """luz e cor finais: vazamento de luz quente do canto, brilho nas partes claras, cor unificada, vinheta."""
    W, H = im.size
    lk = pack('Overlays de luz — usar em TelaScreen/Resource Boy - Light Leak Overlays/' + leak, (W, H))
    yy0, xx0 = np.mgrid[0:H, 0:W].astype(np.float32)
    canto = np.clip(1 - np.sqrt(((xx0 - W) / (W * .9)) ** 2 + (yy0 / (H * .45)) ** 2), 0, 1) ** 1.6   # só o canto de cima/direita
    lk = Image.fromarray((np.asarray(lk).astype(np.float32) * canto[..., None]).astype(np.uint8))
    im = tela(im, lk, leak_op)
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    L = (a * [.3, .59, .11]).sum(-1, keepdims=True)
    br = np.clip((L - .72) / .28, 0, 1) * a
    br = np.asarray(Image.fromarray((br * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18 * K))).astype(np.float32) / 255
    a = 1 - (1 - a) * (1 - br * bloom)
    sh = np.clip(1 - L / .35, 0, 1) ** 1.5
    a = a * (1 - sh * .12) + np.array([.06, .1, .16]) * sh * .12
    a = a + (L ** 2) * (np.array([1.0, .9, .78]) - .92) * .18
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = np.clip(1.28 - np.sqrt(((xx / W - .5) * 1.15) ** 2 + ((yy / H - .5) * .95) ** 2) * 1.1, .62, 1)[..., None]
    a = np.clip(a * vig, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8)).convert('RGBA')


def grao(im, k=6):
    a = np.asarray(im).astype(np.float32)
    a += np.random.default_rng(1).normal(0, k, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ---------- composições ----------
def story():
    W, H = 1080 * K, 1920 * K
    im = Image.new('RGBA', (W, H), (*NAVY, 255))
    # fundo: grunge clarinho + "CAMP" fantasma gigante
    gr = textura('023.jpg', (W, H)).point(lambda v: v * 60 // 255)
    im.paste(Image.new('RGBA', (W, H), (60, 80, 104, 255)), (0, 0), gr)
    gh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gh).text((-40 * K, 40 * K), 'CAMP', font=fnt('Anton-Regular.ttf', 720), fill=(*NAVY_D, 255))
    im.alpha_composite(gh)
    # spray laranja (cantos de cima e meio direito)
    im.alpha_composite(spray((W, H), [(60 * K, 120 * K, 380 * K, 1.0), (1040 * K, 80 * K, 300 * K, .8), (1000 * K, 900 * K, 260 * K, .6)], LAR, 1.0, 11))
    # setas do Expansão (azul-claro da faixa do logo), apontando para a direita = a caravana indo

    # papel rasgado com o padrão "EXPANSÃO CAMP"
    pts = [(-40 * K, 820 * K), (1120 * K, 760 * K), (1120 * K, 1500 * K), (-40 * K, 1600 * K)]
    pap, m = rasgo((W, H), pts, CRE, None, 3)
    pt = padrao_texto((W, H), 'EXPANSÃO CAMP', fnt('Anton-Regular.ttf', 74), (*NAVY, 52), -6)
    pap.alpha_composite(Image.composite(pt, Image.new('RGBA', (W, H), (0, 0, 0, 0)), m))
    colar(im, pap, (0, 0), 0, True)
    # setas do Expansão (azul-claro da faixa do logo) apontando para a direita = a caravana indo; cortadas pela borda
    colar(im, seta(300 * K, AZC), (880 * K, 600 * K), 0, True)
    colar(im, seta(190 * K, AZC), (790 * K, 660 * K), 0, True)
    # título: lettering
    t = lettering('CARAVANA', W - 90 * K, 0)
    colar(im, t, (14 * K, 205 * K), 0, True)
    # fita "rumo ao EXPANSÃO CAMP" (como o "CONEX NACIONAL")
    texto_fita(im, (300 * K, 570 * K), [('RUMO AO EXPANSÃO CAMP', fnt('Montserrat[wght].ttf', 46, 'Black'))], 2.5, LAR, PRE, (30, 14), 21)
    colar(im, adesivo(logo(290 * K)), (50 * K, 690 * K), -4, True)
    # informações em fitas (alto contraste)
    fl = fnt('Montserrat[wght].ttf', 40, 'Black')
    fv = fnt('Anton-Regular.ttf', 74)
    fs = fnt('Montserrat[wght].ttf', 30, 'Bold')
    y = 880 * K
    h1 = texto_fita(im, (150 * K, y), [('SAÍDA:  SEXTA 04/12  ÀS 17H', fnt('Anton-Regular.ttf', 66)),
                                       ('Sede Setorial de Nova Contagem', fnt('Montserrat[wght].ttf', 36, 'ExtraBold')),
                                       ('R. VL-6, 1000 · Nova Contagem, Contagem - MG', fs)], 2.2, LAR, PRE, (34, 20), 31)
    texto_fita(im, (210 * K, y + h1 + 40 * K), [('DESTINO:  RETIRO DAS PEDRAS', fnt('Anton-Regular.ttf', 56)),
                                                ('Ravena · Sabará/MG', fnt('Montserrat[wght].ttf', 32, 'ExtraBold'))], 1.6, CRE, PRE, (30, 16), 41)
    # ônibus grande na cor do Camp, cortado pela borda esquerda e de baixo
    # desgaste só no fundo e nos elementos gráficos (o ônibus fica limpo, por cima)
    g2 = textura('037.jpg', (W, H)).point(lambda v: v * 50 // 255)
    im.paste(Image.new('RGBA', (W, H), (255, 245, 230, 255)), (0, 0), g2)
    b, far = onibus(1500 * K)
    im = onibus_em_movimento(im, b, (-430 * K, H - b.height + 120 * K), far, .18)
    im = acabamento(im, '049.jpg', 0)
    out = im.convert('RGB').resize((1080, 1920), Image.LANCZOS)
    return grao(out)


def quadrado():
    W, H = 1080 * K, 1080 * K
    im = Image.new('RGBA', (W, H), (*NAVY, 255))
    gr = textura('023.jpg', (W, H)).point(lambda v: v * 60 // 255)
    im.paste(Image.new('RGBA', (W, H), (60, 80, 104, 255)), (0, 0), gr)
    gh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gh).text((380 * K, -120 * K), 'CAMP', font=fnt('Anton-Regular.ttf', 620), fill=(*NAVY_D, 255))
    im.alpha_composite(gh)
    im.alpha_composite(spray((W, H), [(40 * K, 80 * K, 320 * K, 1.0), (1060 * K, 560 * K, 260 * K, .7)], LAR, 1.0, 12))
    pts = [(-40 * K, 400 * K), (1120 * K, 350 * K), (1120 * K, 820 * K), (-40 * K, 880 * K)]
    pap, m = rasgo((W, H), pts, CRE, None, 4)
    pt = padrao_texto((W, H), 'EXPANSÃO CAMP', fnt('Anton-Regular.ttf', 60), (*NAVY, 52), -6)
    pap.alpha_composite(Image.composite(pt, Image.new('RGBA', (W, H), (0, 0, 0, 0)), m))
    colar(im, pap, (0, 0), 0, True)
    colar(im, seta(230 * K, AZC), (930 * K, 230 * K), 0, True)
    colar(im, seta(150 * K, AZC), (860 * K, 270 * K), 0, True)
    t = lettering('CARAVANA', W - 80 * K, 0)
    colar(im, t, (12 * K, 20 * K), 0, True)
    texto_fita(im, (250 * K, 290 * K), [('RUMO AO EXPANSÃO CAMP', fnt('Montserrat[wght].ttf', 36, 'Black'))], 2.5, LAR, PRE, (26, 12), 21)
    h1 = texto_fita(im, (420 * K, 430 * K), [('SAÍDA: SEXTA 04/12 ÀS 17H', fnt('Anton-Regular.ttf', 50)),
                                            ('Sede Setorial de Nova Contagem', fnt('Montserrat[wght].ttf', 28, 'ExtraBold')),
                                            ('R. VL-6, 1000 · Nova Contagem, Contagem - MG', fnt('Montserrat[wght].ttf', 20, 'Bold'))], 2.2, LAR, PRE, (26, 14), 31)
    texto_fita(im, (470 * K, 430 * K + h1 + 26 * K), [('DESTINO: RETIRO DAS PEDRAS', fnt('Anton-Regular.ttf', 40)),
                                                     ('Ravena · Sabará/MG', fnt('Montserrat[wght].ttf', 24, 'ExtraBold'))], 1.6, CRE, PRE, (24, 12), 41)
    g2 = textura('037.jpg', (W, H)).point(lambda v: v * 50 // 255)
    im.paste(Image.new('RGBA', (W, H), (255, 245, 230, 255)), (0, 0), g2)
    b, far = onibus(980 * K)
    im = onibus_em_movimento(im, b, (-330 * K, H - b.height + 90 * K), far, .18)
    colar(im, adesivo(logo(210 * K), 8), (810 * K, 905 * K), -4, True)
    im = acabamento(im, '049.jpg', 0)
    return grao(im.convert('RGB').resize((1080, 1080), Image.LANCZOS))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    story().save(os.path.join(OUT, 'caravana-camp_story_1080x1920.png'))
    quadrado().save(os.path.join(OUT, 'caravana-camp_whatsapp_1080x1080.png'))
    print('ok')
