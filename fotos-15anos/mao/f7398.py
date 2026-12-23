"""7398: retrato na grade com a cidade ao longe. Luzes reais da cidade so um pouco mais macias, ceu azul-noite, nada desenhado."""
from mao import *
def edita(lado=0):
    s = Foto(7398, [0,.2,1.,1.], lado)
    s.fundo(6, ev=.5, cor=1.2)
    s.pinta(s.bola(.5,.05,1.2,.22), .7, (.7,.92,1.4)); s.pinta(s.bola(.5,.26,1.,.035), .7); s.pinta(s.bola(.1,.85,.3,.15), -.5); s.pinta(s.bola(.95,.85,.3,.15), -.5)
    s.ar(.77,.3,.06,.06,(1,.97,.85))
    s.pele(.18, .5, .6)
    s.pinta(s.bola(.5,.26,.17,.12), .18, (1.05,1,.94), 'f'); s.pinta(s.bola(.5,.85,.4,.2), .25, alvo='f')
    s.detalhe(1-s.pele_(), .2, .35); s.contorno(1,.28,1.,(1,.92,.75))
    s.junta(.12,.45)
    s.flores([["IMG_7365.JPG",[1180,380,1530,700],1.4,150,1460,1590,21,1.0], ["IMG_7363.JPG",[340,50,620,340],1.5,-20,1370,1760,22,0.95]])
    s.cor(ev=.06, contraste=.045, quente=1.5, frio=1.2, cx=.5, cy=.4, vinheta=.25)
    return s
