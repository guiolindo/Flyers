"""7375: sorriso aberto. Folhagem verde a direita iluminada, lampada quente a esquerda com ar em volta."""
from mao import *
def edita(lado=0):
    s = Foto(7375, [0,0,1,1], lado)
    s.fundo(9, ev=.55, cor=1.2)
    s.pinta(s.bola(.8,.4,.25,.4), .15); s.pinta(s.bola(.02,.2,.12,.4), -.4)
    s.ar(.065,.715,.10,.11,(1,.7,.35)); s.ar(.65,.94,.07,.06,(.95,1,.6))
    s.pele(.15, .5, .6)
    s.pinta(s.bola(.51,.32,.14,.2), .1, (1.04,1,.95), 'f'); s.pinta(s.bola(.5,1.04,.45,.25), -.4, alvo='f')
    s.detalhe(1-s.pele_(), .2, .35); s.contorno(0,.7,.4,(1,.75,.45))
    s.junta(.15,.4); s.cor(ev=.02, contraste=.045, quente=1.4, cx=.51, cy=.4, vinheta=.25)
    return s
