"""De 10:00 a 0:11, no mesmo relogio da virada: aro gigante atras, girando um dente por segundo.   uso: minutos.py quadro <falta> <png> ..."""
import sys; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np, cv2, virada as v
p, cena, G, SU, f32 = v.p, v.cena, v.G, v.SU, np.float32; W, H = 1920, 1080; LA = cena.logo()[..., None]; S = v.S
CO = np.clip(np.maximum(v.anel(v.R + 9, 6), v.anel(v.R + 78, 3)), 0, 1); _fx = np.clip((np.abs(v.xx - 960) - 0) / 1, 0, 1); BASE = np.clip((985 - v.yy) / 130, 0, 1)
_cache, _fixo, _aro = {}, {}, {}
def recorte(M): y, x = np.where(M > .003); return slice(max(y.min() - 2, 0), y.max() + 3), slice(max(x.min() - 2, 0), x.max() + 3)
def _num(s):
    """o digital so muda uma vez por segundo: guarda mascara, sombra e relevo"""
    if s not in _cache:
        _cache.clear(); m = p.relogio_digital(s // 60, s % 60)
        if s < 600: x0 = int(960 - (4 * p.CEL + 2 * p.GAP + p.PX) / 2); m[:, :x0 + p.CEL + 4] = 0; m = np.roll(m, -(p.CEL + p.GAP) // 2, 1)
        _cache[s] = (m, np.clip(G(m, 24) * 1.45, 0, 1), p.relevo(m, p.BISEL))
    return _cache[s]
def fixo(k, M):
    """pecas em creme, paradas: calculadas uma vez"""
    if k not in _fixo: a = p.TEMPO; p.TEMPO = 0.; c = p.material(M, 'creme'); p.TEMPO = a; _fixo[k] = (M[..., None], c, G(c * M[..., None], 12) * .5 + G(c * M[..., None], 40) * .7)
    return _fixo[k]
def aro(pas):
    if pas not in _aro: _aro.clear(); dt = v.dentes(v.R + 84, v.R + 104, 60, pas * 6, .52); ro = np.maximum(CO, dt); _aro[pas] = (ro[..., None], p.relevo(ro, p.BISEL), v.dentes(v.R + 34, v.R + 52, 240, -pas * 9, .22)[..., None] * f32([.30, .235, .165]))
    return _aro[pas]
def tela(r):
    s = int(np.ceil(r)); f = s - r; prog = float(np.clip(1 - r / 600, 0, 1)); t = (-r) % 24; p.TEMPO = -r * .055 - .22 * float(np.exp(-f * 4)); pu = float(np.exp(-f * 5) * S(f, 0, .05))
    o = cena.fundo(t, .80 + .2 * prog + .10 * pu, .04 + .58 * prog ** 1.2) * (1 - LA) + cena.LOGO; seg = 60 - (s % 60 or 60)
    pas = float(seg + S(f, 0, .14)); k = (BASE * .62)[..., None]; ro, rel, fin = aro(pas); c = p.material(ro[..., 0], 'ouro', rel=rel); q = o * (1 - ro) + c * ro + fin; g = pas * 6.; dg = (g - v.ANG) % 360; ac = np.exp(-((v.RAD - v.R - 24) / 2.2) ** 2) * np.where(v.ANG <= g, .30 + 1.6 * np.exp(-dg / 40.), 0.); q = q + ac[..., None] * v.OURO; o = o * (1 - k * (1 - LA)) + q * k * (1 - LA)
    m, sm, rel = _num(s); dx = -(p.CEL + p.GAP) / 2 if s < 600 else 0; o = o * (1 - .80 * sm)[..., None]; M = m[..., None]; c = p.material(m, 'ouro', 0, 1, 1.05, rel) * M; e, ce, be = fixo(('e', dx), np.maximum(p.estrelinha(960 + dx, p.BD - p.HD * .70, 32, 8), p.estrelinha(960 + dx, p.BD - p.HD * .28, 32, 8)))
    o = o * (1 - e) + ce * e * 1.1 + be * (.5 + .8 * pu); o = o * (1 - M) + c * (1 + .16 * pu) + G(c, 30) * f32([1, .7, .36]) * (.10 + .30 * pu) * (1 - .9 * M); tx, ct, _ = fixo('tx', np.maximum(p.FALTAM, p.PARA)); o = o * (1 - tx) + ct * tx
    o = cena.estrela(o, t, 1 + .10 * pu); return cena.fecha(v.tom(o))
if __name__ == '__main__':
    for a, n in zip(ARG[1::2], ARG[2::2]): cv2.imwrite(n, tela(float(a))[..., ::-1])
