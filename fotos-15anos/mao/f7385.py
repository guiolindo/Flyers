"""7385: olhando a jogada. Interruptor removido; parede branca da esquerda baixa para nao puxar o olho."""
from mao import *
def edita(lado=0):
    s = Foto(7385, [.1,0,.9,.8], lado)
    s.tapa(.44,.31,.05,.11,.2,.0)
    w = s.cor_de(.8,.3,14)*s.area([[.38,0],[1,0],[1,.6],[.66,.615],[.5,.82],[.42,.86],[.36,.3]],3); s.tinge(w, 62, 20, -.6); s.pinta(s.bola(.5,.25,.25,.4)*w, .6)
    l = s.area([[0,0],[.375,0],[.37,1],[0,1]],3); s.tinge(l, 62, 14, -.7)
    p = s.cor_de(.85,.72,9)*s.area([[.4,1],[.65,.6],[1,.58],[1,1]]); s.tinge(p, 155, 30, -.6)
    s.pele(.13,.5,.5); s.pinta(s.bola(.28,.2,.13,.18), .45, (1.03,1,.96), 'f'); s.pinta(s.bola(.25,.75,.3,.3), .2, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.1,.4); s.cor(ev=.28, contraste=.045, quente=1.3, cx=.32, cy=.35, vinheta=.4)
    return s
