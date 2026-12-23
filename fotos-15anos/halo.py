"""Sinuca: a parede trocada ficava escura/borrada em volta do cabelo e do vestido (o alisamento puxou o escuro da pessoa).
Refaz so essa faixa: parede limpa vinda de longe da pessoa + borda nitida da foto original. Pessoa nao muda. 7385 e 7387 ficam fora: la o interruptor voltava.  uso: python3 halo.py entrada saida"""
import cv2, numpy as np, sys, os
from PIL import Image
from visual import grava
P = '/tmp/claude-0/s/400216165702/ponte3/'; M = '/tmp/claude-0/s/400216165702/scratchpad/mt/'
CORTE = {'7381': [.155, .02, .855, .72], '7382': [0, .03, .97, 1.], '7385': [.1, 0, .9, .8], '7387': [.02, 0, .85, .83], '7390': [.08, 0, .92, .84]}
PAREDE = {'7381': [[0, 0], [1, 0], [1, .855], [.81, .742], [.12, .775], [0, .86]], '7382': [[0, 0], [.83, 0], [.83, .55], [.72, .475], [.62, .43], [.09, .445], [0, .49]],
          '7385': [[.385, 0], [1, 0], [1, .595], [.66, .6], [.5, .8], [.42, .84], [.385, .3]], '7387': [[.245, 0], [1, 0], [1, .315], [.47, .34], [.385, .46], [.3, .44], [.245, .39]], '7390': [[0, 0], [1, 0], [1, .905], [.12, .905], [0, .98]]}
SO = {'7382': [[.42, .02], [.605, .02], [.605, .25], [.57, .275], [.42, .285]]}      # nesta, so o cabelo: a saia escura e as marcas da parede ja estavam certas
r_ = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
def G(a, s):
    e = max(1, int(s / 5)); H, W = a.shape[:2]
    return cv2.GaussianBlur(a, (0, 0), s) if e == 1 else cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // e, H // e), interpolation=cv2.INTER_AREA), (0, 0), s / e), (W, H), interpolation=cv2.INTER_LINEAR)
def enche(v, w, ss):                                 # preenche atras da pessoa a partir da parede livre, do perto para o longe
    r = None
    for s in ss[::-1]:
        n = G(w, s); q = G(v * w, s) / np.maximum(n, 1e-5); r = q if r is None else r + (q - r) * r_(n, .02, .3)
    return r
def limpa(n, v):
    H, W = v.shape[:2]; k = max(H, W) / 1800; o = np.asarray(Image.open(f'{P}full/IMG_{n}.JPG').convert('RGB')); c = CORTE[n]; h0, w0 = o.shape[:2]
    o = o[int(c[1] * h0):int(c[3] * h0), int(c[0] * w0):int(c[2] * w0)]; assert o.shape == v.shape, (o.shape, v.shape); o = o.astype(np.float32) / 255
    a = cv2.resize(np.load(M + [f for f in os.listdir(M) if f.startswith(f'{n}_{W}x{H}_')][0]), (W, H), interpolation=cv2.INTER_LINEAR).clip(0, 1).astype(np.float32)
    z = np.zeros((H, W), np.uint8); cv2.fillPoly(z, [np.int32(np.array(PAREDE[n]) * [W, H])], 255); z = z.astype(np.float32) / 255
    ko = cv2.cvtColor(o, cv2.COLOR_RGB2LAB); kv = cv2.cvtColor(v, cv2.COLOR_RGB2LAB); lo = o.mean(2) ** 2.2
    longe = z * (G((a > .05).astype(np.float32), 14 * k) < .02) * (np.hypot(kv[..., 1], kv[..., 2]) < 6)          # parede certa, longe da pessoa
    po = enche(lo, longe, [10 * k, 25 * k, 70 * k, 220 * k]); pv = np.dstack([enche(v[..., i] ** 2.2, longe, [10 * k, 25 * k, 70 * k, 220 * k]) for i in range(3)])
    t = lo / np.maximum(po, 1e-4); livre = 1 - r_(a, .55, .95)                                                    # quanto de parede ha em cada pixel, medido na original
    cor = G(np.hypot(ko[..., 1] - enche(ko[..., 1], longe, [25 * k, 220 * k]), ko[..., 2] - enche(ko[..., 2], longe, [25 * k, 220 * k])), .8 * k)
    neutra = 1 - r_(cor, 9, 18) * (t > .45)                                                                       # brilho rosa do vestido e pele ficam como estao
    dentro = G((a > .9).astype(np.float32), 9 * k); cr = np.hypot(kv[..., 1], kv[..., 2]); cr = G(cr, 1.5 * k)
    cabelo = (1 - r_(G(t, 1.2 * k), .22, .45)) * (1 - r_(cr, 12, 20)) * (1 - r_(G(np.hypot(ko[..., 1], ko[..., 2]), 2 * k), 14, 22)) * (1 - r_(ko[..., 0], 38, 50))   # fio escuro e neutro: vem da original
    certo = (a > .99) & (cabelo > .9) & (dentro > .98); g = np.median(v[certo] ** 2.2) / max(np.median(o[certo] ** 2.2), 1e-5); fio = o ** 2.2 * np.clip(g, .3, 3)
    e = r_(t, .10, .92); e = (e * (1 + .5 * e * (1 - e)))[..., None]; novo = pv * e + fio * (1 - e) * (1 - r_(t, .5, .9))[..., None]
    faixa = G((a > .05).astype(np.float32), 16 * k); fora = r_(faixa, .0, .06) * livre * neutra; beira = cabelo * (1 - r_(dentro, .90, .995))
    w = (np.maximum(fora, beira) * cv2.GaussianBlur(z, (0, 0), 1.5 * k) * z)[..., None]
    if n in SO: q = np.zeros((H, W), np.uint8); cv2.fillPoly(q, [np.int32(np.array(SO[n]) * [W, H])], 255); w = w * G(q.astype(np.float32) / 255, 8 * k)[..., None]
    return (v ** 2.2 * (1 - w) + novo * w).clip(0, 1) ** (1 / 2.2), w
if __name__ == '__main__':
    e, s = sys.argv[1:3]; os.makedirs(s, exist_ok=True)
    for n in sys.argv[3:] or ('7381', '7382', '7390'):
        v = np.asarray(Image.open(f'{e}/IMG_{n}.JPG').convert('RGB')).astype(np.float32) / 255; r, w = limpa(n, v); q = 95
        grava((r * 255 + .5).astype(np.uint8), f'{P}full/IMG_{n}.JPG', f'{s}/IMG_{n}.JPG'); print(n, os.path.getsize(f'{s}/IMG_{n}.JPG'), float(w.mean()))
