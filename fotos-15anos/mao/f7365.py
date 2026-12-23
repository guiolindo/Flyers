"""7365: a mais proxima do rosto. Quase sem elemento: so a flor da direita como contraponto; olhos e cachos mandam."""
from mao import *
def edita(lado=0):
    s = Foto(7365, [0,0,1,1], lado)
    s.fundo(8, ev=.05, cor=1.2)
    s.pinta(s.bola(.85,.9,.2,.25), -1.3); s.pinta(s.bola(.55,.05,.25,.12), -.6); s.pinta(s.bola(.75,.45,.1,.15), .15); s.pinta(s.bola(.08,.25,.08,.15), -.2)
    s.pele(.2, .5, .6)
    s.pinta(s.bola(.43,.42,.17,.26), .14, (1.03,1,.96), 'f'); s.pinta(s.bola(.35,1.08,.5,.25), -.45, alvo='f')
    s.detalhe(1-s.pele_(), .2, .35); s.contorno(1,.3,.6,(1,.85,.8))
    s.junta(.12,.35); s.cor(ev=.05, contraste=.045, quente=1.3, cx=.43, cy=.42, vinheta=.28)
    return s
