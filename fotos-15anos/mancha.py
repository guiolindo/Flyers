# mancha de cor: quanto a mudanca de cor (nova - original) varia dentro da pessoa, em escala larga. alto = roupa manchada
import sys,cv2,numpy as np
sys.path.insert(0,'/home/user/Flyers/fotos-15anos')
from suave import abre
from vestido import corte
from concurrent.futures import ProcessPoolExecutor as E
F='/tmp/claude-0/s/400216165702/ponte3/full/';S='/tmp/claude-0/s/400216165702/scratchpad/';A='/home/user/Flyers/fotos-15anos/saida/super/album/'
def f(a):
    d,n=a;cv2.setNumThreads(1);v=abre(S+d+'/'+n);al=abre(A+n);o=abre(F+n);H,W=al.shape[:2];x,y=corte(n,o,al);w=600;h=int(w*v.shape[0]/v.shape[1]);o=cv2.resize(o[y:y+H,x:x+W],(w,h),interpolation=cv2.INTER_AREA);v=cv2.resize(v,(w,h),interpolation=cv2.INTER_AREA)
    a,b=[cv2.cvtColor(cv2.GaussianBlur(i,(0,0),3).astype(np.float32)/255,cv2.COLOR_RGB2LAB) for i in(o,v)];m=cv2.resize(cv2.imread(S+'u1/m/'+n[:-4]+'.png',0),(w,h))>200;m&=(a[...,0]>45)&(a[...,0]<93)
    if m.sum()<800: return n,0.
    D=b[...,1:]-a[...,1:]                                    # compara regioes de mesma cor na original
    q=np.round(a[...,1:]/4).astype(int);k=(q[...,0]*100+q[...,1])[m];s=[];p=[]
    for u in np.unique(k):
        z=D[m][k==u]
        if len(z)>150: s.append(np.hypot(*z.std(0)));p.append(len(z))
    return n,round(float(np.average(s,weights=p)),1) if s else 0.
if __name__=='__main__':
    d,*ns=sys.argv[1:]
    with E(3) as e: R=dict(e.map(f,[(d,n) for n in ns]))
    print(d,sorted(R.items(),key=lambda k:-k[1])[:40])
