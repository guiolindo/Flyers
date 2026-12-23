"""7382: a tacada. Mesa em perspectiva leva o olho ate ela; manchas da parede fora, canto do vaso apagado."""
from mao import *
def edita(lado=0):
    s = Foto(7382, [0,.03,.97,1.], lado)
    s.tapa(.33,.13,.02,.03,.08,0); s.tapa(.415,.31,.035,.03,-.12,0)
    w = s.cor_de(.2,.3,14)*s.area([[0,0],[.85,0],[.85,.62],[0,.62]]); s.tinge(w, 62, 20, -.5); s.pinta(s.bola(.52,.2,.3,.35)*w, .8)
    s.pinta(s.area([[.83,0],[1,0],[1,.85],[.83,.6]],12), -1.6)
    p = s.cor_de(.5,.62,9)*s.area([[0,.55],[.1,.48],[.62,.47],[.95,.9],[0,.95]]); s.tinge(p, 155, 30, -.6)
    s.pele(.08,.5,.3); s.pinta(s.bola(.48,.23,.1,.14), 1.25, (1.03,1,.96), 'f'); s.pinta(s.bola(.58,.36,.16,.2), .8, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.1,.4); s.cor(ev=.32, contraste=.045, quente=1.2, cx=.48, cy=.42, vinheta=.4)
    return s
