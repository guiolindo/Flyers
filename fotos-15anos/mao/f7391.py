"""7391: taco na vertical. Mesma luz da 7390 para formarem par."""
from mao import *
def edita(lado=0):
    s = Foto(7391, [.06,.02,.90,.86], lado)
    s.tapa(.725,.535,.055,.03,.0,-.14)
    w = s.cor_de(.15,.3,24,34)*s.area([[0, 0], [1, 0], [1, 0.835], [0.13, 0.905], [0.05, 1], [0, 1]],2); s.neutro(w, -1.20); s.pinta(s.bola(0.53,0.3,.27,.42)*w, .95); s.pinta((1-s.bola(0.53,0.3,.5,.75))*w, -.45)
    p = s.cor_de(.7,.95,9)*s.area([[0,1],[.2,.9],[1,.84],[1,1]],3); s.tinge(p, 155, 30, -.6)
    s.pele(.13,.5,.5); s.pinta(s.bola(.52,.29,.13,.18), .3, (1.03,1,.96), 'f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.1,.4); s.cor(ev=.18, contraste=.045, quente=.8, cx=.5, cy=.4, vinheta=.4)
    return s
