# uso: halo.py u1 IMG_xxxx.JPG ...   1.00 = nenhuma sobra
# sobra de luz em volta da pessoa: ganho (nova/original) no anel colado no contorno contra o anel mais longe
import sys,json,cv2,numpy as np
sys.path.insert(0,'/home/user/Flyers/fotos-15anos')
from suave import abre
from vestido import corte
from concurrent.futures import ProcessPoolExecutor as E
F='/tmp/claude-0/s/400216165702/ponte3/full/';S='/tmp/claude-0/s/400216165702/scratchpad/';A='/home/user/Flyers/fotos-15anos/saida/super/album/'
def f(a):
    d,n=a;cv2.setNumThreads(1);v=abre(S+d+'/'+n);al=abre(A+n);o=abre(F+n);H,W=al.shape[:2];x,y=corte(n,o,al);h,w=v.shape[:2];o=cv2.resize(o[y:y+H,x:x+W],(w,h),interpolation=cv2.INTER_AREA)
    L=lambda i:cv2.GaussianBlur(cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_RGB2LAB)[...,0],(0,0),1.5)
    a,b=L(o),L(v);m=(cv2.resize(cv2.imread(S+'u1/m/'+n[:-4]+'.png',0),(w,h))>127).astype(np.uint8);di=cv2.distanceTransform(1-m,cv2.DIST_L2,5);g=b/np.maximum(a,1);ok=(a>14)&(a<92)
    p,q=(di>5)&(di<16)&ok,(di>38)&(di<75)&ok
    return n,round(float(np.median(g[p])/np.median(g[q])),2) if p.sum()>300 and q.sum()>300 else None
if __name__=='__main__':
    d,*ns=sys.argv[1:]
    with E(3) as e: R=dict(e.map(f,[(d,n) for n in ns]))
    print(d,sorted(R.items(),key=lambda k:-(k[1] or 0)))
