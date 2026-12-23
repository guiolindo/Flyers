"""7390: concentrada na bola. Parede sem mancha, foco de luz no fundo atras do cabelo."""
from mao import *
def edita(lado=0):
    s = Foto(7390, [.08,0,.92,.84], lado)
    s.tapa(.70,.61,.055,.03,.0,-.14)
    w = s.cor_de(.15,.3,14)*s.area([[0,0],[1,0],[1,.92],[0,.92]]); s.tinge(w, 62, 20, -1.0); s.pinta(s.bola(.5,.3,.3,.4)*w, .85)
    p = s.cor_de(.5,.985,9)*s.area([[0,1],[.2,.93],[1,.93],[1,1]],3); s.tinge(p, 155, 30, -.6)
    s.pele(.13,.5,.5); s.pinta(s.bola(.42,.27,.13,.18), .3, (1.03,1,.96), 'f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.1,.4); s.cor(ev=.18, contraste=.045, quente=1.3, cx=.45, cy=.4, vinheta=.4)
    return s
