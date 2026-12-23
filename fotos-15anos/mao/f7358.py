"""7358: gesto de paz nos vasos. Luz do fundo atras dela, cantos fechados; a mao fica clara porque e parte da pose."""
from mao import *
def edita(lado=0):
    s = Foto(7358, [0,0,1,1], lado)
    s.fundo(15, ev=-.5, cor=1.05)
    s.pinta(s.bola(.58,.08,.1,.16), -.8); s.pinta(s.bola(.95,.12,.08,.25), -1.0); s.pinta(s.bola(.97,.82,.07,.2), -.7); s.pinta(s.bola(.05,.5,.14,.5), -.5); s.pinta(s.bola(.3,.55,.2,.3), .25, (1.08,1,.85))
    s.pele(.13, .5, .55)
    s.pinta(s.bola(.52,.42,.13,.18), .2, alvo='f'); s.pinta(s.bola(.32,.47,.09,.12), .08, alvo='f'); s.pinta(s.bola(.52,1.02,.4,.28), -.4, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(0,.4,.9,(1,.8,.5))
    s.junta(.2,.4); s.cor(ev=.05, contraste=.04, quente=1.2, frio=.6, cx=.48, cy=.45, vinheta=.3)
    return s
