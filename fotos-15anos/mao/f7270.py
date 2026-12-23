"""7270: a mesa inteira com o 15 aceso. O neon e a estrela junto com ela: ambiente mais baixo, luz nela, reflexo no piso."""
from mao import *
def edita(lado=0):
    s = Foto(7270, [.02,.06,.92,.96], lado)
    s.pinta(s.bola(.47,.3,.35,.2), .25); s.pinta(s.bola(.95,.4,.15,.4), -.5)
    s.pele(.1,.5,.3); s.pinta(s.bola(.49,.31,.14,.1), 1.15, (1.03,1,.96), 'f'); s.pinta(s.bola(.52,.45,.18,.14), .45, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.1,.4); s.cor(ev=.3, contraste=.04, quente=1.2, frio=.8, cx=.47, cy=.42, vinheta=.35)
    return s
