"""Movimento dos 10 segundos e da virada, um quadro por vez (tudo e funcao do tempo).   uso: anim.py <pasta> <de> <ate> <fps> <amostras> <escala%>   (tempo em segundos que faltam; negativo = depois da meia-noite)"""
import sys, os, bpy, cena3d as c
E = lambda t, a, b: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(min(1, max(0, (t - a) / (b - a))))
def quadro(r):
    """r > 0: conta; r <= 0: 2026 sobe da agua e o 6 gira para 7"""
    if r > 0: p = .15 + .75 * ((10 - r) / 10) ** 1.15
    else: p = .90 + .10 * E(-r, 0, 2.5)
    def ex(ouro, p_):
        N0 = set(bpy.data.objects); a = -r
        if r > 0 or a < .8:
            n = max(1, -int(-r // 1)) if r > 0 else 1; f = n - r if r > 0 else 0; c.bloco(str(n), str(n - 1) if n > 1 else '', 180 * E(f, .60, 1.) if n > 1 else 0, 4.45, 1.0, ouro); c.relogio(p_, 60 - max(r, 0)); sk = -7.6 * E(a, 0, .8) if a > 0 else 0
            for o in set(bpy.data.objects) - N0:
                if o.parent is None: o.location.z += sk
        if a > .25:
            N1 = set(bpy.data.objects); al = 3.45; g = 180 * E(a, 1.45, 2.05)
            for k, (q, x) in enumerate(zip('2026', (-3.06, -1.02, 1.02, 3.06))): c.bloco(q, '7' if k == 3 else '', g if k == 3 else 0, al, 1.0, ouro, x)
            if a > 2.2: pass
            for o in set(bpy.data.objects) - N1:
                if o.parent is None: o.location.z += -4.2 * (1 - E(a, .25 + .07 * abs(o.location.x) / 2, 1.15 + .07 * abs(o.location.x) / 2))
    c.EXTRA = ex; return c.monta('@:@', p)
if __name__ == '__main__':
    P, a, b, fps, am, esc = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); n = round((a - b) * fps); os.makedirs(P, exist_ok=True)
    for i in range(n):
        f = f'{P}/{i:05d}.png'
        if not os.path.exists(f): c.render(quadro(a - (i + .5) / fps), f, am, esc)
    print('FIM')
