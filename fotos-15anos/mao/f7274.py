"""7274: com o bolo. O arco de baloes ja e a moldura, nada a mais; bolo e coroa brilham, parede de fora apagada."""
from mao import *
def edita(lado=0):
    s = Foto(7274, [0,.02,1.,1.], lado)
    s.fundo(2.5, ev=-.2, cor=1.2)
    s.pinta(s.bola(1.,.7,.06,.5), -.8); s.pinta(s.bola(.52,.45,.35,.25), .3)
    s.pele(.15,.5,.5); s.pinta(s.bola(.5,.46,.15,.11), .4, (1.03,1,.96), 'f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.15,.45); s.cor(ev=.32, contraste=.045, quente=1.2, frio=.5, cx=.5, cy=.48, vinheta=.3)
    return s
