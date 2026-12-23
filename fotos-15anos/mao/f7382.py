"""7382: a tacada. Mesa em perspectiva leva o olho ate ela; manchas da parede fora, canto do vaso apagado."""
from mao import *
def edita(lado=0):
    s = Foto(7382, [0,.03,.97,1.], lado)
    s.tapa(.33,.13,.02,.03,.08,0); s.tapa(.415,.31,.035,.03,-.12,0)
    s.vao([[.45,.3],[.53,.3],[.53,.47],[.45,.47]])
    w = s.cor_de(.2,.3,38,60)*s.area([[0, 0], [0.849, 0], [0.849, 0.575], [0.72, 0.485], [0.62, 0.44], [0.09, 0.455], [0, 0.5]],2); w = np.maximum(w, s.area([[.835,0],[.849,0],[.849,.42],[.849,.573],[.722,.474],[.715,.42],[.835,.42]],1)).astype(np.float32); s.neutro(w, -0.65); s.pinta(s.bola(0.5,0.2,.27,.42)*w, .95); s.pinta((1-s.bola(0.5,0.2,.5,.75))*w, -.45)
    s.pinta(s.area([[.83,0],[1,0],[1,.85],[.83,.6]],12), -1.6)
    p = s.cor_de(.5,.62,9)*s.area([[0,.55],[.1,.48],[.62,.47],[.95,.9],[0,.95]]); s.tinge(p, 155, 30, -.6)
    s.pele(.08,.5,.3); s.pinta(s.bola(.48,.23,.1,.14), 1.25, (1.03,1,.96), 'f'); s.pinta(s.bola(.58,.36,.16,.2), .8, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.1,.4); s.cor(ev=.32, contraste=.045, quente=.8, cx=.48, cy=.42, vinheta=.4)
    return s
