"""7159: entrada no salao, vestido inteiro. Familia ao fundo fica em penumbra, sem sumir; vestido e o centro."""
from mao import *
def edita(lado=0):
    s = Foto(7159, [.12,.27,1.,.97], lado)
    s.pinta(s.bola(.1,.35,.25,.5), -.6); s.pinta(s.bola(.95,.35,.2,.3), -.7); 
    s.pele(.13,.5,.4); s.pinta(s.bola(.4,.14,.14,.1), .5, (1.03,1,.96), 'f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.1,.5); s.cor(ev=.22, contraste=.045, quente=1.2, frio=.8, cx=.42, cy=.45, vinheta=.35)
    return s
