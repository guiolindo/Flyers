"""Efeitos sonoros do "O que levar no Camp", sintetizados (nada de banco de som) e postos nos tempos do levar2.py:
whoosh em cada corte, 'pop' quando o nome do item entra, baque quando o objeto bate na mesa, subida + impacto no logo
(no drop), rebobinar + bipe de REC nos erros de gravação.
Os tempos vêm do próprio levar2.py (SEG, T_LOGO, T_ERR), então editar o vídeo já move os sons junto.
"""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
RNG = np.random.default_rng(3)


def _env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)


def _bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x)


def whoosh(dur=.32):
    """ar passando: ruído com filtro varrendo de grave para agudo, crescendo até o corte."""
    n = int(dur * SR)
    x = RNG.standard_normal(n)
    out = np.zeros(n)
    blocos = 16
    for i in range(blocos):
        a, b = i * n // blocos, (i + 1) * n // blocos
        f = 300 * (12 ** (i / blocos))
        out[a:b] = _bp(x[max(0, a - 2000):b], f, min(f * 2.2, 18000))[-(b - a):]
    e = (np.linspace(0, 1, n) ** 2.2) * np.r_[np.ones(n - 800), np.linspace(1, 0, 800)]
    return out * e / (np.abs(out).max() + 1e-9)


def pop():
    """'pop' do texto entrando: bolha curta descendo de tom."""
    n = int(.07 * SR)
    t = np.arange(n) / SR
    f = 1400 * np.exp(-t * 18) + 500
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, .002, .02)


def baque():
    """objeto batendo na mesa: grave curto + estalo."""
    n = int(.28 * SR)
    t = np.arange(n) / SR
    corpo = np.sin(2 * np.pi * (110 * np.exp(-t * 9) + 48) * t) * _env(n, .003, .09)
    estalo = _bp(RNG.standard_normal(n), 1500, 6000) * _env(n, .001, .012) * .5
    return corpo + estalo


def subida(dur):
    """riser antes do drop: ruído abrindo e subindo."""
    n = int(dur * SR)
    x = RNG.standard_normal(n)
    out = np.zeros(n)
    blocos = 24
    for i in range(blocos):
        a, b = i * n // blocos, (i + 1) * n // blocos
        f = 400 * (20 ** (i / blocos))
        out[a:b] = _bp(x[max(0, a - 2000):b], f, min(f * 1.8, 19000))[-(b - a):]
    return out * np.linspace(0, 1, n) ** 3 / (np.abs(out).max() + 1e-9)


def impacto():
    """impacto do logo: sub grave caindo + corpo de ruído."""
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (70 * np.exp(-t * 3) + 35) * t) * _env(n, .004, .45)
    ruido = sosfilt(butter(2, 900, 'lowpass', fs=SR, output='sos'), RNG.standard_normal(n)) * _env(n, .002, .12)
    return sub + ruido * .8


def rebobinar(dur=.38):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 180 + 2200 * (t / dur) ** 1.5                   # tom subindo rápido, com 'chiado' de fita
    tom = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .25
    chiado = _bp(RNG.standard_normal(n), 2000, 9000) * .5
    x = (tom + chiado) * (0.3 + 0.7 * np.abs(np.sin(t * 60)))
    return _bp(x, 200, 9000) * np.r_[np.linspace(0, 1, 600), np.ones(n - 1200), np.linspace(1, 0, 600)]


def bipe():
    n = int(.12 * SR)
    return np.sin(2 * np.pi * 1000 * np.arange(n) / SR) * np.r_[np.linspace(0, 1, 100), np.ones(n - 300), np.linspace(1, 0, 200)]


def faixa(V, dur):
    """monta a trilha de efeitos (mono) com os tempos do levar2 (módulo V)."""
    y = np.zeros(int(dur * SR) + SR)

    def por(sinal, t, g):
        i = int(t * SR)
        if i < 0:
            sinal, i = sinal[-i:], 0
        y[i:i + len(sinal)] += sinal[:len(y) - i] * g

    for s in V.SEG[1:]:                                   # whoosh terminando no corte
        w = whoosh()
        por(w, s[0] - len(w) / SR + .02, .60)
    por(pop(), .15, .36)                                   # abertura: O QUE LEVAR / NO CAMP
    por(pop(), .40, .36)
    for i, s in enumerate(V.SEG):
        if s[4]:
            por(pop(), s[0] + .04, .38)                    # nome do item entra
        fim = V.SEG[i + 1][0] if i + 1 < len(V.SEG) else V.T_LOGO
        for g in s[3]:                                     # objeto bate na mesa
            tg = s[0] + (g - s[2])
            if s[0] + .05 < tg < fim - .05:
                por(baque(), tg, .32)
    por(pop(), V.SEG[-1][0] + .06, .38)                    # TE ESPERAMOS!
    r = subida(4 * V.BP)                                   # 1 compasso subindo até o drop
    por(r, V.T_LOGO - len(r) / SR, .35)
    por(impacto(), V.T_LOGO, 1.0)                          # logo no drop
    rb = rebobinar()
    por(rb, V.T_ERR - len(rb) / SR, .30)                   # rebobina para os erros
    por(bipe(), V.T_ERR + .06, .14)                        # REC
    return y[:int(dur * SR)]
