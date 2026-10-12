# Gera flyer.html: bordas de papel rasgado procedurais + template
import random
random.seed(11)

def torn(points, amp=7, step=5):
    """Borda de papel rasgado: ondulação larga (passeio aleatório) + fibras finas irregulares."""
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

def path(pts):
    return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+' Z'

def scrap_clip(w,h,amp=5):
    """clip-path (px) de um pedaço de papel rasgado nos 4 lados."""
    pts=[]
    for (a,b) in [((0,0),(w,0)),((w,0),(w,h)),((w,h),(0,h)),((0,h),(0,0))]:
        seg=torn([a,b],amp=amp,step=6)
        if a[1]==b[1]: seg=[(x,y) for x,y in seg]
        else: seg=[(a[0]+(y-a[1])*0+ (x-a[0]) , y) for x,y in seg]
        pts+=seg[:-1]
    # para lados verticais o ruído precisa ir em x: troca eixo
    out=[]
    for x,y in pts:
        if abs(x)<12 or abs(x-w)<12: out.append((min(max(x+random.uniform(-amp,amp),0),w),y))
        else: out.append((x,min(max(y,0),h)))
    return 'polygon('+','.join(f'{x:.1f}px {y:.1f}px' for x,y in out)+')'

band=torn([(-20,770),(1100,560)],amp=9)
foot=torn([(-20,1172),(1100,1150)],amp=8)
sub=dict(
 BAND=path(band+[(1100,1400),(-20,1400)]),
 BANDW=path(fiber(band)+[(1100,1400),(-20,1400)]),
 FOOT=path(foot+[(1100,1400),(-20,1400)]),
 FOOTW=path(fiber(foot)+[(1100,1400),(-20,1400)]),
 SCRAP1=scrap_clip(300,380,6),
 SCRAP1IN=scrap_clip(300,380,4),
)
tpl=open('flyer.template.html').read()
for k,v in sub.items(): tpl=tpl.replace('{{'+k+'}}',v)
open('flyer.html','w').write(tpl)
