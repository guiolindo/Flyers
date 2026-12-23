"""Conferencia final: compara antes/depois do destaque e recorta toda mancha rosa solta (cabelo, cabeca, roupa de convidado). Rodar SEMPRE no tamanho real: o teste pequeno nao mostra."""
import os,cv2,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor as E
P='/tmp/claude-0/s/400216165702/ponte3/';D='/tmp/claude-0/s/400216165702/scratchpad/'
def c(t):
    b,f,pl,n=t
    A=cv2.imread(b+n,cv2.IMREAD_REDUCED_COLOR_4);B=cv2.imread(f+n,cv2.IMREAD_REDUCED_COLOR_4)
    if A.shape!=B.shape:return n,'forma',0,None
    L=lambda q:cv2.GaussianBlur(cv2.cvtColor(q.astype(np.float32)/255,cv2.COLOR_BGR2LAB),(0,0),2)
    a,q=L(A),L(B);d=((q[...,1]-a[...,1])>5).astype(np.uint8);h,w=d.shape
    if d.sum()<30:return n,[],0,None
    k,lb,st,ce=cv2.connectedComponentsWithStats(cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((5,5))));o=st[1:,4].argsort()[::-1]+1
    pm=cv2.resize(cv2.imread(pl+n[:-4]+'.png'),(w,h));sk=pm[...,:2].max(2)>150
    r=[]
    for i in o[:30]:
        m=lb==i;s=st[i]
        if s[4]<h*w*.00035:break
        p=(sk&m&(d>0)).sum()/s[4]; dist=0
        if i!=o[0] or p>.25: r.append([round(float(z),3) for z in (s[0]/w,s[1]/h,(s[0]+s[2])/w,(s[1]+s[3])/h,s[4]/h/w,p)])
    v=(sk&(d>0)); v=cv2.erode(v.astype(np.uint8),np.ones((5,5))).sum()/h/w
    return n,r,round(float(v),5),B
if __name__=='__main__':
    T=[(P+'semdest/',P+'final/',P+'pele/',n) for n in sorted(os.listdir(P+'final'))]+[(P+'espv/base/',P+'final_esp/',P+'espv/pele/',n) for n in os.listdir(P+'espv/base') if os.path.exists(P+'final_esp/'+n)]
    C=[]
    for n,r,v,B in E(4).map(c,T,chunksize=4):
        if r=='forma':print(n,r);continue
        if B is None:continue
        h,w=B.shape[:2]
        for x0,y0,x1,y1,s,p in r:
            if s<.12: C.append((n,x0,y0,x1,y1,s,p,B))
        if v>.0012:print(n,'pele',v)
    import json;json.dump([list(x[:7]) for x in C],open(D+"mm.json","w"))
    print(len(C))
    for g in range(0,len(C),80):
        S=np.zeros((8*240,10*240,3),np.uint8)
        for k,(n,x0,y0,x1,y1,s,p,B) in enumerate(C[g:g+80]):
            h,w=B.shape[:2];cx,cy=(x0+x1)/2*w,(y0+y1)/2*h;t=max((x1-x0)*w,(y1-y0)*h)*.8+45;X0,Y0,X1,Y1=[int(max(0,z)) for z in(cx-t,cy-t,cx+t,cy+t)];q=B[Y0:Y1,X0:X1].copy();cv2.rectangle(q,(int(x0*w)-X0,int(y0*h)-Y0),(int(x1*w)-X0,int(y1*h)-Y0),(255,255,0),1);z=236/max(q.shape[:2]);q=cv2.resize(q,None,fx=z,fy=z);y,x=k//10*240,k%10*240;S[y:y+q.shape[0],x:x+q.shape[1]]=q;cv2.putText(S,n[-8:-4],(x+3,y+16),0,.5,(0,255,255),1)
        cv2.imwrite(D+f'mm{g//80}.jpg',S)
