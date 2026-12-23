"""7360: mais aberta, vasos dos dois lados. Corte fecha um pouco e tira o vaso do canto; o fundo vira uma parede de luz ambar."""
from mao import *
def edita(lado=0):
    s = Foto(7360, [.08,.06,.94,.92], lado)
    s.fundo(14, ev=-.5, cor=1.05)
    s.pinta(s.bola(.57,.02,.1,.14), -.9); s.pinta(s.bola(.97,.1,.08,.25), -.9); s.pinta(s.bola(.0,.4,.12,.5), -.7); s.pinta(s.bola(.75,.4,.2,.3), .25, (1.08,1,.85))
    s.pele(.14, .5, .5)
    s.pinta(s.bola(.52,.32,.13,.18), .55, alvo='f'); s.pinta(s.bola(.5,1.02,.4,.28), -.4, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(1.,.3,.9,(1,.8,.5))
    s.junta(.2,.4); s.cor(ev=.1, contraste=.04, quente=1.2, frio=.6, cx=.5, cy=.42, vinheta=.3)
    return s
