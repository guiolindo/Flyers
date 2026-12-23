"""7367: corpo com a primavera inteira. Corte novo, mais aberto, para a copa florida virar um arco em volta dela; muro amarelo fora."""
from mao import *
def edita(lado=0):
    s = Foto(7367, [.16,.0,.693,1.], lado)
    s.fundo(7, ev=.5, cor=1.25)
    s.pinta(s.bola(.02,.2,.14,.6), -.9); s.pinta(s.bola(1.,.7,.2,.5), -1.3); s.pinta(s.bola(.45,.2,.35,.2), .25)
    s.pele(.12, .5, .5)
    s.pinta(s.bola(.46,.5,.16,.1), .5, (1.03,1,.96), 'f'); s.pinta(s.bola(.46,.7,.3,.2), .2, alvo='f'); s.pinta(s.bola(.48,.97,.4,.13), .75, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(.2,0,.6,(1,.85,.8))
    s.junta(.12,.45)
    s.flores([["IMG_7365.JPG",[1180,380,1530,700],1.5,20,60,1640,20,1.1], ["IMG_7363.JPG",[1575,440,1800,660],1.6,-40,1420,1730,22,1.0]])
    s.cor(ev=.2, contraste=.045, quente=1.3, cx=.46, cy=.5, vinheta=.25)
    return s
