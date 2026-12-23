"""7373: dois gestos de paz. Coqueiros e folhagem voltam a aparecer; a lampada quente da esquerda e a verde da direita sao as luzes da cena."""
from mao import *
def edita(lado=0):
    s = Foto(7373, [0,0,1,1], lado)
    s.fundo(9, ev=.6, cor=1.2)
    s.pinta(s.bola(.75,.35,.25,.4), .2); s.pinta(s.bola(.02,.2,.12,.4), -.5)
    s.ar(.087,.68,.09,.10,(1,.7,.35)); s.ar(.6,.87,.07,.07,(.95,1,.6))
    s.pele(.12, .5, .55)
    s.pinta(s.bola(.5,.32,.13,.17), .2, (1.04,1,.95), 'f'); s.pinta(s.bola(.5,1.02,.4,.25), -.35, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(0,.7,.4,(1,.75,.45))
    s.junta(.15,.4)
    s.flores([["IMG_7363.JPG",[1575,440,1800,660],1.5,20,1780,1010,20,1.0], ["IMG_7365.JPG",[1180,380,1530,700],1.6,200,1700,1170,23,1.1]])
    s.cor(ev=.08, contraste=.045, quente=1.4, cx=.5, cy=.4, vinheta=.25)
    return s
