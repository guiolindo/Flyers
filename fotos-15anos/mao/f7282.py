"""7282: corpo inteiro com o painel. Presentes e caixa de som somem na penumbra; ela, o 15 e o bolo ficam no foco."""
from mao import *
def edita(lado=0):
    s = Foto(7282, [.1,.1,1.,1.], lado)
    s.fundo(2.5, ev=-.1, cor=1.1, chao=[.6,.8])
    s.pinta(s.bola(.92,.45,.16,.3), -.9); s.pinta(s.bola(.0,.3,.14,.5), -.9); s.pinta(s.bola(.38,.4,.2,.3), .45)
    s.tapa(.113,.085,.02,.03,.05,.03); s.tapa(.345,.022,.025,.02,-.08,.02)
    s.pele(.08,.5,.4); s.pinta(s.bola(.54,.28,.1,.14), .85, (1.03,1,.96), 'f'); s.pinta(s.bola(.52,.65,.2,.35), .3, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.12,.5); s.cor(ev=.38, contraste=.04, quente=1.2, frio=1., cx=.5, cy=.5, vinheta=.35)
    return s
