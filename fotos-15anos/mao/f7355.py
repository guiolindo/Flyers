"""7355: busto com o agave atras. O canto claro da esquerda (luminaria, cadeiras) some no escuro; a folha grande da direita vira moldura."""
from mao import *
def edita(lado=0):
    s = Foto(7355, [0,0,1,1], lado)
    s.fundo(9, ev=.05, cor=1.2)
    s.pinta(s.bola(.05,.14,.24,.36), -3.2); s.pinta(s.bola(.08,.75,.25,.4), -.9); s.pinta(s.bola(.8,.45,.2,.4), .2, (.95,1.03,1)); s.pinta(s.bola(.8,1.,.3,.2), -.6)
    s.pele(.13, .5, .6)
    s.pinta(s.bola(.49,.36,.13,.2), .15, (1.03,1.01,.93), 'f'); s.pinta(s.bola(.5,1.0,.4,.3), -.35, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(1.1,.1,.6,(.8,1,.9))
    s.junta(.12,.4)
    s.flores([["IMG_7363.JPG",[340,50,620,340],1.6,30,40,1010,20,1.0], ["IMG_7365.JPG",[1180,380,1530,700],1.5,-20,150,1150,22,1.15], ["IMG_7363.JPG",[1575,440,1800,660],1.5,60,400,1240,20,1.0]])
    s.cor(ev=-.02, contraste=.045, quente=1.5, cx=.5, cy=.42, vinheta=.25)
    return s
