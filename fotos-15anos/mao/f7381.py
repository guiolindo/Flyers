"""7381: sinuca, taco em pe. Corte na bola branca; parede vira fundo escuro de salao com um foco de luz atras dela, pano verde de verdade."""
from mao import *
def edita(lado=0):
    s = Foto(7381, [.155,.02,.855,.72], lado)
    w = s.cor_de(.2,.3,14); s.tinge(w, 62, 20, -.5); s.pinta(s.bola(.52,.3,.3,.35)*w, .8)
    p = s.cor_de(.5,.9,9)*s.area([[0,.92],[.12,.805],[.75,.765],[.83,.79],[1,.93],[1,1],[0,1]],3)*(1-(s.bola(.395,.948,.0255,.038,macio=.12)>.5)); s.tinge(p, 155, 30, -.7)
    s.pele(.1,.5,.4); s.pinta(s.bola(.49,.27,.12,.14), 1.1, (1.03,1,.96), 'f'); s.pinta(s.bola(.52,.55,.16,.25), .55, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.1,.4); s.cor(ev=.38, contraste=.045, quente=1.3, cx=.5, cy=.4, vinheta=.4)
    return s
