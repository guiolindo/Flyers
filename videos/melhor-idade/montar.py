"""Vídeo homenagem — Culto da Melhor Idade (sáb 19/12/2026). Projetor: paisagem 1920×1080, 30 fps, ~95 s.
Música: Mara Lima — "In memorian" (enviada pelo Guilherme), editada na batida (107,7 BPM; uma batida = 0,557 s):
  intro 0–17,229 s  +  pré-refrão/refrão 103,189–181,5 s (emenda em batida e fim de frase; fade no fim).
Material: entradas pelo tapete vermelho (celular, vertical; só os trechos em que a irmã caminha até a câmera — corredor
vazio, gente passando e câmera sacudindo ficaram de fora), o coral (WhatsApp, horizontal 848×478 → moldura sobre fundo
desfocado), três fotos antigas (WhatsApp, ampliadas 2× com EDSR).
uso: python3 videos/melhor-idade/montar.py <pasta_dos_videos> <saida.mp4> [quadro:<s>]
"""
import math
import os
import subprocess
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
FD = os.path.expanduser('~/.local/share/fonts/')
V = sys.argv[1]
SAIDA = sys.argv[2]
W, H, FPS = 1920, 1080, 30                               # projetor (paisagem)
BEAT = 0.5572789
A_FIM, B_INI, B_FIM = 17.229, 103.189, 181.5
T_REFRAO = A_FIM + (123.809 - B_INI)                   # 37,85 s no vídeo: o refrão explode
T_TOTAL = A_FIM + (B_FIM - B_INI)                       # ~95,5 s
MUSICA = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('quadro') else None
CORAL = os.path.join(V, 'coral.mp4')
LUZ = np.array([1.0, .82, .56])
CREME = np.array([248, 238, 220]) / 255
OURO_A, OURO_B = np.array([255, 230, 172]) / 255, np.array([214, 160, 76]) / 255


def b(n):                                               # n batidas em segundos
    return n * BEAT


# ---------------------------------------------------------------- roteiro (tempo no vídeo; cada fim cai numa batida)
# (tipo, fonte, entrada_no_arquivo, duração_no_vídeo)
ROT = [
    ('titulo', None, 0, b(10)),
    ('foto', 'foto1_grupo_rosa.jpg', 0, b(7)),
    ('foto', 'foto2_mulheres_de_fe.jpg', 0, b(7)),
    ('foto', 'foto3_encontro_professores.jpg', 0, A_FIM - b(24)),   # termina junto com a intro da música
]
pre = T_REFRAO - A_FIM                                  # 20,62 s até o refrão
ROT += [
    ('vert', 'v_1000404581.mp4', 0.6, b(13)),          # irmã com a sacola: da porta até a câmera
    ('vert', 'v_1000404580.mp4', 14.6, b(14)),         # vestido claro
    ('vert', 'v_1000404582.mp4', 16.6, pre - b(27)),   # vestido florido e óculos, sorrindo
    ('vert', 'v_1000404575.mp4', 3.0, b(12)),          # REFRÃO: cabelo branco, flor na mão, chega sorrindo
    ('coral', CORAL, 3.0, b(5)),                       # o irmão cantando
    ('vert', 'v_1000404576.mp4', 1.0, b(14)),          # irmã de bengala
    ('vert', 'v_1000404575.mp4', 15.2, b(9)),          # blusa rosa (antes de a do florido entrar)
    ('coral', CORAL, 18.0, b(6)),                      # as irmãs cantando
    ('vert', 'v_1000404575.mp4', 25.6, b(11)),         # verde-água acenando
    ('vert', 'v_1000404576.mp4', 27.6, b(10)),         # vestido estampado
    ('vert', 'v_1000404575.mp4', 10.8, b(3)),          # blusa vermelha acenando
    ('vert', 'v_1000404575.mp4', 20.95, b(3)),         # vestido florido
    ('vert', 'v_1000404575.mp4', 43.0, b(10)),         # blusa vinho
]
usado = sum(r[3] for r in ROT)
ROT += [('coral', CORAL, 36.5, T_TOTAL - usado)]       # plano geral do coral → cartão final por cima
XF = 0.40                                              # dissolve (s): cada trecho precisa durar dur+XF sem outra pessoa entrar


def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), max(.5, s))


def fonte(nome, tam, eixos=None):
    f = ImageFont.truetype(FD + nome, tam)
    if eixos:
        f.set_variation_by_axes(eixos)
    return f


def texto(txt, f, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    larg = int(sum(d.textlength(c, font=f) for c in txt) + track * max(0, len(txt) - 1) + f.size)
    im = Image.new('L', (larg, int(f.size * 1.7)))
    dr = ImageDraw.Draw(im)
    x = f.size // 4
    for c in txt:
        dr.text((x, f.size // 5), c, font=f, fill=255)
        x += d.textlength(c, font=f) + track
    return np.asarray(im.crop(im.getbbox())).astype(np.float32) / 255


def ouro(a):
    t = np.linspace(0, 1, a.shape[0])[:, None, None]
    return np.dstack([OURO_A * (1 - t) + OURO_B * t * np.ones_like(a)[..., None], a])


def cor(a, c):
    return np.dstack([np.ones(a.shape + (3,), np.float32) * c, a])


def over(img, a, x, y, op=1.0):
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0 or op <= 0:
        return
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]
    m = s[..., 3:] * op
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + s[..., :3] * m


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.18 - np.hypot((xx / W - .5) * 1.0, (yy / H - .5) * .9) * .95, .45, 1)[..., None]
GRAO = [np.random.default_rng(k).normal(0, .016, (H // 2, W // 2, 1)).astype(np.float32) for k in range(6)]
GRAO = [cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] for g in GRAO]
# fundo escuro dourado (cartões), mesma identidade do projetor/slides do dia
FUNDO = np.zeros((H, W, 3), np.float32) + np.array([.035, .025, .02])
FUNDO += (np.exp(-(np.hypot((xx - W / 2) / W, (yy - H * .45) / H) / .50) ** 2) * .15)[..., None] * LUZ
rng = np.random.default_rng(12)
po = np.zeros((H, W), np.float32)
for _ in range(80):
    cv2.circle(po, (int(rng.integers(0, W)), int(rng.integers(0, H))), int(rng.choice([1, 2, 2, 3, 5])), float(rng.uniform(.15, .6)), -1, cv2.LINE_AA)
FUNDO = 1 - (1 - FUNDO) * (1 - blur(po, 1.2)[..., None] * LUZ * .6)


def grade(img):
    """look único para tudo: tons quentes, preto levemente levantado, altas luzes suaves (janela estourada), vinheta."""
    img = np.clip(img, 0, 1)
    img = img * np.array([1.04, 1.0, .93]) + np.array([.012, .008, .0])
    img = 1 - np.exp(-img * 1.9) * 1.0                          # rolagem suave das altas luzes
    img = img / (1 - math.exp(-1.9))
    L = img.mean(2, keepdims=True)
    img = L + (img - L) * .92                                    # um pouco menos saturado (tapete vermelho forte)
    img = img + (img - img * img) * (img - .5) * .5              # contraste em S suave
    return np.clip(img * VIG, 0, 1)


# ---------------------------------------------------------------- leitores de vídeo (quadro a quadro, sem carregar tudo)
class Leitor:
    def __init__(self, arq, ini, dur, w, h):
        self.w, self.h = w, h
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{ini:.3f}', '-i', arq, '-t', f'{dur + 1:.3f}',
                                   '-vf', f'scale={w}:{h},fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                  stdout=subprocess.PIPE)
        self.ult = None

    def prox(self):
        buf = self.p.stdout.read(self.w * self.h * 3)
        if len(buf) == self.w * self.h * 3:
            self.ult = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3).astype(np.float32) / 255
        return self.ult

    def fecha(self):
        self.p.stdout.close()
        self.p.kill()


def cobrir(im, z=1.0, foco_y=.5):
    """preenche o quadro (corta as sobras) com zoom z."""
    h, w = im.shape[:2]
    sc = max(W / w, H / h) * z
    fw, fh = int(w * sc + .5), int(h * sc + .5)
    r = cv2.resize(im, (fw, fh), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
    x, y = (fw - W) // 2, int((fh - H) * foco_y)
    return r[y:y + H, x:x + W]


def moldura(fg, z=1.0):
    """imagem em pé dentro do quadro deitado (projetor): a frente na altura toda, ao centro; nas laterais a mesma cena
    ampliada, desfocada e escura (preenche sem barra preta)."""
    pq = cv2.resize(fg, (max(2, fg.shape[1] // 8), max(2, fg.shape[0] // 8)), interpolation=cv2.INTER_AREA)
    img = cobrir(blur(pq, 3)) * .38
    h, w = fg.shape[:2]
    sc = H / h * z
    fw, fh = int(w * sc), int(h * sc)
    f = cv2.resize(fg, (fw, fh), interpolation=cv2.INTER_LINEAR)
    f = f[(fh - H) // 2:(fh - H) // 2 + H]
    x = (W - fw) // 2
    sh = np.zeros((H, W), np.float32)
    sh[:, max(0, x):x + fw] = 1
    img *= (1 - blur(sh, 40) * .55)[..., None]                  # sombra suave nas bordas da imagem
    img[:, max(0, x):x + fw] = f[:, max(0, -x):max(0, -x) + min(fw, W)]
    return img


    def fecha(self):
        self.p.stdout.close()
        self.p.kill()


def cobrir(im, z=1.0, foco_y=.5):
    """preenche o quadro (corta as sobras) com zoom z."""
    h, w = im.shape[:2]
    sc = max(W / w, H / h) * z
    fw, fh = int(w * sc + .5), int(h * sc + .5)
    r = cv2.resize(im, (fw, fh), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
    x, y = (fw - W) // 2, int((fh - H) * foco_y)
    return r[y:y + H, x:x + W]


def moldura(fg, z=1.0):
    """imagem em pé dentro do quadro deitado (projetor): a frente na altura toda, ao centro; nas laterais a mesma cena
    ampliada, desfocada e escura (preenche sem barra preta)."""
    pq = cv2.resize(fg, (max(2, fg.shape[1] // 8), max(2, fg.shape[0] // 8)), interpolation=cv2.INTER_AREA)
    img = cobrir(blur(pq, 3)) * .38
    h, w = fg.shape[:2]
    sc = H / h * z
    fw, fh = int(w * sc), int(h * sc)
    f = cv2.resize(fg, (fw, fh), interpolation=cv2.INTER_LINEAR)
    f = f[(fh - H) // 2:(fh - H) // 2 + H]
    x = (W - fw) // 2
    sh = np.zeros((H, W), np.float32)
    sh[:, max(0, x):x + fw] = 1
    img *= (1 - blur(sh, 40) * .55)[..., None]                  # sombra suave nas bordas da imagem
    img[:, max(0, x):x + fw] = f[:, max(0, -x):max(0, -x) + min(fw, W)]
    return img


class Segmento:
    def __init__(self, tipo, src, ini, dur):
        self.tipo, self.src, self.ini, self.dur = tipo, src, ini, dur
        self.leitor = None
        self.n = 0

    def abre(self):
        if self.tipo == 'vert':
            self.leitor = Leitor(os.path.join(V, self.src), self.ini, self.dur + XF, 608, 1080)
        elif self.tipo == 'coral':
            self.leitor = Leitor(self.src, self.ini, self.dur + XF, W, H)
        elif self.tipo == 'foto':
            im = cv2.cvtColor(cv2.imread(os.path.join(AQUI, 'fonte', self.src)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
            self.foto = im

    def quadro(self, t):
        """t: tempo local (s) dentro do segmento."""
        if self.leitor is None and self.tipo in ('vert', 'coral', 'foto') and not hasattr(self, 'foto'):
            self.abre()
        p = t / max(self.dur, .01)
        if self.tipo == 'titulo':
            return cartao_titulo(t)
        if self.tipo == 'foto':
            im = self.foto
            h, w = im.shape[:2]
            if w > h:                                            # deitada: preenche a tela e aproxima devagar
                return cobrir(im, 1.02 + .06 * p, .45)
            return moldura(im, 1.0 + .05 * p)                    # em pé: ao centro, laterais desfocadas
        fr = self.leitor.prox()
        if self.tipo == 'coral':                                 # já é deitado: tela cheia, aproximando devagar
            return cobrir(fr, 1.0 + .04 * p)
        return moldura(fr, 1.0 + .035 * p)                       # entradas (em pé): ao centro, empurrão lento

    def fecha(self):
        if self.leitor:
            self.leitor.fecha()


# ---------------------------------------------------------------- cartões
f_sc = fonte('Renatta Signature.ttf', 150)
f_ti = fonte('CormorantGaramond[wght].ttf', 150, [600])
f_pq = fonte('Montserrat[wght].ttf', 34, [600])
CULTO = cor(texto('Culto da', f_sc), CREME)
MEL = ouro(texto('MELHOR', f_ti, 10))
IDA = ouro(texto('IDADE', f_ti, 10))
DATA = cor(texto('19 DE DEZEMBRO DE 2026', f_pq, 8), CREME)
SETOR = cor(texto('IPDA  ·  SETORIAL NOVA CONTAGEM', f_pq, 8), CREME)
logo = np.asarray(Image.open(os.path.join(RAIZ, 'assets/logo-ipda-oficial.png')).convert('RGBA')).astype(np.float32) / 255
LOGO = cv2.resize(logo, (int(logo.shape[1] * 130 / logo.shape[0]), 130), interpolation=cv2.INTER_AREA)


def fio(larg, e):
    a = np.zeros((4, max(1, int(larg * e)), 4), np.float32)
    a[..., :3] = OURO_B
    a[..., 3] = .9
    return a


def bloco_titulo(img, t, y0, op=1.0):
    e1, e2, e3 = ease((t - .3) / 1.2), ease((t - 1.0) / 1.2), ease((t - 1.6) / 1.2)
    y = y0
    over(img, CULTO, (W - CULTO.shape[1]) // 2, y + int(20 * (1 - e1)), e1 * op)
    y += CULTO.shape[0] + 30
    over(img, MEL, (W - MEL.shape[1]) // 2, y + int(26 * (1 - e2)), e2 * op)
    y += MEL.shape[0] + 34
    over(img, IDA, (W - IDA.shape[1]) // 2, y + int(26 * (1 - e2)), e2 * op)
    y += IDA.shape[0] + 60
    fl = fio(320, e3)
    over(img, fl, (W - fl.shape[1]) // 2, y, op)
    return y + 40, e3


def cartao_titulo(t):
    img = FUNDO.copy() * ease(t / 1.0)
    y, e3 = bloco_titulo(img, t, 250)
    over(img, DATA, (W - DATA.shape[1]) // 2, y, e3)
    return img


def cartao_final(img, t):
    """por cima do plano geral do coral: escurece e entra o título + logo."""
    e = ease(t / 1.6)
    img = img * (1 - e) + FUNDO * e                        # o coral some quase todo: o título precisa ser lido
    y, e3 = bloco_titulo(img, t - .6, 150)
    over(img, LOGO, (W - LOGO.shape[1]) // 2, y + 10, ease((t - 2.2) / 1.0))
    over(img, SETOR, (W - SETOR.shape[1]) // 2, y + 160, ease((t - 2.4) / 1.0))
    return img


# ---------------------------------------------------------------- render
SEG = []
t0 = 0.0
for tipo, src, ini, dur in ROT:
    s = Segmento(tipo, src, ini, dur)
    s.t0 = t0
    SEG.append(s)
    t0 += dur
assert abs(t0 - T_TOTAL) < 1e-3, (t0, T_TOTAL)
T_FINAL = SEG[-1].t0 + 1.6                                   # cartão final começa 1,6 s depois do plano geral


def render(n_ini=0, n_fim=None, so=None):
    n_tot = int(round(T_TOTAL * FPS))
    n_fim = n_tot if n_fim is None else n_fim
    enc = None
    if so is None:
        enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                                '-i', '-', *(['-i', MUSICA] if MUSICA else []), '-c:v', 'libx264', '-preset', 'medium',
                                '-b:v', '9M', '-maxrate', '12M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                                *(['-c:a', 'aac', '-b:a', '192k', '-shortest'] if MUSICA else []), '-movflags', '+faststart', SAIDA],
                               stdin=subprocess.PIPE)
    for n in range(n_ini, n_fim):
        t = n / FPS
        i = max(k for k, s in enumerate(SEG) if s.t0 <= t + 1e-9)
        s = SEG[i]
        img = s.quadro(t - s.t0)
        # dissolve: nos primeiros XF s de cada segmento mistura com o último quadro "vivo" do anterior (continua andando)
        if i > 0 and t - s.t0 < XF:
            a_ = ease((t - s.t0) / XF)
            ant = SEG[i - 1]
            img_ant = ant.quadro(t - ant.t0)
            img = img_ant * (1 - a_) + img * a_
        if i == len(SEG) - 1 and t >= T_FINAL:
            img = cartao_final(img, t - T_FINAL)
        img = grade(img)
        img = img * ease(min(t / .6, (T_TOTAL - t) / 1.2, 1.0)) if (t < .6 or t > T_TOTAL - 1.2) else img
        img = np.clip(img + GRAO[n % 6], 0, 1)
        if so is not None:
            Image.fromarray((img * 255).astype(np.uint8)).save(so)
            return
        enc.stdin.write((img * 255).astype(np.uint8).tobytes())
        for k in list(range(0, max(0, i - 1))):
            SEG[k].fecha()
        if n % (FPS * 5) == 0:
            print(f'{t:5.1f}s / {T_TOTAL:.1f}s', flush=True)
    enc.stdin.close()
    enc.wait()
    print('pronto', SAIDA)


if __name__ == '__main__':
    for s in SEG:
        print(f'{s.t0:6.2f}–{s.t0 + s.dur:6.2f}  {s.tipo:6s} {s.src or ""} @{s.ini}')
    if len(sys.argv) > 3 and sys.argv[-1].startswith('quadro:'):
        tq = float(sys.argv[-1].split(':')[1])
        n = int(tq * FPS)
        i = max(k for k, s in enumerate(SEG) if s.t0 <= tq + 1e-9)
        s = SEG[i]
        if s.tipo in ('vert', 'coral'):
            s.ini += tq - s.t0
            s.t0 = tq
        img = grade(s.quadro(tq - s.t0) if s.tipo != 'titulo' else cartao_titulo(tq))
        if i == len(SEG) - 1 and tq >= T_FINAL:
            img = grade(cartao_final(s.quadro(0), tq - T_FINAL))
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(SAIDA)
    else:
        render()
