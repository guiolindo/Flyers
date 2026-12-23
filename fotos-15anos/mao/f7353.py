"""7353: jardim, vestido curto. Folhagem de agave iluminada, muro quente a direita, chao apagado."""
from mao import *
def edita(lado=0):
    s = Foto(7353, [.355,.285,.665,1.], lado)
    s.fundo(11, ev=.0, cor=1.15)
    s.pinta(s.bola(.0,.15,.35,.25), -.9); s.pinta(s.bola(.95,.55,.4,.3), .25, (1.06,1,.9)); s.pinta(s.bola(.5,1.05,1.2,.16), -.7)
    s.pele(.2, .5, .5)
    s.pinta(s.bola(.47,.22,.2,.13), .34, (1.03,1,.96), 'f'); s.pinta(s.bola(.5,1.02,.8,.22), -.45, alvo='f')
    s.detalhe(1-s.pele_(), .2, .25); s.contorno(1.2,.2,.7,(1,.85,.65))
    s.junta(.12,.45)
    s.flores([["IMG_7365.JPG",[1180,380,1530,700],1.4,10,20,1590,22,1.05], ["IMG_7363.JPG",[340,50,620,340],1.3,140,90,1760,22,1.0]])
    s.cor(ev=.16, contraste=.035, quente=1.4, cx=.48, cy=.35)
    return s
