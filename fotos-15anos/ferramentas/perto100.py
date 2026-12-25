# conferencia final: 3 fotos por folha; cada linha = foto inteira | rosto principal em 100% | contorno ou retoque em 100%
import sys,os,json,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ProcessPoolExecutor as E
S='/tmp/claude-0/s/400216165702/scratchpad/';R='/home/user/Flyers/fotos-15anos/';N=R+'saida/unico/album/';P='/tmp/claude-0/s/400216165702/ponte3/pele/'
C=json.load(open(R+'unico.json'));Z=json.load(open(R+'cenas.json'));F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26);K=630
def rec(a,x,y):
    w,h=a.size;x=int(min(max(x*w-K/2,0),max(w-K,0)));y=int(min(max(y*h-K/2,0),max(h-K,0)));return a.crop((x,y,x+K,y+K))
def linha(n):
    a=Image.open(N+n).convert('RGB');b=n[:-4];p=[]
    if b in Z: L=Z[b].get('luz',[[.5,.5]]);p=[(L[0][0],L[0][1]),(.5,.75)]
    else:
        f=cv2.imread(P+b+'.png')[...,1];q,l,st,ce=cv2.connectedComponentsWithStats((f>127).astype(np.uint8));H,W=f.shape
        p.append((ce[1+st[1:,4].argmax()][0]/W,ce[1+st[1:,4].argmax()][1]/H) if q>1 else (.5,.4));z=C.get(b,{}).get('laser')
        if z: p.append((z[0][0],z[0][1]))
        else:
            m=(cv2.imread(S+'u1/m/'+b+'.png',0)>127).astype(np.uint8);h,w=m.shape;e=cv2.morphologyEx(m,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)).astype(np.float32);e[:4]=e[-4:]=0;e[:,:4]=e[:,-4:]=0
            k=max(3,int(K/a.width*w)|1);d=cv2.blur(e,(k,k));x,y=p[0];x0,y0=int(x*w),int(y*h);d[max(0,y0-k):y0+k,max(0,x0-k):x0+k]=0;i=np.unravel_index(d.argmax(),d.shape);p.append((i[1]/w,i[0]/h))
    t=a.copy();t.thumbnail((K,K),1);W_=Image.new('RGB',(3*K+20,K),'white');W_.paste(t,(0,0))
    for i,(x,y) in enumerate(p[:2]): W_.paste(rec(a,x,y),((i+1)*(K+10),0))
    d=ImageDraw.Draw(W_);d.rectangle((0,0,150 if n[0]=='D' else 76,32),fill='yellow');d.text((3,1),b.replace('IMG_',''),fill='black',font=F);return np.asarray(W_)
def folha(a):
    i,ns=a;r=[linha(n) for n in ns];W=np.full((len(r)*(K+8),r[0].shape[1],3),255,np.uint8)
    for j,x in enumerate(r): W[j*(K+8):j*(K+8)+K]=x
    Image.fromarray(W).save(S+f'f100/{i:03d}.jpg',quality=90);return i
if __name__=='__main__':
    L=sorted(n for n in os.listdir(N) if n.endswith('.JPG'));G=[(i//3,L[i:i+3]) for i in range(0,len(L),3)]
    with E(4) as e: r=list(e.map(folha,G))
    print(len(r),'folhas')
