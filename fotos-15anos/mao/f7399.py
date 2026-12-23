"""7399: corpo inteiro no deck. Escultura dourada e grade ficam como moldura, ceu azul-noite, cidade acesa ao fundo."""
from mao import *
def edita(lado=0):
    s = Foto(7399, [.03,.2,1.,1.], lado)
    s.fundo(5, ev=.55, cor=1.15, chao=[.72,.97])
    s.pinta(s.bola(.5,.02,1.2,.16), .7, (.7,.92,1.4)); s.pinta(s.bola(.4,.17,1.,.03), .7); s.pinta(s.bola(.03,.41,.1,.05), -1.0); s.pinta(s.bola(.05,.75,.2,.15), -.3)
    s.ar(.03,.41,.08,.07,(1,.85,.5)); s.ar(.69,.22,.05,.05,(1,.97,.85))
    s.pele(.11, .5, .5)
    s.pinta(s.bola(.52,.21,.12,.08), .35, (1.04,1,.95), 'f'); s.pinta(s.bola(.55,.97,.3,.1), -.3, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(0,.4,.9,(1,.85,.55))
    s.junta(.12,.5); s.cor(ev=.1, contraste=.04, quente=1.3, frio=1.2, cx=.52, cy=.4, vinheta=.25)
    return s
