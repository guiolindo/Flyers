"""Tratamento profissional das fotos do Expansão Camp (câmera Nikon P510 via Ponte Câmera).
Objetivo: cor NATURAL e limpa, de fotógrafo de evento — nada de filtro "cinematográfico" (teal/laranja), halação ou
vinheta pesada (diretriz "cara de IA"). Pele bonita, céu e verde do sítio vivos, sombras abertas.

Passos (por foto):
  1. balanço de branco leve (mundo cinza parcial — só corrige o excesso, não neutraliza a luz do fim de tarde);
  2. níveis por percentil (preto/branco), recuperação de altas luzes e abertura de sombras (curva suave);
  3. contraste local (unsharp grande, raio ~ 1,5% do lado) — dá "profundidade" sem HDR;
  4. vibração (satura mais o que está pouco saturado, protege tons de pele);
  5. nitidez de saída e exportação.

Formatos de saída: feed 4:5 (1080x1350), story 9:16 (1080x1920) com a foto INTEIRA sobre fundo desfocado dela mesma
(nunca recortar gente), e original tratado em tamanho cheio.

uso:
  python3 camp/fotos/tratar.py entrada.jpg [entrada2.jpg ...] --saida pasta [--recorte feed=x0,y0,x1,y1]
  python3 camp/fotos/tratar.py --folha pasta_de_fotos folha.jpg     # folha de contato numerada para escolher
"""
import argparse
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

FONTE = os.path.expanduser('~/.local/share/fonts/Montserrat[wght].ttf')


def tratar(im):
    im = ImageOps.exif_transpose(im).convert('RGB')
    a = np.asarray(im).astype(np.float32) / 255
    small = a[::8, ::8]
    # 1) balanço de branco parcial (50% do mundo cinza, em tons médios)
    L = small.mean(-1)
    meio = small[(L > .2) & (L < .85)]
    if len(meio) > 100:
        m = meio.mean(0)
        ganho = (m.mean() / np.maximum(m, 1e-3)) ** .25
        ganho[2] = min(ganho[2], 1.0)                         # nunca esfria a foto (sítio, pele, fim de tarde)
        a = a * ganho
    # 2) níveis + curva de tom (abre sombra, segura alta luz)
    lo = np.percentile(a[::8, ::8], .4)
    hi = np.percentile(a[::8, ::8], 99.85) * 1.02            # deixa o branco da parede/céu respirar
    a = np.clip((a - lo) / max(hi - lo, .2), 0, 1.2)
    med = np.median((a[::8, ::8] * [.299, .587, .114]).sum(-1))
    gama = np.clip(np.log(.46) / np.log(max(min(med, .9), .05)), .75, 1.1)   # meios-tons no lugar (abre se escura)
    a = np.clip(a, 0, 1) ** gama
    lum = (a * [.299, .587, .114]).sum(-1, keepdims=True)
    sombra = np.clip(1 - lum / .45, 0, 1) ** 1.5 * .32
    alta = np.clip((lum - .75) / .45, 0, 1) ** 2 * .25
    a = a + sombra * (1 - a) * .6 - alta * a * .5
    a = np.clip(a, 0, 1)
    # 3) contraste local só nos meios-tons (sem halo em borda forte: cabeça contra parede clara, céu)
    img = Image.fromarray((a * 255).astype(np.uint8))
    raio = max(img.size) * .012
    b = np.asarray(img.filter(ImageFilter.UnsharpMask(radius=raio, percent=22, threshold=2))).astype(np.float32) / 255
    borda = np.asarray(img.convert('L').filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(raio * .6))).astype(np.float32) / 255
    peso = np.clip(1 - borda * 6, 0, 1)[..., None] * (1 - np.abs(lum - .5) * 1.6).clip(0, 1)
    a = a * (1 - peso) + b * peso
    # 4) vibração com proteção de pele
    mx, mn = a.max(-1, keepdims=True), a.min(-1, keepdims=True)
    sat = (mx - mn) / (mx + 1e-4)
    r, g, b = a[..., :1], a[..., 1:2], a[..., 2:3]
    pele = ((r > g) & (g > b) & (sat > .15) & (sat < .6)).astype(np.float32)
    ganho = 1 + .28 * (1 - sat) * (1 - .7 * pele)
    lum = (a * [.299, .587, .114]).sum(-1, keepdims=True)
    a = np.clip(lum + (a - lum) * ganho, 0, 1)
    img = Image.fromarray((a * 255).astype(np.uint8))
    return img


def nitidez(img):
    return img.filter(ImageFilter.UnsharpMask(radius=1.1, percent=70, threshold=3))


def feed(img, caixa=None):
    """4:5. Sem caixa: corte central (só use quando ninguém fica cortado; senão passe --recorte)."""
    W, H = 1080, 1350
    if caixa:
        img = img.crop(caixa)
    else:
        w, h = img.size
        if w / h > W / H:
            nw = int(h * W / H)
            img = img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(w * H / W)
            img = img.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    return nitidez(img.resize((W, H), Image.LANCZOS))


def story(img):
    """9:16 com a foto INTEIRA no centro e o fundo sendo ela mesma desfocada e escurecida."""
    W, H = 1080, 1920
    fundo = ImageOps.fit(img, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    fundo = Image.blend(fundo, Image.new('RGB', (W, H), (11, 13, 16)), .45)
    f = img.copy()
    f.thumbnail((W, H), Image.LANCZOS)
    fundo.paste(nitidez(f), ((W - f.width) // 2, (H - f.height) // 2))
    return fundo


def folha(pasta, saida, lado=300, col=6):
    arqs = sorted(x for x in os.listdir(pasta) if x.lower().endswith(('.jpg', '.jpeg', '.png')))
    lin = (len(arqs) + col - 1) // col
    fl = Image.new('RGB', (col * lado, lin * (lado + 30)), (20, 20, 20))
    d = ImageDraw.Draw(fl)
    ft = ImageFont.truetype(FONTE, 20)
    for i, n in enumerate(arqs):
        im = ImageOps.exif_transpose(Image.open(os.path.join(pasta, n))).convert('RGB')
        im.thumbnail((lado - 6, lado - 6))
        x, y = (i % col) * lado, (i // col) * (lado + 30)
        fl.paste(im, (x + (lado - im.width) // 2, y + (lado - im.height) // 2))
        d.text((x + 6, y + lado + 2), n, font=ft, fill=(240, 200, 120))
    fl.save(saida, quality=88)
    print('folha', saida, len(arqs), 'fotos')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('fotos', nargs='*')
    ap.add_argument('--saida', default='camp/fotos/saida')
    ap.add_argument('--recorte', default=None, help='x0,y0,x1,y1 na foto original para o feed 4:5')
    ap.add_argument('--folha', nargs=2, metavar=('PASTA', 'SAIDA'))
    o = ap.parse_args()
    if o.folha:
        folha(*o.folha)
    for p in o.fotos:
        base = os.path.splitext(os.path.basename(p))[0]
        os.makedirs(o.saida, exist_ok=True)
        t = tratar(Image.open(p))
        nitidez(t).save(f'{o.saida}/{base}_tratada.jpg', quality=94)
        cx = tuple(int(v) for v in o.recorte.split(',')) if o.recorte else None
        feed(t, cx).save(f'{o.saida}/{base}_feed.jpg', quality=94)
        story(t).save(f'{o.saida}/{base}_story.jpg', quality=94)
        print('ok', base)
