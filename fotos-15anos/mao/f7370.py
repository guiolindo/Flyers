"""7370: jardim aberto com a luminaria acesa na folhagem. A luz verde da planta e real: ela contorna o braco direito."""
from mao import *
def edita(lado=0):
    s = Foto(7370, [.25,.0,.783,1.], lado)
    s.fundo(9, ev=.45, cor=1.2, chao=[.55,.98])
    s.pinta(s.bola(.05,.3,.25,.25), -1.0); s.pinta(s.bola(1.,.8,.2,.2), -.6); s.pinta(s.bola(.75,.4,.2,.25), .2)
    s.ar(.755,.64,.12,.10,(1,.95,.6))
    s.pele(.13, .5, .6)
    s.pinta(s.bola(.49,.36,.13,.09), .1, (1.05,1,.94), 'f'); s.pinta(s.bola(.49,1.,.6,.12), -.35, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(.8,.62,1.1,(1,.95,.6))
    s.junta(.15,.45)
    s.flores([["IMG_7363.JPG",[340,50,620,340],1.5,0,1410,1560,20,1.0], ["IMG_7365.JPG",[1180,380,1530,700],1.6,130,1340,1730,23,1.1], ["IMG_7363.JPG",[1575,440,1800,660],1.3,40,1090,1800,20,0.95]])
    s.cor(ev=.05, contraste=.045, quente=1.5, cx=.49, cy=.42, vinheta=.25)
    return s
