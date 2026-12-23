"""7271: busto com o painel. Corte tira a parede e o topo de bolo cortado; painel rosa com luz atras dela, baloes reais fechando o canto."""
from mao import *
def edita(lado=0):
    s = Foto(7271, [.04,0,.84,.8], lado)
    s.fundo(3.5, ev=-.35, cor=1.2)
    s.pinta(s.bola(.52,.35,.35,.45), .3); s.pinta(s.bola(1.,.5,.08,1.), -1.2)
    s.pele(.13,.5,.5); s.pinta(s.bola(.53,.52,.13,.18), .4, (1.03,1,.96), 'f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(0,.1,.5,(1,.85,.85)); s.junta(.15,.45)
    s.flores([["IMG_6742.JPG",[830,10,1350,530],0.8,180,1790,1130,22,1.5,'oval'], ["IMG_6739.JPG",[1240,366,1450,576],1.2,0,1560,1200,20,1.2,'oval']])
    s.cor(ev=.2, contraste=.045, quente=1.2, frio=.5, cx=.53, cy=.5, vinheta=.3)
    return s
