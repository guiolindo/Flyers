"""7388: de lado, o laco das costas. Corte vertical sem o poste; jardim escuro atras ganha profundidade."""
from mao import *
def edita(lado=0):
    s = Foto(7388, [.19,0,.723,1.], lado)
    w = s.cor_de(.15,.2,24,34)*s.area([[0, 0], [0.43, 0], [0.43, 0.5], [0.36, 0.445], [0.28, 0.385], [0, 0.37]],2); s.neutro(w, -0.60); s.pinta(s.bola(0.3,0.2,.27,.42)*w, .95); s.pinta((1-s.bola(0.3,0.2,.5,.75))*w, -.45)
    s.pinta(s.area([[.44,0],[1,0],[1,.6],[.44,.6]],10), .7)
    p = s.cor_de(.15,.45,9)*s.area([[0,.38],[.3,.38],[.62,.72],[0,.72]]); s.tinge(p, 155, 30, -.5)
    s.pinta(s.bola(.95,.6,.12,.6), -1.)
    s.pele(.1,.5,.4); s.pinta(s.bola(.6,.2,.13,.1), .5, (1.03,1,.96), 'f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.1,.45); s.cor(ev=.3, contraste=.04, quente=.8, cx=.6, cy=.4, vinheta=.35)
    return s
