"""7334: a danca inclinada. Mantem a camera torta, que e a graca da foto; crianca cortada pela metade e parede saem do foco."""
from mao import *
def edita(lado=0):
    s = Foto(7334, [0,0,.86,.86], lado)
    s.fundo(3, ev=-.3, cor=1.2)
    s.pinta(s.bola(.6,.4,.3,.35), .3)
    s.pinta(s.area([[.93,0],[1,0],[1,1],[.66,1],[.86,.5]],14), -.7); s.pinta(s.bola(0,.05,.1,.2), -.6)
    s.pele(.13,.5,.5); s.pinta(s.bola(.69,.42,.13,.17), .3, (1.03,1,.96), 'f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.15,.5); s.cor(ev=.2, contraste=.045, quente=1.2, frio=.5, cx=.62, cy=.45, vinheta=.35)
    return s
