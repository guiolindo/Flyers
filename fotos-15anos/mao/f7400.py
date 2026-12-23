"""7400: sorriso de canto, a capa. Sem nenhuma luz desenhada: so a cidade real, ceu azul-noite e a lampada contornando o cabelo."""
from mao import *
def edita(lado=0):
    s = Foto(7400, [0,.2,1.,1.], lado)
    s.fundo(6, ev=.5, cor=1.2)
    s.pinta(s.bola(.5,.05,1.2,.22), .75, (.7,.92,1.4)); s.pinta(s.bola(.5,.265,1.,.035), .8); s.pinta(s.bola(.1,.85,.3,.15), -.5); s.pinta(s.bola(.95,.85,.3,.15), -.5)
    s.ar(.73,.32,.06,.06,(1,.97,.85))
    s.pele(.18, .5, .5)
    s.pinta(s.bola(.46,.33,.17,.12), .36, (1.05,1,.94), 'f'); s.pinta(s.bola(.5,.85,.4,.2), .25, alvo='f')
    s.detalhe(1-s.pele_(), .2, .35); s.contorno(1,.3,1.,(1,.92,.75))
    s.junta(.12,.45)
    s.flores([["IMG_7363.JPG",[340,50,620,340],1.4,80,30,1560,20,0.95], ["IMG_7365.JPG",[1180,380,1530,700],1.6,-30,110,1730,23,1.0], ["IMG_7363.JPG",[1575,440,1800,660],1.2,120,340,1800,20,0.95]])
    s.cor(ev=.08, contraste=.045, quente=1.5, frio=1.2, cx=.47, cy=.42, vinheta=.25)
    return s
