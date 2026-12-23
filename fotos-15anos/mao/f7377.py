"""7377: corpo inteiro no jardim. Palmeiras iluminadas ao fundo para tirar do breu; piso nitido no pe e macio longe."""
from mao import *
def edita(lado=0):
    s = Foto(7377, [.13,.25,.99,.98], lado)
    s.fundo(8, ev=1.15, cor=1.15, chao=[.45,.93])
    s.pinta(s.bola(.0,.3,.25,.35), -.8); s.pinta(s.bola(.62,.42,.12,.12), -.2); s.pinta(s.bola(1.,.85,.25,.2), -.6); s.pinta(s.bola(.0,.95,.4,.12), -.5)
    s.pele(.1, .5, .4)
    s.pinta(s.bola(.51,.27,.12,.08), .5, (1.02,1,.97), 'f'); s.pinta(s.bola(.51,.5,.25,.25), .15, alvo='f'); s.pinta(s.bola(.63,.45,.09,.12), .5, (.98,1,.98), 'f'); s.pinta(s.bola(.5,.92,.2,.07), .25, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(.7,.42,.9,(1,.95,.6))
    s.junta(.12,.5); s.cor(ev=.18, contraste=.04, quente=1.2, frio=1.2, cx=.51, cy=.4, vinheta=.3)
    return s
