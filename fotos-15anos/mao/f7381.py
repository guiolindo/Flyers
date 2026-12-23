"""7381: sinuca, taco em pe. Corte na bola branca; parede vira fundo escuro de salao com um foco de luz atras dela, pano verde de verdade."""
from mao import *
def edita(lado=0):
    s = Foto(7381, [.155,.02,.855,.72], lado)
    s.vao([[.42,.55],[.47,.55],[.47,.76],[.42,.76]])
    w = s.cor_de(.2,.3,24,34)*s.area([[0, 0], [1, 0], [1, 0.865], [0.81, 0.752], [0.12, 0.785], [0, 0.87]],2)*(1-s.area([[.318,.03],[.338,.03],[.435,.69],[.41,.69]],2)*G((s.o.mean(2) < .4).astype(np.float32), .6*s.k)); s.neutro(w, -0.60); s.pinta(s.bola(0.5,0.32,.27,.42)*w, .95); s.pinta((1-s.bola(0.5,0.32,.5,.75))*w, -.45)
    p = s.cor_de(.5,.9,9)*s.area([[0,.92],[.12,.805],[.75,.765],[.83,.79],[1,.93],[1,1],[0,1]],3)*(1-(s.bola(.395,.948,.0255,.038,macio=.12)>.5)); s.tinge(p, 155, 30, -.7)
    s.pele(.1,.5,.4); s.pinta(s.bola(.49,.27,.12,.14), 1.1, (1.03,1,.96), 'f'); s.pinta(s.bola(.52,.55,.16,.25), .55, alvo='f')
    s.detalhe(1-s.pele_(), .2, .3); s.junta(.1,.4)
    c = s.area([[.311,.03],[.336,.03],[.426,.666],[.401,.666]],1)   # filete amarelo na beira do taco: so o excesso de amarelo sai, a madeira fica
    A = cv2.cvtColor((s.x.clip(0,1)**(1/2.2)).astype(np.float32), cv2.COLOR_RGB2LAB); b = A[...,2]; A[...,2] = np.where(b > 5, 5+(b-5)*.2, b); s.x = s.x*(1-c[...,None]) + cv2.cvtColor(A, cv2.COLOR_LAB2RGB).clip(0,1)**2.2*c[...,None]
    s.cor(ev=.38, contraste=.045, quente=.8, cx=.5, cy=.4, vinheta=.4)
    return s
