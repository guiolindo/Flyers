"""7286: apresentando a mesa. O gesto liga ela ao painel: os dois acesos, o resto da sala mais baixo."""
from mao import *
def edita(lado=0):
    s = Foto(7286, [.04,.02,1.,.98], lado)
    s.fundo(.3, ev=-.1, cor=1.1, chao=[.6,.8])
    s.pinta(s.bola(.95,.4,.12,.3), -1.); s.pinta(s.bola(.0,.4,.14,.5), -1.); s.pinta(s.bola(.4,.45,.2,.35), .4)
    s.pele(.07,.5,.3); s.pinta(s.bola(.72,.29,.1,.13), 1.0, (1.03,1,.96), 'f'); s.pinta(s.bola(.72,.65,.2,.35), .35, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.12,.5); s.cor(ev=.4, contraste=.04, quente=1.2, frio=1., cx=.58, cy=.5, vinheta=.35)
    return s
