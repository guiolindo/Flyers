"""7387: rindo com a mao na mesa. Corte logo abaixo da borda da mesa: sai a frente marrom; bolas coloridas ficam vivas."""
from mao import *
def edita(lado=0):
    s = Foto(7387, [.02,.0,.85,.83], lado)
    s.tapa(.30,.10,.04,.08,.2,.0); s.tapa(.815,.175,.04,.03,-.12,0)
    w = s.cor_de(.6,.1,24,34)*s.area([[0.225, 0], [1, 0], [1, 0.325], [0.47, 0.35], [0.385, 0.48], [0.3, 0.45], [0.24, 0.4]],2); s.neutro(w, -0.50); s.pinta(s.bola(0.35,0.15,.27,.42)*w, .95); s.pinta((1-s.bola(0.35,0.15,.5,.75))*w, -.45)
    l = s.area([[0,0],[.24,0],[.24,.4],[.1,.7],[0,.88]],3); s.neutro(l, -0.50, lisa=.35)
    p = s.cor_de(.7,.6,9)*s.area([[.1,.86],[.48,.35],[.95,.35],[1,.6],[1,.86]]); s.tinge(p, 155, 30, -.6)
    s.pele(.12,.5,.5); s.pinta(s.bola(.19,.17,.13,.18), .5, (1.03,1,.96), 'f'); s.pinta(s.bola(.15,.6,.2,.25), .2, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.1,.4); s.cor(ev=.28, contraste=.045, quente=.8, cx=.35, cy=.4, vinheta=.4)
    return s
