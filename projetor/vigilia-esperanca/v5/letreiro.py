"""Letreiro v5, a partir das referencias "Vigilia do Sobrenatural" (ref-7) e "Culto RGNR" (ref-3): corpo pesado e reto, com letras trocadas por
desenho caligrafico que fura a linha, "da" miudo, duas cores chapadas e papel gasto. O acento do I e a chama.   uso: letreiro.py -> letras.png, letras_luz.png, m.json"""
import json, subprocess, numpy as np, cv2, os
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
ft = dict(A=TTFont('Anton-Regular.ttf'), P=instancer.instantiateVariableFont(TTFont('PlayfairDisplay-Italic.ttf'), {'wght': 900})); 
def g(f, c): GS = ft[f].getGlyphSet(); n = ft[f].getBestCmap()[ord(c)]; b = BoundsPen(GS); GS[n].draw(b); return GS, n, b.bounds
CREME, LAR = '#FFF1DC', '#FF9A1F'
def linha(L, H, x0, base, gap):
    """L: (fonte, letra, altura relativa, desce relativo, ajuste de espaco, esticar x)"""
    x, o = x0, []
    for f, c, h, dy, k, sx in L:
        GS, n, (a, b, d, e) = g(f, c); capn = g(f, 'H')[2][3] if c.isupper() else (e - b); s = H * h / capn; y0 = base + dy * H + (0 if c.isupper() else b * s); x += k * H; p = SVGPathPen(GS); GS[n].draw(TransformPen(p, (s * sx, 0, 0, -s, x - a * s * sx, y0))); o.append((c, x, (d - a) * s * sx, p.getCommands())); x += (d - a) * s * sx + gap * H
    return o, x - gap * H
def cabe(L, x0, x1, base, gap):
    H = 100.
    for _ in range(4): _, e = linha(L, H, x0, base, gap); H *= (x1 - x0) / (e - x0)
    return linha(L, H, x0, base, gap)[0], H
ESP = [('A', 'E', 1, 0, 0, .95), ('P', 'S', 1.25, .135, -.055, .80), ('A', 'P', 1, 0, -.045, .95), ('A', 'E', 1, 0, 0, .95), ('A', 'R', 1, 0, 0, .95), ('P', 'a', 1.12, .06, -.005, .78), ('A', 'N', 1, 0, -.012, .95), ('A', 'Ç', 1, 0, 0, .95), ('A', 'A', 1, 0, -.01, .95)]
VIG = [('P', 'V', 1.15, .03, 0, .92), ('A', 'I', 1, 0, -.09, 1.06), ('A', 'G', 1, 0, 0, 1.06), ('A', '|', 1, 0, 0, 1), ('A', 'L', 1, 0, 0, 1.06), ('A', 'I', 1, 0, 0, 1.06), ('P', 'a', 1.12, .055, .01, .88)]
X0, X1, BE = 226, 1694, 806; E, HE = cabe(ESP, X0, X1, BE, .035); HV, BV = HE * .60, BE - HE - 70
VIG[3] = ('A', 'I', 1, 0, .035, 1.22); VIG[4] = ('A', 'L', 1, 0, .035, 1.06); V, fim = linha(VIG, HV, 0, BV, .05); DA = linha([('A', 'D', .40, 0, 0, 1.1), ('A', 'A', .40, 0, 0, 1.1)], HV, fim + .20 * HV, BV, .03); larg = DA[1]; off = (X0 + X1) / 2 - larg / 2
_, vx, vw, _ = V[3]; cx = vx + vw / 2 + off; tv = BV - HV; a, b = vx + off, vx + vw + off
import sys; SV = 'sem-vela' in sys.argv
vela = f'M{a} {BV}V{tv}H{b}V{BV}Z' if SV else f'M{a} {BV}V{tv + 3}Q{cx} {tv + 14} {b} {tv + 3}V{BV}Z'
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width=1920 height=1080><g transform="translate({off} 0)" fill="{CREME}">' + ''.join(f'<path d="{p}"/>' for i, (_, _, _, p) in enumerate(V) if i != 3) + '</g>' + f'<path d="{vela}" fill="{CREME}"/><g transform="translate({off} 0)" fill="{LAR}">' + ''.join(f'<path d="{q[3]}"/>' for q in DA[0]) + '</g>' + f'<g fill="{LAR}">' + ''.join(f'<path d="{q[3]}"/>' for q in E) + '</g></svg>'
open('letras.html', 'w').write('<body style="margin:0;background:transparent">' + svg)
subprocess.run(['node', '-e', "const{chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1920,height:1080}});await p.goto('file://'+process.cwd()+'/letras.html');await p.screenshot({path:'letras_cru.png',omitBackground:true});await b.close()})()"], check=True)
I = cv2.imread('letras_cru.png', -1).astype(np.float32); W, H = 1920, 1080; r = np.random.default_rng(11); n = lambda s: (lambda z: z / z.std())(cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), s))
gasto = np.clip(n(26) * .5 + n(7) * .45 + n(2) * .5 - .75, 0, 1.6) * np.clip(.35 + n(.7) * .6, 0, 1); pap = 1 - .20 * np.clip(gasto, 0, 1) + n(.6) * .012   # papel gasto: manchas miudas, so tom, sem furar a letra
yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx - cx, yy - tv + 70); w = np.exp(-np.clip(yy - tv, 0, None) / 40) * (np.abs(xx - cx) < vw / 2 + 1) * (yy < BV)
# ouro folheado em ESPERANCA (como no Gratidao) e quina acesa do lado da chama
al = I[..., 3] / 255; ESPm = (yy > BE - HE * 1.20) & (I[..., 0] < 120); v = np.clip((yy - (BE - HE)) / HE, 0, 1); pts = [0, .22, .50, .60, .78, 1]; ouro = np.dstack([np.interp(v, pts, c) for c in ([112, 62, 22, 32, 74, 26], [214, 180, 132, 142, 188, 136], [255, 252, 228, 236, 254, 232])]) * (1 + n(.6) * .035)[..., None]
hb = cv2.GaussianBlur(al.astype(np.float32), (0, 0), 2.2); gx, gy = cv2.Sobel(hb, 5, 1, 0), cv2.Sobel(hb, 5, 0, 1); lx, ly = cx - xx, tv - 70 - yy; ln_ = np.hypot(lx, ly) + 1; q = -(gx * lx + gy * ly) / ln_; quina = np.clip(q, 0, None) * 1.0; tras = np.clip(-q, 0, None)
if SV: w = w * 0
def salva(nm, k):
    f = (.95 + k * np.exp(-(d / 620) ** 1.4)) * pap; o = np.where(ESPm[..., None], ouro, I[..., :3]) * f[..., None]; o = o * (1 - .34 * np.clip(tras, 0, 1))[..., None]; o = o + (quina * (.35 + .75 * np.exp(-d / 700)) * (.8 + 2 * k))[..., None] * np.float32([120, 200, 255]) * .75; o = o * (1 - .6 * w[..., None]) + .6 * w[..., None] * np.float32([92, 176, 255]); cv2.imwrite(nm, np.dstack([np.clip(o, 0, 255), I[..., 3]]).round().astype(np.uint8))
salva('letras_sv.png' if SV else 'letras.png', .10 if SV else .03)
if not SV: salva('letras_luz.png', .24); json.dump(dict(cx=float(cx), tV=float(tv), bV=float(BV), bE=BE), open('m.json', 'w'))
os.remove('letras_cru.png'); os.remove('letras.html'); print(HE, HV, cx, tv)
