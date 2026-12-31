"""acabamento 2D sobre o quadro do Blender: brilho optico leve, borda irregular ate o preto (opcional) e logo da igreja.   uso: acab.py <entrada> <saida> <borda 0..1> <logo 0..1>"""
import sys, os, numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); f32 = np.float32; W, H = 1920, 1080; yy, xx = np.mgrid[0:H, 0:W].astype(f32)
def _ru(g, s, k): z = cv2.resize(cv2.GaussianBlur(np.random.default_rng(k).normal(0, 1, (H // g + 2, W // g + 2)).astype(f32), (0, 0), s), (W, H), interpolation=cv2.INTER_CUBIC); return z / z.std()
_n = np.clip(_ru(24, 7, 31), -2, 2) / 2 + .45 * np.clip(_ru(16, 3.4, 32), -2, 2) / 2; _d = (np.abs((xx - 960) / 945) ** 2.8 + np.abs((yy - 540) / 548) ** 2.8) ** (1 / 2.8) * (1 + .10 * _n); _u = np.clip((1 - _d) / .34, 0, 1); MASC = (_u * _u * (3 - 2 * _u))[..., None]
MASC = MASC * np.clip(np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))[..., None] / 40, 0, 1)
_l = cv2.imread(AQ + '/../../../assets/logo-ipda-oficial.png', -1); _k = min(120 / _l.shape[1], 112 / _l.shape[0]); _l = cv2.resize(_l, (round(_l.shape[1] * _k), round(_l.shape[0] * _k)), interpolation=cv2.INTER_AREA).astype(f32) / 255
def acaba(a, borda=0., logo=1.):
    o = (cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC) if a.shape[1] != W else a).astype(f32) / 255; l = o ** 2.2; q = cv2.resize(np.clip(l - .50, 0, None), (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(q, (0, 0), 5) * .30 + cv2.GaussianBlur(q, (0, 0), 22) * .30; l = l + cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR); o = np.clip(l, 0, 1) ** (1 / 2.2)
    o = o * (1 - borda + borda * MASC)
    if logo > 0: y, x = 1080 - 26 - _l.shape[0], 960 - _l.shape[1] // 2; al = _l[..., 3:] * logo; r = o[y:y + _l.shape[0], x:x + _l.shape[1]]; r[:] = r * (1 - al) + _l[..., :3] * al
    return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == '__main__': cv2.imwrite(sys.argv[2], acaba(cv2.imread(sys.argv[1]), float(sys.argv[3]), float(sys.argv[4])))
