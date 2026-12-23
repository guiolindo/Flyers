"""7369: de frente, expressao calma. Flores atras em arco, folhas secas da direita apagadas, flores da frente fecham os cantos."""
from mao import *
def edita(lado=0):
    s = Foto(7369, [0,0,1,1], lado)
    s.fundo(8, ev=.12, cor=1.25)
    s.pinta(s.bola(.88,.2,.18,.35), -1.0); s.pinta(s.bola(.03,.75,.1,.3), -.5); s.pinta(s.bola(.25,.17,.2,.2), .2)
    s.pele(.17, .5, .6)
    s.pinta(s.bola(.52,.42,.15,.24), .15, (1.03,1,.96), 'f'); s.pinta(s.bola(.55,1.06,.5,.25), -.45, alvo='f')
    s.detalhe(1-s.pele_(), .2, .35); s.contorno(0,.1,.6,(1,.85,.8))
    s.junta(.12,.35)
    s.flores([["IMG_7363.JPG",[1575,440,1800,660],1.7,200,20,790,20,0.95], ["IMG_7365.JPG",[1180,380,1530,700],2.0,70,60,1020,26,1.1]])
    s.cor(ev=.05, contraste=.045, quente=1.3, cx=.52, cy=.42, vinheta=.28)
    return s
