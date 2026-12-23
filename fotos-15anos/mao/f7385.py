"""7385: olhando a jogada. Interruptor removido; parede branca da esquerda baixa para nao puxar o olho."""
from mao import *
def edita(lado=0):
    s = Foto(7385, [.1,0,.9,.8], lado)
    s.tapa(.44,.31,.05,.11,.2,.0)
    w = s.cor_de(.8,.3,24,34)*s.area([[0.378, 0], [1, 0], [1, 0.605], [0.66, 0.61], [0.5, 0.82], [0.42, 0.86], [0.36, 0.3]],2); s.neutro(w, -0.50); s.pinta(s.bola(0.45,0.25,.27,.42)*w, .95); s.pinta((1-s.bola(0.45,0.25,.5,.75))*w, -.45)
    l = s.area([[0,0],[.381,0],[.372,1],[0,1]],2); s.neutro(l, -0.50, lisa=.35)
    p = s.cor_de(.85,.72,9)*s.area([[.4,1],[.65,.6],[1,.58],[1,1]]); s.tinge(p, 155, 30, -.6)
    s.pele(.13,.5,.5); s.pinta(s.bola(.28,.2,.13,.18), .45, (1.03,1,.96), 'f'); s.pinta(s.bola(.25,.75,.3,.3), .2, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.1,.4); s.cor(ev=.28, contraste=.045, quente=.8, cx=.32, cy=.35, vinheta=.4)
    return s
