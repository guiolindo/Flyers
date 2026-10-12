# Gera flyer.html (papel rasgado procedural + template)
import random
random.seed(11)

def torn(points, amp=7, step=5):
    """Borda de papel rasgado: passeio aleatório (ondulação larga) + fibras finas irregulares."""
    out=[]; walk=0
    for (x1,y1),(x2,y2) in zip(points,points[1:]):
        n=max(1,int(((x2-x1)**2+(y2-y1)**2)**.5/step))
        for i in range(n):
            t=i/n
            walk=max(-amp*1.6,min(amp*1.6,walk+random.uniform(-2.2,2.2)))
            fine=random.uniform(-1,1)*(amp*.35 if random.random()<.8 else amp*1.1)
            out.append((x1+(x2-x1)*t+random.uniform(-1.5,1.5), y1+(y2-y1)*t+walk+fine))
    out.append(points[-1]); return out

def fiber(edge):
    """Faixa branca de fibra com espessura variável."""
    out=[]; th=6
    for x,y in edge:
        th=max(2,min(14,th+random.uniform(-1.5,1.5)))
        out.append((x+random.uniform(-1,1),y-th))
    return out

def poly(edge, close):
    pts=edge+close
    return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+' Z'

# faixa terracota diagonal atrás da preletora
e1=torn([(-20,640),(1100,430)],amp=9)
band_top=poly(e1,[(1100,1400),(-20,1400)])
e1w=fiber(e1)
band_top_w=poly(e1w,[(1100,1400),(-20,1400)])
# rodapé escuro rasgado
e2=torn([(-20,1168),(1100,1148)],amp=8)
foot=poly(e2,[(1100,1400),(-20,1400)])
e2w=fiber(e2)
foot_w=poly(e2w,[(1100,1400),(-20,1400)])

tpl=open('flyer.template.html').read()
for k,v in dict(BAND=band_top,BANDW=band_top_w,FOOT=foot,FOOTW=foot_w).items():
    tpl=tpl.replace('{{'+k+'}}',v)
open('flyer.html','w').write(tpl)
