"""7335: dancando de lado, com o nome e o 15. DJ e caixa de som quase apagados para sobrar ela e o painel."""
from mao import *
def edita(lado=0):
    s = Foto(7335, [.26,.05,1.,.79], lado)
    s.fundo(3, ev=-.3, cor=1.2)
    s.pinta(s.area([[0,0],[.2,0],[.3,1],[0,1]],40), -1.3); s.pinta(s.bola(.4,.45,.35,.4), .2)
    s.pele(.13,.5,.5); s.pinta(s.bola(.3,.55,.13,.2), .4, (1.03,1,.96), 'f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(1,.4,.5,(1,.8,.85)); s.junta(.15,.5); s.cor(ev=.2, contraste=.045, quente=1.2, frio=.6, cx=.42, cy=.5, vinheta=.3)
    return s
