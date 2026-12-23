"""7324: palmas no parabens. Corte quadrado: bolo, baloes e ela; as maos do convidado cortadas na borda saem."""
from mao import *
def edita(lado=0):
    s = Foto(7324, [.1,0,.767,1.], lado)
    s.fundo(3, ev=-.3, cor=1.2)
    s.pinta(s.bola(.0,.4,.2,.4), -.9); s.pinta(s.bola(.15,.88,.2,.12), .35)
    s.tapa(.31,.09,.03,.06,.07,.02); s.tapa(.18,.36,.03,.05,.06,-.05); s.tapa(.105,.64,.025,.05,.04,0)
    s.pele(.14,.5,.4); s.pinta(s.bola(.68,.27,.15,.15), .85, (1.03,1,.96), 'f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.15,.5); s.cor(ev=.25, contraste=.045, quente=1.2, frio=.6, cx=.6, cy=.4, vinheta=.35)
    return s
