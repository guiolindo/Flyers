"""7379: piscadinha com a lingua, a mais descontraida. Palmeiras, lampada quente e folhagem verde: tres camadas de fundo."""
from mao import *
def edita(lado=0):
    s = Foto(7379, [0,.2,1.,1.], lado)
    s.fundo(9, ev=.75, cor=1.15)
    s.pinta(s.bola(.85,.15,.12,.35), -.5); s.pinta(s.bola(.0,.15,.15,.3), -.4)
    s.ar(.09,.63,.08,.10,(1,.7,.35)); s.ar(.76,.77,.07,.06,(.95,1,.6))
    s.pele(.19, .5, .5)
    s.pinta(s.bola(.65,.36,.18,.15), .3, (1.03,1,.96), 'f'); s.pinta(s.bola(.55,1.02,.5,.15), -.4, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.contorno(0,.65,.9,(1,.75,.45))
    s.junta(.15,.4)
    s.flores([["IMG_7365.JPG",[1180,380,1530,700],1.5,60,50,1560,22,1.05], ["IMG_7363.JPG",[1575,440,1800,660],1.6,0,190,1740,22,1.0], ["IMG_7363.JPG",[340,50,620,340],1.2,200,20,1770,20,1.0]])
    s.cor(ev=.1, contraste=.045, quente=1.4, cx=.6, cy=.4, vinheta=.25)
    return s
