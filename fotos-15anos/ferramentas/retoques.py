# cada retoque de laser: ORIGINAL (com a mesma luz geral) | NOVA, em tamanho real. uso: retoques.py saida.jpg pasta nomes...
import sys,json,cv2,numpy as np
sys.path.insert(0,'/home/user/Flyers/fotos-15anos')
from PIL import Image,ImageDraw,ImageFont
from suave import abre
from vestido import corte
from concurrent.futures import ProcessPoolExecutor as E
S='/tmp/claude-0/s/400216165702/scratchpad/';R='/home/user/Flyers/fotos-15anos/';O='/tmp/claude-0/s/400216165702/ponte3/full/';C=json.load(open(R+'unico.json'));F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
def f(a):
    d,n=a;v=abre(d+n+'.JPG');o=abre(O+n+'.JPG');al=abre(R+'saida/super/album/'+n+'.JPG');H,W=al.shape[:2];x,y=corte(n+'.JPG',o,al);o=o[y:y+H,x:x+W];z=C[n]['laser']
    h,w=v.shape[:2];o=cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA) if (w,h)!=(W,H) else o
    x0,x1=min((q[0]-2*q[2])*w for q in z),max((q[0]+2*q[2])*w for q in z);y0,y1=min(q[1]*h-2*q[2]*w for q in z),max(q[1]*h+2*q[2]*w for q in z);r=max(x1-x0,y1-y0,300)/2;cx=min(max((x0+x1)/2,r),w-r);cy=min(max((y0+y1)/2,r),h-r)
    s=(slice(int(max(0,cy-r)),int(cy+r)),slice(int(max(0,cx-r)),int(cx+r)));a,b=o[s].astype(np.float32),v[s].astype(np.float32);g=np.median(b)/max(np.median(a),1);a=np.clip(a*np.clip(g,.7,1.8),0,255)
    p=[Image.fromarray(i.astype('uint8')).resize((470,470),1) for i in(a,b)];t=Image.new('RGB',(946,474),'white');t.paste(p[0],(0,0));t.paste(p[1],(474,0));k=ImageDraw.Draw(t);k.rectangle((0,0,170,24),fill='yellow');k.text((2,0),n.replace('IMG_','')+' '+''.join(sorted({q[3] for q in z})),fill='black',font=F);return np.asarray(t)
if __name__=='__main__':
    s,d,*ns=sys.argv[1:]
    with E(4) as e: T=list(e.map(f,[(d,n) for n in ns]))
    for i in range(0,len(T),8):
        g=T[i:i+8];W=np.full((((len(g)+1)//2)*480,1900,3),255,np.uint8)
        for j,t in enumerate(g): W[j//2*480:j//2*480+474,j%2*952:j%2*952+946]=t
        Image.fromarray(W).save(S+s.replace('.jpg',f'{i//8}.jpg'),quality=91)
    print(len(T))
