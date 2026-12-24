"""Clima de festa a noite (2a etapa): o olho vai para as pessoas. Referencia: casamento com flash direto (preto real, fundo caindo, pele quente com volume).
So luz e cor; nao muda forma de ninguem. Parede cai e esquenta, decoracao cai menos, chao cai nas pontas, pessoas ganham volume e brilho.
uso: clima.py <originais> <album> <mascaras> <pele> <saida> <lado|0> <ajustes.json|-> nomes...   ajustes por foto: parede, decor, volume, ev, corte[0..1]"""
import cv2, json, numpy as np, os, sys
from PIL import Image
from suave import abre
from vestido import corte
from visual import grava
PAD = dict(parede=-1.9, decor=.10, volume=1., ev=-.02, muro=1., teto=-.9, piso=-.25, convidado=-.30, danca=0, todos=1, perto=-.62, vale=None, fica=None, corte=None, raio=1.)
r_ = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def G(a, s):
    e = max(1, int(s / 5)); H, W = a.shape[:2]
    return cv2.GaussianBlur(a, (0, 0), max(s, .3)) if e == 1 else cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // e, H // e), interpolation=cv2.INTER_AREA), (0, 0), s / e), (W, H), interpolation=cv2.INTER_LINEAR)
lab = lambda x: cv2.cvtColor(x.astype(np.float32), cv2.COLOR_RGB2LAB)
def clima(v, m, pm, ce, **o):
    o = {**PAD, **o}; H, W = v.shape[:2]; k = max(H, W) / 1800; x = v.astype(np.float32) / 255; A = lab(x); L = A[..., 0]; c = np.hypot(A[..., 1], A[..., 2])
    m = cv2.ximgproc.guidedFilter(x, m, max(2, int(5 * k)), 1e-4).clip(0, 1); m = r_(m, .30, .97)
    if not o['danca']: gp = cv2.resize(ce[..., 1].astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); gp = r_(cv2.ximgproc.guidedFilter(x, gp, max(2, int(14 * k)), 2e-4).clip(0, 1), .35, .8); m = np.maximum(m, gp * (o['todos'])).astype(np.float32)
    # quem importa: rostos grandes + corpo -> poca de luz
    rosto = (pm[..., 1] > .5).astype(np.float32); n, l, s, q = cv2.connectedComponentsWithStats(rosto.astype(np.uint8)); alvo = np.zeros((H, W), np.float32); mx = s[1:, 4].max() if n > 1 else 0
    for i in range(1, n):
        if s[i, 4] < mx * (.62 if o['danca'] else .3): continue
        r = np.sqrt(s[i, 4]); cv2.ellipse(alvo, (int(q[i][0]), int(q[i][1] + r * 1.6)), (int(r * 2.4), int(r * 4.2)), 0, 0, 360, 1, -1)
    if o['danca']:                                                                                     # quem danca e o foco, mesmo de costas: o vestido dela tambem puxa a luz
        hv = np.degrees(np.arctan2(A[..., 2], A[..., 1])); ves = cv2.resize((r_(c, 18, 30) * (1 - r_(np.abs(hv + 8), 24, 36)) * r_(L, 38, 55) * m).astype(np.float32), (W // 6, H // 6), interpolation=cv2.INTER_AREA); ves = cv2.morphologyEx((ves > .4).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9))); nn, ll, ss, cc = cv2.connectedComponentsWithStats(ves)
        if nn > 1:
            j = 1 + int(ss[1:, 4].argmax()); x0, y0, w0, h0 = [int(t * 6) for t in ss[j, :4]]
            if w0 * h0 > .02 * H * W: cv2.ellipse(alvo, (x0 + w0 // 2, int(y0 + h0 * .30)), (int(w0 * .62), int(h0 * .85)), 0, 0, 360, 1, -1); mx = max(mx, 1)
    lado = max(H, W); poca = G(alvo, lado * .09 * o['raio']); poca = poca / max(poca.max(), 1e-3) if mx else np.ones((H, W), np.float32)
    # cenario.py diz o que e parede, pessoa, teto e piso; aqui so se acerta a borda e se tira o painel/baloes de dentro da parede
    qt = 3; wq, hq = W // qt, H // qt; pq = lambda a: cv2.resize(a.astype(np.float32), (wq, hq), interpolation=cv2.INTER_AREA); xq = pq(x); kq = k / qt; ce = cv2.resize(ce.astype(np.float32), (wq, hq), interpolation=cv2.INTER_LINEAR); mq = pq(m)
    Aq = lab(cv2.GaussianBlur(xq, (0, 0), 1.2 * kq)); cq = np.hypot(Aq[..., 1], Aq[..., 2]); forte = r_(cq, 17, 27) * (1 - r_(np.abs(np.degrees(np.arctan2(Aq[..., 2], Aq[..., 1])) - 6), 20, 34)); el = lambda r: cv2.getStructuringElement(2, (max(1, int(r * kq)) * 2 + 1,) * 2)
    forte = np.maximum(forte, G(cv2.morphologyEx((forte > .5).astype(np.uint8), cv2.MORPH_CLOSE, el(14)).astype(np.float32), 1.5 * kq)).astype(np.float32)                    # letreiro dourado e balao claro no meio do painel ficam com ele
    if o['danca']: forte = forte * (1 - r_(ce[..., 0], .35, .75)).astype(np.float32)                              # na pista nao ha painel: vermelho na parede e so luz da festa
    gente = np.maximum(ce[..., 1], mq); livre = np.clip(1 - 1.6 * gente, 0, 1) + 1e-3
    def atras(p): a = cv2.GaussianBlur(p * livre, (0, 0), 16 * kq) / cv2.GaussianBlur(livre, (0, 0), 16 * kq); t = r_(gente, .05, .5); return p * (1 - t) + a * t                 # o que ha atras de cada pessoa: evita anel claro no contorno
    fino = lambda p: cv2.ximgproc.guidedFilter(xq, p.astype(np.float32), max(2, int(9 * kq)), 6e-4).clip(0, 1)
    par, teto, piso = [atras(ce[..., t]) for t in (0, 2, 3)]; par = fino(par * (1 - forte)); teto, piso = fino(teto), fino(piso); fundo_g = r_(cv2.ximgproc.guidedFilter(xq, ce[..., 1], max(2, int(7 * kq)), 2e-4).clip(0, 1), .25, .75) * (1 - mq)
    up = lambda a: cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); par, teto, piso, fundo_g, forte = [up(a) for a in (r_(par, .1, .8), teto, piso, fundo_g, forte)]; par = par * (1 - fundo_g) * o['muro']
    for x0, y0, x1, y1 in o['vale'] or []: par[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1                 # canto de parede que a cor da luz da festa escondeu
    for fx, fy, rx in o['fica'] or []:                                                                              # balao claro ou transparente: continua aceso
        t_ = np.zeros((H, W), np.float32); cv2.circle(t_, (int(fx * W), int(fy * H)), int(rx * W), 1, -1); par = par * (1 - G(t_, 2.5 * k)); forte = np.maximum(forte, G(t_, 2.5 * k))
    # UM campo de luz para a foto toda: nasce em quem importa e cai com a distancia, igual para parede, piso, convidado e decoracao.
    # Encostada na pessoa a parede ainda recebe a mesma luz que ela; e isso que faz parecer o mesmo lugar (parede escurecida por igual parecia recorte colado).
    fonte = (m * r_(poca, .10, .35) > .5).astype(np.uint8) if mx else (m > .5).astype(np.uint8)
    if fonte.sum() < .01 * H * W: fonte = (poca > .5).astype(np.uint8)
    fq = cv2.resize(fonte.astype(np.float32), (W // 8, H // 8), interpolation=cv2.INTER_AREA); ys, xs = np.nonzero(fq > .5); w_ = fq[ys, xs]; mxx, myy = (xs * w_).sum() / w_.sum(), (ys * w_).sum() / w_.sum(); sx, sy = [max(float(np.sqrt((w_ * (t_ - c_) ** 2).sum() / w_.sum())), .07 * lado / 8) for t_, c_ in ((xs, mxx), (ys, myy))]
    gy, gx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); d_ = np.hypot((gx - mxx) / (sx * 1.9 + .10 * lado / 8), (gy - (myy - .25 * sy)) / (sy * 1.9 + .12 * lado / 8)); larga = r_(d_, .55, 2.1 * o['raio'])                                # elipse larga, nao segue o contorno de ninguem
    cai = cv2.resize(cv2.GaussianBlur(larga.astype(np.float32), (0, 0), .035 * lado / 8), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    peso = np.clip(par + .62 * piso + .85 * teto + .80 * fundo_g + .38 * np.clip(1 - par - teto - piso - fundo_g, 0, 1), 0, 1); peso = G(peso.astype(np.float32), 5 * k); muro_ = G((par * r_(G(L * (1 - m), 30 * k) / np.maximum(G(1 - m, 30 * k), .05), 30, 60)).astype(np.float32), 4 * k)
    q_ = (m[::6, ::6] < .1); clar = float(np.median(L[::6, ::6][q_])) if q_.sum() > 200 else 40.; fz = .18 + .82 * float(r_(clar, 9, 34)); muro_ = G(muro_, 10 * k)      # fundo que ja e escuro nao cai mais
    ev_f = fz * o['parede'] * cai * peso + o['perto'] * muro_; ev_p = fz * o['parede'] * cai * .45; ev = (ev_f * (1 - m) + ev_p * m).astype(np.float32)                 # a parede chega ate a borda da pessoa sem filete claro
    y = x ** 2.2 * (2 ** ev)[..., None]
    # tom unico para tudo: mesma curva, mesma sombra levemente quente, mesmo preto
    P = lab(y.clip(0, 1) ** (1 / 2.2)); N = P[..., 0]; pele = np.clip(np.maximum(pm[..., 0], pm[..., 1]), 0, 1); pl = G(pele, 4 * k); b1 = cv2.ximgproc.guidedFilter(N / 100, N / 100, int(40 * k), .012) * 100; b0 = G(N, 2.2 * k); N = N - (b0 - b1) * .35 * par - (N - b0) * .35 * par + np.clip(b0 - b1, -12, 12) * .20 * o['volume'] * (1 - par)
    t = N / 100; N = 100 * (t + .026 * np.sin((t - .5) * 2 * np.pi)); N = N - 2. * fz * (1 - r_(N, 5, 30)) * (1 - pl); esc = 1 - r_(N, 12, 55); cr = np.hypot(P[..., 1], P[..., 2]); neutro = (1 - r_(cr, 8, 20)) * (1 - .9 * r_(-P[..., 2], .5, 4)) * fz
    P[..., 1] += .9 * esc * neutro; P[..., 2] += (1.6 - .28 * np.maximum(P[..., 2], 0)) * esc * neutro + .8 * neutro * r_(N, 40, 80); g = 1 + .05 * r_(cr, 10, 22) * (1 - r_(cr, 45, 70)) * (1 - pl); P[..., 1] *= g; P[..., 2] *= g; P[..., 0] = np.clip(N, 0, 100)
    return (cv2.cvtColor(P.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1) * 255 + .5).astype(np.uint8), m
if __name__ == '__main__':
    e, va, mm, pp, sd, lado, aj, *so = sys.argv[1:]; os.makedirs(sd, exist_ok=True); lado = int(lado); aj = json.load(open(aj)) if aj != '-' else {}
    for n in so:
        o, v = abre(f'{e}/{n}'), abre(f'{va}/{n}'); h, w = v.shape[:2]; x, y = corte(n, o, v); m = cv2.resize(np.asarray(Image.open(f'{mm}/{n[:-4]}.png').convert('L')), o.shape[1::-1])[y:y + h, x:x + w]; pm = cv2.resize(cv2.imread(f'{pp}/{n[:-4]}.png'), (w, h)); ce = np.load(f"{os.environ.get('CENA', '/tmp/claude-0/s/400216165702/ponte3/cena')}/{n[:-4]}.npy"); a = dict(aj.get(n[4:8], {})); a.setdefault('danca', int(n[:4] == 'DSCN' or 6985 <= int(n[4:8]) <= 7199))
        if lado: t = lado / max(h, w); q = (int(w * t), int(h * t)); v, m, pm = [cv2.resize(i, q, interpolation=cv2.INTER_AREA) for i in (v, m, pm)]
        r, mf = clima(v, m.astype(np.float32) / 255, pm.astype(np.float32) / 255, ce, **a)
        if a.get('corte'): c = a['corte']; H, W = r.shape[:2]; r = r[int(c[1] * H):int(c[3] * H), int(c[0] * W):int(c[2] * W)].copy()
        grava(r, f'{e}/{n}', f'{sd}/{n}')
        for q in (93, 91, 89):
            if os.path.getsize(f'{sd}/{n}') > 7.25e6: grava(r, f'{e}/{n}', f'{sd}/{n}', q)   # limite de envio do Drive
        print(n, r.shape, flush=True)
