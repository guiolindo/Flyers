"""7393: no deck, bracos abertos. A cerca esta no plano dela: fica nitida. As luminarias sao da cena; ceu ganha azul de noite."""
from mao import *
def edita(lado=0):
    s = Foto(7393, [0,0,1,1], lado)
    s.fundo(2.2, ev=.35, cor=1.1)
    s.pinta(s.bola(.5,.1,.8,.18), .15, (.75,.95,1.35)); s.pinta(s.bola(.04,.5,.07,.1), -.9); s.pinta(s.bola(.85,.5,.07,.1), -.9); s.pinta(s.bola(.1,.92,.18,.2), -.6)
    s.ar(.04,.49,.09,.07,(1,.85,.5)); s.ar(.85,.49,.09,.07,(1,.85,.5))
    s.pele(.075, .5, .5)
    s.pinta(s.bola(.49,.2,.08,.1), .35, (1.04,1,.95), 'f'); s.pinta(s.bola(.49,1.02,.2,.15), -.4, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(.85,.5,.8,(1,.85,.55))
    s.junta(.1,.5); s.cor(ev=.1, contraste=.04, quente=1.3, frio=1.2, cx=.49, cy=.42, vinheta=.25)
    return s
