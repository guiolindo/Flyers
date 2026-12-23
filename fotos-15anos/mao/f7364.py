"""7364: primaveras, cabeca inclinada. O muro cinza da direita apaga; flor grande da direita vira ponto de cor."""
from mao import *
def edita(lado=0):
    s = Foto(7364, [0,0,1,1], lado)
    s.fundo(8, ev=.15, cor=1.25)
    s.pinta(s.bola(.95,.65,.15,.5), -1.5); s.pinta(s.bola(.68,.47,.09,.14), .25); s.pinta(s.bola(.06,.3,.12,.2), .15); s.pinta(s.bola(.5,.05,.2,.12), -.4)
    s.pele(.15, .5, .5)
    s.pinta(s.bola(.43,.47,.14,.2), .3, (1.03,1,.96), 'f'); s.pinta(s.bola(.35,1.05,.45,.25), -.4, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(1,.2,.6,(1,.85,.8))
    s.junta(.12,.4)
    s.flores([["IMG_7363.JPG",[340,50,620,340],1.8,40,1770,900,20,1.0], ["IMG_7365.JPG",[1180,380,1530,700],1.9,120,1690,1120,25,1.1], ["IMG_7363.JPG",[1575,440,1800,660],1.6,-30,1400,1240,22,1.0]])
    s.cor(ev=.14, contraste=.045, quente=1.3, cx=.43, cy=.5, vinheta=.25)
    return s
