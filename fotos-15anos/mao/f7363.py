"""7363: primaveras. As flores de tras acendem, as folhas secas da direita somem, flores do proprio jardim desfocadas na frente."""
from mao import *
def edita(lado=0):
    s = Foto(7363, [0,0,1,1], lado)
    s.fundo(8, ev=.15, cor=1.25)
    s.pinta(s.bola(.02,.2,.07,.35), -1.2); s.pinta(s.bola(.78,.2,.18,.28), -.8); s.pinta(s.bola(.85,.82,.14,.25), -1.1); s.pinta(s.bola(.27,.2,.16,.2), .3); s.pinta(s.bola(.95,.45,.08,.14), .2)
    s.pele(.13, .5, .5)
    s.pinta(s.bola(.49,.42,.13,.18), .26, (1.03,1,.96), 'f'); s.pinta(s.bola(.5,1.02,.4,.28), -.4, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(0,.1,.6,(1,.85,.8))
    s.junta(.12,.4)
    s.flores([["IMG_7363.JPG",[1575,440,1800,660],1.7,-60,1790,890,20,1.0], ["IMG_7365.JPG",[1180,380,1530,700],1.7,30,1730,1110,24,1.1], ["IMG_7363.JPG",[340,50,620,340],1.5,120,1480,1240,22,1.0], ["IMG_7365.JPG",[1180,380,1530,700],1.3,160,40,1170,22,1.0], ["IMG_7363.JPG",[1575,440,1800,660],1.2,0,250,1250,20,0.95]])
    s.cor(ev=.1, contraste=.045, quente=1.3, cx=.49, cy=.45, vinheta=.25)
    return s
