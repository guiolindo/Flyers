"""7378: corpo inteiro, gesto de paz. Lampada quente do poste como segunda luz, palmeiras de volta."""
from mao import *
def edita(lado=0):
    s = Foto(7378, [.1,.235,.98,.985], lado)
    s.fundo(8, ev=1.15, cor=1.15, chao=[.45,.93])
    s.pinta(s.bola(.0,.3,.25,.35), -.8); s.pinta(s.bola(1.,.85,.25,.2), -.6); s.pinta(s.bola(.0,.95,.4,.12), -.5)
    s.ar(.27,.435,.07,.10,(1,.7,.35))
    s.pele(.1, .5, .4)
    s.pinta(s.bola(.52,.27,.12,.08), .5, (1.02,1,.97), 'f'); s.pinta(s.bola(.5,.5,.28,.25), .15, alvo='f'); s.pinta(s.bola(.66,.45,.09,.12), .5, (.98,1,.98), 'f'); s.pinta(s.bola(.5,.94,.2,.07), .2, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(.2,.42,.9,(1,.75,.45))
    s.junta(.12,.5); s.cor(ev=.18, contraste=.04, quente=1.2, frio=1.2, cx=.51, cy=.4, vinheta=.3)
    return s
