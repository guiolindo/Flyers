"""7356: vasos de barro e luz quente. Fundo ambar bem macio, o vaso do topo e o da direita mais apagados para nao brigar com o rosto."""
from mao import *
def edita(lado=0):
    s = Foto(7356, [0,0,1,1], lado)
    s.fundo(15, ev=-.55, cor=1.05)
    s.pinta(s.bola(.42,.04,.09,.12), -.9); s.pinta(s.bola(.84,.1,.1,.2), -.9); s.pinta(s.bola(.86,.78,.12,.18), -.4); s.pinta(s.bola(.66,.45,.2,.3), .3, (1.08,1,.85))
    s.pele(.15, .5, .55)
    s.pinta(s.bola(.34,.3,.14,.2), .12, alvo='f'); s.pinta(s.bola(.3,1.02,.4,.3), -.4, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(1.,.3,1.0,(1,.8,.5))
    s.junta(.2,.4); s.cor(ev=.02, contraste=.04, quente=1.2, frio=.6, cx=.42, cy=.42, vinheta=.3)
    return s
